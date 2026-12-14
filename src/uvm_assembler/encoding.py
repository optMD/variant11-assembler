"""Encode validated instruction records as six-byte little-endian words."""

from .assembler import Instruction
from .isa import BITS_PER_BYTE, INSTRUCTIONS, INSTRUCTION_SIZE, WORD_BITS

FIELD_A_WIDTH = 6


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack A, B and C at the bit offsets defined by variant 11."""
    spec = INSTRUCTIONS[instruction.mnemonic]
    word = instruction.a | (instruction.b << FIELD_A_WIDTH)
    word |= instruction.c << spec.c_shift
    return word.to_bytes(INSTRUCTION_SIZE, byteorder="little", signed=False)


def encode_program(program: list[Instruction]) -> bytes:
    """Encode all instructions and ensure no bit spills beyond six bytes."""
    output = bytearray()
    for instruction in program:
        encoded = encode_instruction(instruction)
        if len(encoded) * BITS_PER_BYTE != WORD_BITS:
            raise ValueError(
                "internal error: encoded instruction is not six bytes"
            )
        output.extend(encoded)
    return bytes(output)
