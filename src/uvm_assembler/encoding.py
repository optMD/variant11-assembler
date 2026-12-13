"""Encode validated instruction records as six-byte little-endian words."""

from .assembler import Instruction
from .isa import INSTRUCTIONS, INSTRUCTION_SIZE, WORD_BITS


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack A, B and C at the bit offsets defined by variant 11."""
    spec = INSTRUCTIONS[instruction.mnemonic]
    word = instruction.a | (instruction.b << 6)
    word |= instruction.c << spec.c_shift
    return word.to_bytes(INSTRUCTION_SIZE, byteorder="little", signed=False)


def encode_program(program: list[Instruction]) -> bytes:
    """Encode all instructions and ensure no bit spills beyond six bytes."""
    output = bytearray()
    for instruction in program:
        encoded = encode_instruction(instruction)
        if len(encoded) * 8 != WORD_BITS:
            raise ValueError(
                "internal error: encoded instruction is not six bytes"
            )
        output.extend(encoded)
    return bytes(output)
