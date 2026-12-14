"""Command-line interface for the variant 11 assembler."""

import argparse
import sys
from pathlib import Path

from .assembler import AssemblyError, assemble
from .encoding import encode_program


def _parser() -> argparse.ArgumentParser:
    """Define assembler input, output, and test-mode options."""
    parser = argparse.ArgumentParser(
        prog="uvm-assembler",
        description="Assemble educational VM variant 11 programs.",
    )
    parser.add_argument("source", type=Path, help="assembly source file")
    parser.add_argument("output", type=Path, help="binary output file")
    parser.add_argument(
        "--test",
        action="store_true",
        help="print intermediate fields and encoded bytes",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Read source, assemble it, write machine code, and report errors."""
    args = _parser().parse_args(argv)
    try:
        source_text = args.source.read_text(encoding="utf-8")
        program = assemble(source_text)
        machine_code = encode_program(program)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(machine_code)
    except (OSError, AssemblyError, OverflowError) as exc:
        print(f"uvm-assembler: {exc}", file=sys.stderr)
        return 2

    if args.test:
        print("Intermediate representation:")
        for index, instruction in enumerate(program, start=1):
            fields = instruction.fields()
            print(
                f"{index}: {fields['mnemonic']} "
                f"A={fields['A']}, B={fields['B']}, C={fields['C']}"
            )
        print("Machine code:")
        for offset in range(0, len(machine_code), 6):
            encoded = machine_code[offset : offset + 6]
            print(", ".join(f"0x{byte:02X}" for byte in encoded))

    print(f"Assembled commands: {len(program)}")
    print(f"Binary size: {len(machine_code)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
