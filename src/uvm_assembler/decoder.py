"""Decode six-byte machine instructions for variant 11."""

from .assembler import Instruction
from .isa import INSTRUCTIONS, INSTRUCTION_SIZE, OPCODE_WIDTH

OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
FIELD_A_WIDTH = OPCODE_WIDTH


def decode_instruction(data: bytes, line: int = 1) -> Instruction:
    """Decode one instruction and reject unknown opcodes or reserved bits."""
    if len(data) != INSTRUCTION_SIZE:
        raise ValueError(
            f"instruction must contain {INSTRUCTION_SIZE} bytes"
        )
    word = int.from_bytes(data, byteorder="little", signed=False)
    opcode = word & OPCODE_MASK
    spec = next(
        (candidate for candidate in INSTRUCTIONS.values()
         if candidate.opcode == opcode),
        None,
    )
    if spec is None:
        raise ValueError(f"unknown opcode {opcode} at instruction {line}")

    b_mask = (1 << spec.b_width) - 1
    c_mask = (1 << spec.c_width) - 1
    b = (word >> FIELD_A_WIDTH) & b_mask
    c = (word >> spec.c_shift) & c_mask
    used_bits = max(
        FIELD_A_WIDTH + spec.b_width,
        spec.c_shift + spec.c_width,
    )
    if word >> used_bits:
        raise ValueError(
            f"non-zero reserved bits at instruction {line}"
        )
    return Instruction(spec.mnemonic, opcode, b, c, line)


def decode_program(data: bytes) -> list[Instruction]:
    """Decode a binary program containing consecutive six-byte commands."""
    if len(data) % INSTRUCTION_SIZE:
        raise ValueError(
            "binary program size must be divisible by "
            f"{INSTRUCTION_SIZE} bytes"
        )
    return [
        decode_instruction(
            data[offset : offset + INSTRUCTION_SIZE],
            line=offset // INSTRUCTION_SIZE + 1,
        )
        for offset in range(0, len(data), INSTRUCTION_SIZE)
    ]
