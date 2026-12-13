import unittest

from uvm_assembler import AssemblyError, assemble, encode_program


class AssemblerTests(unittest.TestCase):
    def test_variant_11_specification_encodings(self):
        source = """
        LDC 979, 17
        LOAD 24, 31
        STORE 17, 985
        SUB 20, 696
        """
        program = assemble(source)
        self.assertEqual(
            [instruction.fields() for instruction in program],
            [
                {"mnemonic": "LDC", "A": 56, "B": 979, "C": 17},
                {"mnemonic": "LOAD", "A": 35, "B": 24, "C": 31},
                {"mnemonic": "STORE", "A": 48, "B": 17, "C": 985},
                {"mnemonic": "SUB", "A": 43, "B": 20, "C": 696},
            ],
        )
        self.assertEqual(
            encode_program(program),
            bytes.fromhex(
                "F8 F4 00 00 20 02 "
                "23 FE 00 00 00 00 "
                "70 CC 1E 00 00 00 "
                "2B C5 15 00 00 00"
            ),
        )

    def test_ignores_blank_lines_comments_and_accepts_hex(self):
        program = assemble("\n # comment\nLDC 0x3D3, 0x11 # operands\n")
        self.assertEqual(len(program), 1)
        fields = (program[0].a, program[0].b, program[0].c)
        self.assertEqual(fields, (56, 979, 17))

    def test_rejects_unknown_mnemonic(self):
        with self.assertRaisesRegex(AssemblyError, "unknown mnemonic"):
            assemble("JMP 1, 2")

    def test_rejects_wrong_operand_count(self):
        with self.assertRaisesRegex(AssemblyError, "expects 2 operands"):
            assemble("SUB 20")

    def test_rejects_values_outside_field_width(self):
        with self.assertRaisesRegex(AssemblyError, "does not fit"):
            assemble("LDC 2147483648, 0")
        with self.assertRaisesRegex(AssemblyError, "does not fit"):
            assemble("STORE 0, 524288")

    def test_rejects_negative_values(self):
        with self.assertRaisesRegex(AssemblyError, "non-negative"):
            assemble("LDC -1, 0")


if __name__ == "__main__":
    unittest.main()
