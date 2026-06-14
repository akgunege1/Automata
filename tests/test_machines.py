from pathlib import Path
import unittest

from turinglab import SingleTapeTM


ROOT = Path(__file__).resolve().parents[1]


class TestDesignedMachines(unittest.TestCase):
    def machine(self, name: str) -> SingleTapeTM:
        return SingleTapeTM.from_yaml(ROOT / "machines" / name)

    def test_unary_to_binary(self) -> None:
        tm = self.machine("unary_to_binary.yaml")
        cases = {"": "0", "1": "1", "11": "10", "111": "11", "11111": "101"}
        for input_string, expected in cases.items():
            result = tm.run(input_string)
            self.assertTrue(result.accepted)
            self.assertEqual(result.final_tape, expected)

    def test_binary_compare_accept_cases(self) -> None:
        tm = self.machine("binary_compare.yaml")
        for input_string in ["10#1", "1011#1010", "111#10"]:
            self.assertTrue(tm.run(input_string).accepted)

    def test_binary_compare_reject_cases(self) -> None:
        tm = self.machine("binary_compare.yaml")
        for input_string in ["1#10", "101#101", "0#1", "10#"]:
            self.assertFalse(tm.run(input_string).accepted)

    def test_string_copy_outputs_duplicate(self) -> None:
        tm = self.machine("string_copy.yaml")
        cases = {"": "#", "a": "a#a", "b": "b#b", "abba": "abba#abba", "baab": "baab#baab"}
        for input_string, expected in cases.items():
            result = tm.run(input_string)
            self.assertTrue(result.accepted)
            self.assertEqual(result.final_tape, expected)

    def test_student_choice_binary_divisible_by_four(self) -> None:
        tm = self.machine("student_choice.yaml")
        for input_string in ["0", "100", "1000", "1100"]:
            self.assertTrue(tm.run(input_string).accepted)
        for input_string in ["", "1", "10", "101", "111"]:
            self.assertFalse(tm.run(input_string).accepted)


if __name__ == "__main__":
    unittest.main()
