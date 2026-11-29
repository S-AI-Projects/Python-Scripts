import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Password Generator" / "PasswordGenerator.py"
EVIDENCE = []

def load_module():
    spec = importlib.util.spec_from_file_location("password_generator_task", SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

class GeneratePasswordContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def test_smallest_supported_length(self):
        # pass_len=4 forces one uppercase, lowercase, digit, and symbol.
        expected = ("Aa0@", 1, 1, 1, 1)
        draws = [2, 1, 1, 65, 97, 0]
        with patch.object(self.module.rr, "randint", side_effect=draws), patch.object(
            self.module.rr, "choice", return_value="@"
        ):
            actual = self.module.generate_password(4)
        EVIDENCE.append({
            "case": "smallest_supported_length",
            "input": {"pass_len": 4, "randint_draws": draws, "symbol_draws": ["@"]},
            "expected": expected, "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_ordinary_length_and_repeated_symbol(self):
        expected = ("ABcd12##", 2, 2, 2, 2)
        draws = [4, 2, 2, 65, 66, 99, 100, 1, 2]
        with patch.object(self.module.rr, "randint", side_effect=draws), patch.object(
            self.module.rr, "choice", side_effect=["#", "#"]
        ):
            actual = self.module.generate_password(8)
        EVIDENCE.append({
            "case": "ordinary_length_with_repeated_symbol",
            "input": {"pass_len": 8, "randint_draws": draws, "symbol_draws": ["#", "#"]},
            "expected": expected, "actual": actual,
        })
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()
