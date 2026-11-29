import importlib.util
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Wallpaper Changer" / "wallpaperchanger.py"
EVIDENCE = []


def load_module():
    spec = importlib.util.spec_from_file_location("wallpaper_changer_task", SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def assert_margin_contract(function, image, top, left, bottom, right, color):
    original = image.copy()
    result = function(image, top, left, bottom, right, color)
    expected_size = (image.width + left + right, image.height + top + bottom)
    assert result.size == expected_size, (result.size, expected_size)
    assert result.mode == image.mode, (result.mode, image.mode)
    embedded = result.crop((left, top, left + image.width, top + image.height))
    assert embedded.tobytes() == image.tobytes(), "source pixels did not stay at the requested offset"
    assert image.tobytes() == original.tobytes(), "input image was mutated"
    if top or left:
        border_point = (0, 0)
    elif bottom:
        border_point = (0, result.height - 1)
    elif right:
        border_point = (result.width - 1, 0)
    else:
        border_point = None
    if border_point is not None:
        assert result.getpixel(border_point) == color
    return result


class AddMarginInvariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def test_smallest_input_with_zero_margins(self):
        image = self.module.Image.new("RGB", (1, 1), (10, 20, 30))
        expected = {"mode": "RGB", "size": (1, 1), "pixel": (10, 20, 30)}
        result = assert_margin_contract(self.module.add_margin, image, 0, 0, 0, 0, (0, 0, 0))
        actual = {"mode": result.mode, "size": result.size, "pixel": result.getpixel((0, 0))}
        EVIDENCE.append({
            "case": "smallest_input_zero_margins",
            "source_anchor": "Wallpaper Changer/wallpaperchanger.py:add_margin",
            "input": {"mode": "RGB", "size": (1, 1), "pixel": (10, 20, 30), "margins": [0, 0, 0, 0]},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_ordinary_input_and_margin_placement(self):
        image = self.module.Image.new("RGB", (2, 3))
        image.putdata([(1, 2, 3), (4, 5, 6), (7, 8, 9), (10, 11, 12), (13, 14, 15), (16, 17, 18)])
        color = (240, 230, 220)
        result = assert_margin_contract(self.module.add_margin, image, 1, 2, 3, 4, color)
        expected = {
            "mode": "RGB",
            "size": (8, 7),
            "top_left": color,
            "first_source_pixel": (1, 2, 3),
        }
        actual = {
            "mode": result.mode,
            "size": result.size,
            "top_left": result.getpixel((0, 0)),
            "first_source_pixel": result.getpixel((2, 1)),
        }
        EVIDENCE.append({
            "case": "ordinary_input_and_margin_placement",
            "source_anchor": "Wallpaper Changer/wallpaperchanger.py:add_margin",
            "input": {"mode": "RGB", "size": (2, 3), "margins": [1, 2, 3, 4], "color": color},
            "expected": expected,
            "actual": actual,
        })
        self.assertEqual(actual, expected)

    def test_seeded_property_for_one_hundred_valid_inputs(self):
        rng = random.Random(20261129)
        samples = []
        for index in range(100):
            width = rng.randint(1, 8)
            height = rng.randint(1, 8)
            margins = [rng.randint(0, 4) for _ in range(4)]
            color = tuple(rng.randint(0, 255) for _ in range(3))
            image = self.module.Image.new("RGB", (width, height))
            pixels = [tuple(rng.randint(0, 255) for _ in range(3)) for _ in range(width * height)]
            image.putdata(pixels)
            original_pixels = image.tobytes()
            top, left, bottom, right = margins
            result = assert_margin_contract(self.module.add_margin, image, top, left, bottom, right, color)
            expected = {
                "mode": "RGB",
                "size": (width + left + right, height + top + bottom),
                "embedded_source_pixels": True,
                "input_unchanged": True,
                "border_fill_matches": True,
            }
            embedded = result.crop((left, top, left + width, top + height))
            if top or left:
                observed_border = result.getpixel((0, 0))
            elif bottom:
                observed_border = result.getpixel((0, result.height - 1))
            elif right:
                observed_border = result.getpixel((result.width - 1, 0))
            else:
                observed_border = color
            actual = {
                "mode": result.mode,
                "size": result.size,
                "embedded_source_pixels": embedded.tobytes() == image.tobytes(),
                "input_unchanged": image.tobytes() == original_pixels,
                "border_fill_matches": observed_border == color,
            }
            self.assertEqual(actual, expected)
            samples.append({
                "index": index,
                "input": {"size": (width, height), "margins": margins, "color": color, "pixel_seed": 20261129},
                "expected": expected,
                "actual": actual,
            })
        EVIDENCE.append({
            "case": "seeded_property_cases",
            "source_anchor": "Wallpaper Changer/wallpaperchanger.py:add_margin",
            "seed": 20261129,
            "sample_count": len(samples),
            "samples": samples,
        })

    def test_invariant_check_rejects_deliberately_broken_result(self):
        image = self.module.Image.new("RGB", (1, 1), (1, 2, 3))

        def broken_add_margin(img, top, left, bottom, right, color):
            result = self.module.add_margin(img, top, left, bottom, right, color)
            return result.crop((0, 0, result.width - 1, result.height))

        with self.assertRaises(AssertionError):
            assert_margin_contract(broken_add_margin, image, 1, 1, 1, 1, (0, 0, 0))
        EVIDENCE.append({
            "case": "deliberate_mutation_probe",
            "source_anchor": "Wallpaper Changer/wallpaperchanger.py:add_margin",
            "input": {"size": (1, 1), "margins": [1, 1, 1, 1]},
            "expected": "invariant check raises AssertionError for a cropped result",
            "actual": "AssertionError observed",
        })


if __name__ == "__main__":
    unittest.main()
