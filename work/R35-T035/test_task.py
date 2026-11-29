import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "JSON to CSV 2" / "main.py"
EVIDENCE = []


def load_module():
    spec = importlib.util.spec_from_file_location("json_to_csv_task", SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class JsonToCsvRepeatabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def write_json(self, path, value):
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_smallest_valid_input(self):
        # Preconditions & dependencies:
        # - JSON to CSV 2/main.py:5-23 reads json_path and writes csv_path (no hidden global/network/clock state)
        # - JSON to CSV 2/main.py:19-23 writes row 0 keys as header, then each row's values
        expected = "name\r\nA\r\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.json"
            output = root / "output.csv"
            self.write_json(source, [{"name": "A"}])
            self.module.convert_json_to_csv(source, output)
            actual = output.read_bytes().decode("utf-8")
        EVIDENCE.append({
            "case": "smallest_valid_input",
            "source_anchor": "JSON to CSV 2/main.py:5-23",
            "observable_dependencies": ["local file read (json_path)", "local file write (csv_path)"],
            "input": [{"name": "A"}],
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_ordinary_rows_keep_header_and_value_order(self):
        # Precondition: JSON to CSV 2/main.py:18-23 preserves first row key order and value order
        expected = "id,label\r\n1,first\r\n2,second\r\n"
        rows = [{"id": 1, "label": "first"}, {"id": 2, "label": "second"}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.json"
            output = root / "output.csv"
            self.write_json(source, rows)
            self.module.convert_json_to_csv(source, output)
            actual = output.read_bytes().decode("utf-8")
        EVIDENCE.append({
            "case": "ordinary_rows",
            "source_anchor": "JSON to CSV 2/main.py:5-23",
            "observable_dependencies": ["local file read (json_path)", "local file write (csv_path)"],
            "input": rows,
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_repeated_calls_and_changed_input_are_isolated(self):
        # Precondition: JSON to CSV 2/main.py:12-23 re-opens json_path and csv_path on every call with no module-level state
        same_expected = "value\r\n1\r\n"
        changed_expected = "value\r\n2\r\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.json"
            first = root / "first.csv"
            repeated = root / "repeated.csv"
            changed = root / "changed.csv"
            self.write_json(source, [{"value": 1}])
            self.module.convert_json_to_csv(source, first)
            first_actual = first.read_bytes().decode("utf-8")
            self.module.convert_json_to_csv(source, repeated)
            repeated_actual = repeated.read_bytes().decode("utf-8")
            self.write_json(source, [{"value": 2}])
            self.module.convert_json_to_csv(source, changed)
            changed_actual = changed.read_bytes().decode("utf-8")
            first_after_change = first.read_bytes().decode("utf-8")
        actual = {
            "first": first_actual,
            "repeated": repeated_actual,
            "changed": changed_actual,
            "first_after_change": first_after_change,
        }
        expected = {
            "first": same_expected,
            "repeated": same_expected,
            "changed": changed_expected,
            "first_after_change": same_expected,
        }
        EVIDENCE.append({
            "case": "repeatability_and_input_isolation",
            "source_anchor": "JSON to CSV 2/main.py:5-23",
            "observable_dependencies": ["local file read (json_path)", "local file write (csv_path)"],
            "input_sequence": [[{"value": 1}], [{"value": 1}], [{"value": 2}]],
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
