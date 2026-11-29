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
        # Preconditions:
        # - Password Generator/PasswordGenerator.py:4 defines characters = ['@', '#', '$', '%', '&', '?']
        # - Password Generator/PasswordGenerator.py:23 requires >= 2 letters (pass_len >= 4 leaves >= 2)
        # - Password Generator/PasswordGenerator.py:26 requires >= 1 digit and >= 1 symbol
        # - Password Generator/PasswordGenerator.py:37 requires >= 1 uppercase and >= 1 lowercase
        # - Password Generator/PasswordGenerator.py:43-54 builds category-ordered password and 5-tuple
        characters_before = list(self.module.characters)
        self.assertEqual(characters_before, ["@", "#", "$", "%", "&", "?"])
        expected = ("Aa0@", 1, 1, 1, 1)
        draws = [2, 1, 1, 65, 97, 0]
        with patch.object(self.module.rr, "randint", side_effect=draws), patch.object(
            self.module.rr, "choice", return_value="@"
        ) as mock_choice:
            actual = self.module.generate_password(4)
        mock_choice.assert_called_once_with(self.module.characters)
        self.assertEqual(self.module.characters, characters_before)
        EVIDENCE.append({
            "case": "smallest_supported_length",
            "source_anchor": "Password Generator/PasswordGenerator.py:4,7,23,26,37,43-54",
            "input": {"pass_len": 4, "randint_draws": draws, "symbol_draws": ["@"]},
            "expected": list(expected),
            "actual": list(actual),
            "characters_unmutated": self.module.characters == characters_before,
        })
        self.assertEqual(actual, expected)

    def test_ordinary_length_and_repeated_symbol(self):
        # Preconditions:
        # - Password Generator/PasswordGenerator.py:4 defines characters = ['@', '#', '$', '%', '&', '?']
        # - Password Generator/PasswordGenerator.py:23,26,37,43-54 partition 8 chars into (2, 2, 2, 2)
        # - Password Generator/PasswordGenerator.py:52 draws each symbol independently from characters
        characters_before = list(self.module.characters)
        expected = ("ABcd12##", 2, 2, 2, 2)
        draws = [4, 2, 2, 65, 66, 99, 100, 1, 2]
        with patch.object(self.module.rr, "randint", side_effect=draws), patch.object(
            self.module.rr, "choice", side_effect=["#", "#"]
        ):
            actual = self.module.generate_password(8)
        self.assertEqual(self.module.characters, characters_before)
        EVIDENCE.append({
            "case": "ordinary_length_with_repeated_symbol",
            "source_anchor": "Password Generator/PasswordGenerator.py:4,7,23,26,37,52-54",
            "input": {"pass_len": 8, "randint_draws": draws, "symbol_draws": ["#", "#"]},
            "expected": list(expected),
            "actual": list(actual),
            "characters_unmutated": self.module.characters == characters_before,
        })
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()
