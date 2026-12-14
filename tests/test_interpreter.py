import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as element_tree

from uvm_assembler import assemble, encode_program
from uvm_assembler.interpreter import ExecutionError, Machine


class InterpreterTests(unittest.TestCase):
    def test_decodes_and_executes_specification_commands(self):
        binary = bytes.fromhex(
            "F8 F4 00 00 20 02 "
            "23 FE 00 00 00 00 "
            "70 CC 1E 00 00 00"
        )
        machine = Machine.from_binary(binary)
        self.assertEqual(machine.run(), 3)
        self.assertEqual(machine.registers[17], 979)

    def test_copy_array_program_copies_values_in_unified_memory(self):
        example = Path(__file__).parents[1] / "examples" / "copy_array.asm"
        program = assemble(example.read_text(encoding="utf-8"))
        machine = Machine.from_binary(encode_program(program))

        self.assertEqual(machine.run(), 20)
        self.assertEqual(machine.memory[100:104], [6, 9, 15, 23])
        self.assertEqual(machine.memory[200:204], [6, 9, 15, 23])

    def test_writes_inclusive_xml_memory_range(self):
        machine = Machine.from_binary(b"")
        machine.memory[40:43] = [12, 0, 99]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.xml"
            machine.dump_xml(str(path), 40, 42)
            root = element_tree.parse(path).getroot()

        values = [
            (int(cell.attrib["address"]), int(cell.text))
            for cell in root.findall("cell")
        ]
        self.assertEqual(root.tag, "memory")
        self.assertEqual(root.attrib, {"start": "40", "end": "42"})
        self.assertEqual(values, [(40, 12), (41, 0), (42, 99)])

    def test_rejects_misaligned_binary(self):
        with self.assertRaisesRegex(ExecutionError, "divisible by 6"):
            Machine.from_binary(b"bad")

    def test_stage_three_reports_sub_as_not_yet_implemented(self):
        binary = encode_program(assemble("SUB 0, 1"))
        machine = Machine.from_binary(binary)
        with self.assertRaisesRegex(ExecutionError, "not implemented"):
            machine.run()


if __name__ == "__main__":
    unittest.main()
