"""Parse the variant 11 assembly language into field records."""

from dataclasses import dataclass

from .isa import INSTRUCTIONS

MIN_VALUE = 0
OPERAND_COUNT = 2


class AssemblyError(ValueError):
    """Raised when assembly source does not match the language or ISA."""


@dataclass(frozen=True)
class Instruction:
    mnemonic: str
    a: int
    b: int
    c: int
    line: int

    def fields(self) -> dict[str, int | str]:
        """Return the mnemonic and encoded field values."""
        return {
            "mnemonic": self.mnemonic,
            "A": self.a,
            "B": self.b,
            "C": self.c,
        }


def _parse_integer(token: str, line_number: int) -> int:
    """Parse one non-negative decimal or hexadecimal operand."""
    try:
        base = 16 if token.lower().startswith("0x") else 10
        value = int(token, base)
    except ValueError as exc:
        raise AssemblyError(
            f"line {line_number}: expected an integer, "
            f"got {token!r}"
        ) from exc
    if value < MIN_VALUE:
        raise AssemblyError(f"line {line_number}: values must be non-negative")
    return value


def _validate_field(value: int, width: int, role: str, line: int) -> None:
    """Reject an operand that cannot fit in its instruction field."""
    maximum = (1 << width) - 1
    if value > maximum:
        raise AssemblyError(
            f"line {line}: {role} {value} does not fit in "
            f"{width} bits (maximum {maximum})"
        )


def _parse_instruction(raw_line: str, line_number: int) -> Instruction | None:
    """Parse one non-empty source line and validate both operands."""
    line = raw_line.split("#", maxsplit=1)[0].strip()
    if not line:
        return None
    tokens = line.replace(",", " ").split()
    mnemonic = tokens[0].upper()
    spec = INSTRUCTIONS.get(mnemonic)
    if spec is None:
        allowed = ", ".join(INSTRUCTIONS)
        raise AssemblyError(
            f"line {line_number}: unknown mnemonic {tokens[0]!r}; "
            f"expected one of: {allowed}"
        )
    if len(tokens) != OPERAND_COUNT + 1:
        raise AssemblyError(
            f"line {line_number}: {mnemonic} expects "
            f"{OPERAND_COUNT} operands"
        )

    first = _parse_integer(tokens[1], line_number)
    second = _parse_integer(tokens[2], line_number)
    _validate_field(first, spec.b_width, spec.operands[0], line_number)
    _validate_field(second, spec.c_width, spec.operands[1], line_number)
    return Instruction(mnemonic, spec.opcode, first, second, line_number)


def assemble(source: str) -> list[Instruction]:
    """Translate source lines into validated A/B/C field records."""
    program = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        instruction = _parse_instruction(raw_line, line_number)
        if instruction is not None:
            program.append(instruction)
    return program
