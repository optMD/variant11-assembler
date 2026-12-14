"""Instruction definitions and operand constraints for variant 11."""

from dataclasses import dataclass

INSTRUCTION_SIZE = 6
BITS_PER_BYTE = 8
OPCODE_WIDTH = 6
WORD_BITS = INSTRUCTION_SIZE * BITS_PER_BYTE


@dataclass(frozen=True)
class InstructionSpec:
    mnemonic: str
    opcode: int
    b_width: int
    c_width: int
    c_shift: int
    operands: tuple[str, str]


INSTRUCTIONS = {
    "LDC": InstructionSpec(
        mnemonic="LDC",
        opcode=56,
        b_width=31,
        c_width=5,
        c_shift=37,
        operands=("constant", "destination_register"),
    ),
    "LOAD": InstructionSpec(
        mnemonic="LOAD",
        opcode=35,
        b_width=5,
        c_width=5,
        c_shift=11,
        operands=("destination_register", "address_register"),
    ),
    "STORE": InstructionSpec(
        mnemonic="STORE",
        opcode=48,
        b_width=5,
        c_width=19,
        c_shift=11,
        operands=("source_register", "memory_address"),
    ),
    "SUB": InstructionSpec(
        mnemonic="SUB",
        opcode=43,
        b_width=5,
        c_width=19,
        c_shift=11,
        operands=("register", "memory_address"),
    ),
}
