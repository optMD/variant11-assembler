"""Command-line interface for running a variant 11 binary program."""

import argparse
import sys
from pathlib import Path

from .interpreter import ExecutionError, Machine


def _parser() -> argparse.ArgumentParser:
    """Define binary input, XML output, and memory-range arguments."""
    parser = argparse.ArgumentParser(
        prog="uvm-interpreter",
        description="Run a variant 11 binary program and dump VM memory.",
    )
    parser.add_argument("program", type=Path, help="six-byte instruction file")
    parser.add_argument("dump", type=Path, help="XML memory dump file")
    parser.add_argument("start", type=int, help="first memory address")
    parser.add_argument("end", type=int, help="last memory address")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Load, execute, and dump a VM program from command-line arguments."""
    args = _parser().parse_args(argv)
    try:
        binary = args.program.read_bytes()
        machine = Machine.from_binary(binary)
        count = machine.run()
        args.dump.parent.mkdir(parents=True, exist_ok=True)
        machine.dump_xml(str(args.dump), args.start, args.end)
    except (OSError, ExecutionError, ValueError) as exc:
        print(f"uvm-interpreter: {exc}", file=sys.stderr)
        return 2

    print(f"Executed commands: {count}")
    print(f"Memory dump: {args.dump}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
