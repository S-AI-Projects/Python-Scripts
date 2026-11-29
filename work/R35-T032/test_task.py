import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "PNG To JPG" / "main.py"
EVIDENCE = []


def load_module():
    spec = importlib.util.spec_from_file_location("png_to_jpg_task", SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class PngToJpgBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def test_zero_matching_files(self):
        # Precondition: PNG To JPG/main.py:21,24 prints and iterates glob("*.png").
        output = io.StringIO()
        with patch.object(self.module, "glob", return_value=[]), contextlib.redirect_stdout(output):
            self.module.main()
        actual = {"stdout": output.getvalue(), "converted": []}
        expected = {"stdout": "[]\n", "converted": []}
        EVIDENCE.append({
            "case": "zero_matching_files",
            "source_anchor": "PNG To JPG/main.py:21,24",
            "input": {"glob_matches": []},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_smallest_supported_one_by_one_png(self):
        # Precondition: PNG To JPG/main.py:12-16 opens a PNG, converts to RGB, replaces "png"->"jpg", saves quality=95.
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "small.png"
            Image = self.module.Image
            Image.new("RGB", (1, 1), (20, 40, 60)).save(source, format="PNG")
            output_path = self.module.convert_png_to_jpg(str(source))
            with Image.open(output_path) as result:
                actual = {
                    "output_name": Path(output_path).name,
                    "format": result.format,
                    "mode": result.mode,
                    "size": result.size,
                }
        expected = {"output_name": "small.jpg", "format": "JPEG", "mode": "RGB", "size": (1, 1)}
        EVIDENCE.append({
            "case": "smallest_supported_one_by_one_png",
            "source_anchor": "PNG To JPG/main.py:12-16",
            "input": {"name": "small.png", "mode": "RGB", "size": (1, 1), "pixel": (20, 40, 60)},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_ordinary_rgba_input_becomes_rgb_jpeg(self):
        # Precondition: PNG To JPG/main.py:12-16 converts RGBA input to RGB before saving JPEG.
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "ordinary.png"
            Image = self.module.Image
            image = Image.new("RGBA", (2, 1))
            image.putdata([(255, 0, 0, 255), (0, 0, 255, 0)])
            image.save(source, format="PNG")
            output_path = self.module.convert_png_to_jpg(str(source))
            with Image.open(output_path) as result:
                actual = {
                    "output_name": Path(output_path).name,
                    "format": result.format,
                    "mode": result.mode,
                    "size": result.size,
                }
        expected = {"output_name": "ordinary.jpg", "format": "JPEG", "mode": "RGB", "size": (2, 1)}
        EVIDENCE.append({
            "case": "ordinary_rgba_input",
            "source_anchor": "PNG To JPG/main.py:12-16",
            "input": {"name": "ordinary.png", "mode": "RGBA", "size": (2, 1)},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
