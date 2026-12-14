"""Interpreter and unified word-addressed memory for variant 11."""

from dataclasses import dataclass
from xml.etree import ElementTree as element_tree

from .assembler import Instruction
from .decoder import decode_instruction
from .isa import INSTRUCTION_SIZE

MEMORY_SIZE = 1 << 19
REGISTER_COUNT = 1 << 5
MIN_MEMORY_ADDRESS = 0


class ExecutionError(ValueError):
    """Raised when a program cannot be decoded or executed."""


@dataclass
class Machine:
    """Machine state with code and data stored in the same memory array."""

    memory: list[int]
    registers: list[int]
    program_size: int
    program_counter: int = 0
    executed_commands: int = 0

    @classmethod
    def from_binary(cls, binary: bytes) -> "Machine":
        """Load six-byte instructions into the shared memory array."""
        if len(binary) % INSTRUCTION_SIZE:
            raise ExecutionError(
                "binary program size must be divisible by "
                f"{INSTRUCTION_SIZE} bytes"
            )
        instruction_count = len(binary) // INSTRUCTION_SIZE
        if instruction_count > MEMORY_SIZE:
            raise ExecutionError("program is larger than VM memory")

        memory = [0] * MEMORY_SIZE
        for index in range(instruction_count):
            offset = index * INSTRUCTION_SIZE
            data = binary[offset : offset + INSTRUCTION_SIZE]
            memory[index] = int.from_bytes(data, "little", signed=False)
        return cls(memory, [0] * REGISTER_COUNT, instruction_count)

    def run(self) -> int:
        """Execute every loaded command once, stopping at the code boundary."""
        while self.program_counter < self.program_size:
            address = self.program_counter
            word = self.memory[address]
            instruction_bytes = word.to_bytes(
                INSTRUCTION_SIZE, byteorder="little", signed=False
            )
            try:
                instruction = decode_instruction(
                    instruction_bytes, line=address + 1
                )
                self._execute(instruction)
            except (ValueError, OverflowError) as exc:
                raise ExecutionError(str(exc)) from exc
            self.program_counter += 1
            self.executed_commands += 1
        return self.executed_commands

    def _execute(self, instruction: Instruction) -> None:
        """Execute one decoded instruction supported by stage 3."""
        if instruction.mnemonic == "LDC":
            self.registers[instruction.c] = instruction.b
        elif instruction.mnemonic == "LOAD":
            address = self.registers[instruction.c]
            self._check_address(address)
            self.registers[instruction.b] = self.memory[address]
        elif instruction.mnemonic == "STORE":
            self._check_address(instruction.c)
            self.memory[instruction.c] = self.registers[instruction.b]
        else:
            raise ExecutionError(
                f"{instruction.mnemonic} is not implemented in stage 3 "
                f"(instruction {instruction.line})"
            )

    @staticmethod
    def _check_address(address: int) -> None:
        """Validate an address against the VM's unified memory size."""
        if not MIN_MEMORY_ADDRESS <= address < MEMORY_SIZE:
            raise ExecutionError(
                f"memory address {address} is outside 0..{MEMORY_SIZE - 1}"
            )

    def dump_xml(self, path: str, start: int, end: int) -> None:
        """Write every cell in the inclusive address range as XML."""
        if (
            start < MIN_MEMORY_ADDRESS
            or end < start
            or end >= MEMORY_SIZE
        ):
            raise ValueError(
                "dump range must satisfy "
                f"{MIN_MEMORY_ADDRESS} <= start <= end < {MEMORY_SIZE}"
            )
        root = element_tree.Element(
            "memory", {"start": str(start), "end": str(end)}
        )
        for address in range(start, end + 1):
            cell = element_tree.SubElement(
                root, "cell", {"address": str(address)}
            )
            cell.text = str(self.memory[address])
        tree = element_tree.ElementTree(root)
        element_tree.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=True)
