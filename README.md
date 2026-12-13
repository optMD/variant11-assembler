# Assembler for educational VM, variant 11

This project implements stage 1: parsing a human-readable assembly language
into an intermediate representation. It supports all four commands specified
for variant 11.

## Assembly language

Write one instruction per line. Mnemonics are case-insensitive, operands are
decimal or `0x`-prefixed hexadecimal non-negative integers, and operands may
be separated by commas or spaces. A `#` starts a comment; blank lines are
ignored.

| Mnemonic | Operand order | Field mapping | Limits |
|---|---|---|---|
| `LDC constant, destination_register` | Constant, destination register | `A=56`, `B=constant`, `C=destination_register` | `B`: 31 bits; `C`: 5 bits |
| `LOAD destination_register, address_register` | Destination register, address register holding the memory address | `A=35`, `B=destination_register`, `C=address_register` | Both operands: 5 bits |
| `STORE source_register, memory_address` | Source register, literal memory address | `A=48`, `B=source_register`, `C=memory_address` | `B`: 5 bits; `C`: 19 bits |
| `SUB register, memory_address` | Register operand, literal memory address | `A=43`, `B=register`, `C=memory_address` | `B`: 5 bits; `C`: 19 bits |

## Run

The CLI accepts the source path, output path, and optional test mode.

```sh
./run.sh examples/spec_tests.asm output.bin --test
```

Test mode prints each command's intermediate `A`, `B`, and `C` fields.

## Tests

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
