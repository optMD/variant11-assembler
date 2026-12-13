"""Command-line interface for the variant 11 assembler."""

import argparse
import sys
from pathlib import Path

from .assembler import AssemblyError, assemble


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uvm-assembler",
        description="Assemble educational VM variant 11 programs.",
    )
    parser.add_argument("source", type=Path, help="assembly source file")
    parser.add_argument("output", type=Path, help="reserved output file path")
    parser.add_argument(
        "--test",
        action="store_true",
        help="print the intermediate representation",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        source_text = args.source.read_text(encoding="utf-8")
        program = assemble(source_text)
    except (OSError, AssemblyError) as exc:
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
    print(f"Assembled commands: {len(program)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
