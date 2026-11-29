# PNG to JPG boundary table

Contract anchors: the converter opens PNG files, converts to RGB, writes JPEG at quality 95, and selects inputs with `glob("*.png")`.

| Case | Input | Expected behavior | Check |
| --- | --- | --- | --- |
| No matches | Empty `*.png` glob | Print `[]` and write nothing. | `test_zero_matching_files` |
| Smallest image | Valid 1x1 RGB PNG | Produce a 1x1 RGB JPEG at the derived `.jpg` path. | `test_smallest_supported_one_by_one_png` |
| Ordinary image | 2x1 RGBA PNG | Produce a 2x1 RGB JPEG. | `test_ordinary_rgba_input_becomes_rgb_jpeg` |

The script has no defined corrupt-image rejection policy. These checks preserve that boundary.
