from pathlib import Path
import unittest

from turinglab import SingleTapeTM


ROOT = Path(__file__).resolve().parents[1]


class TestSingleTapeEngine(unittest.TestCase):
    def machine(self, name: str) -> SingleTapeTM:
        return SingleTapeTM.from_yaml(ROOT / "machines" / name)

    def test_binary_increment_accepts_and_rewrites_tape(self) -> None:
        result = self.machine("binary_increment.yaml").run("1011", max_steps=1000)
        self.assertTrue(result.accepted)
        self.assertEqual(result.reason, "accept")
        self.assertEqual(result.final_tape.strip("B"), "1100")

    def test_binary_increment_handles_all_carry(self) -> None:
        result = self.machine("binary_increment.yaml").run("111", max_steps=1000)
        self.assertTrue(result.accepted)
        self.assertEqual(result.final_tape.strip("B"), "1000")

    def test_history_records_initial_and_final_configurations(self) -> None:
        result = self.machine("unary_increment.yaml").run("11")
        self.assertGreaterEqual(len(result.history), 2)
        self.assertEqual(result.history[0].state, "q0")
        self.assertEqual(result.history[-1].state, "q_accept")

    def test_even_a_accepts_even_lengths(self) -> None:
        tm = self.machine("even_a.yaml")
        for input_string in ["", "aa", "aaaa"]:
            self.assertTrue(tm.run(input_string).accepted)

    def test_even_a_rejects_odd_lengths(self) -> None:
        tm = self.machine("even_a.yaml")
        for input_string in ["a", "aaa", "aaaaa"]:
            result = tm.run(input_string)
            self.assertFalse(result.accepted)
            self.assertEqual(result.reason, "reject")

    def test_timeout_is_reported(self) -> None:
        result = self.machine("binary_increment.yaml").run("1011", max_steps=2)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "timeout")

    def test_invalid_yaml_raises_value_error(self) -> None:
        bad_file = ROOT / "tests" / "bad_machine.yaml"
        bad_file.write_text('{"name": "bad"}', encoding="utf-8")
        try:
            with self.assertRaises(ValueError):
                SingleTapeTM.from_yaml(bad_file)
        finally:
            bad_file.unlink(missing_ok=True)

    def test_verbose_output_marks_head(self) -> None:
        result = self.machine("unary_increment.yaml").run("1", verbose=True)
        self.assertTrue(result.accepted)


if __name__ == "__main__":
    unittest.main()
