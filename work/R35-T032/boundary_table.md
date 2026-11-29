# PNG to JPG boundary table

Contract anchors: `PNG To JPG/main.py:12-16` opens PNG files, converts to `"RGB"`, replaces `"png"` with `"jpg"`, and writes JPEG at quality `95`; `PNG To JPG/main.py:21-25` prints and iterates `glob("*.png")`.

| Case | Input | Source line | Expected behavior | Check |
| --- | --- | --- | --- | --- |
| No matches | Empty `*.png` glob | `PNG To JPG/main.py:21,24` | Print `[]` and write nothing. | `test_zero_matching_files` |
| Smallest image | Valid 1x1 RGB PNG | `PNG To JPG/main.py:12-16` | Produce a 1x1 RGB JPEG at the derived `.jpg` path. | `test_smallest_supported_one_by_one_png` |
| Ordinary image | 2x1 RGBA PNG | `PNG To JPG/main.py:12-16` | Produce a 2x1 RGB JPEG. | `test_ordinary_rgba_input_becomes_rgb_jpeg` |

The script has no defined corrupt-image rejection policy. These checks preserve that boundary.
