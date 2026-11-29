# Importing required modules
from glob import glob
from PIL import Image


def convert_png_to_jpg(img_file):
    """Convert one PNG to RGB JPEG at quality 95 and return its output path.

    The original script supports files selected by the ``*.png`` glob. It
    converts the decoded image to RGB and replaces every
    occurrence of ``png`` in the input path with ``jpg`` for the output name.
    """
    img = Image.open(img_file)
    rgb_img = img.convert("RGB")
    output_path = img_file.replace("png", "jpg")
    rgb_img.save(output_path, quality=95)
    return output_path


def main():
    # Printing list of .png files
    print(glob("*.png"))

    # Main loop
    for img_file in glob("*.png"):
        convert_png_to_jpg(img_file)


if __name__ == "__main__":
    main()
