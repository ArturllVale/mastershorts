#!/usr/bin/env python3
"""Regenerate the watermark asset used by backend.postprocessing.

The generated file is always written beside this script, independent of the
current working directory. A local repository font is used as a portable
fallback when the operating-system font is unavailable.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_PATH = Path(__file__).with_name("watermark.png")

SCALE = 4
HEIGHT = 64 * SCALE
PADDING = 6 * SCALE
TEXT = "MasterShorts"


def load_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = (
        (Path("/System/Library/Fonts/HelveticaNeue.ttc"), 1),
        (Path("C:/Windows/Fonts/arialbd.ttf"), 0),
        (Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"), 0),
        (ROOT_DIR / "assets" / "fonts" / "Montserrat-Bold.ttf", 0),
    )
    for path, index in candidates:
        if not path.is_file():
            continue
        try:
            return ImageFont.truetype(str(path), size, index=index)
        except OSError:
            continue
    raise FileNotFoundError(
        "No supported watermark font found. Install Arial/Helvetica/Liberation "
        "Sans or restore assets/fonts/Montserrat-Bold.ttf."
    )


def main() -> None:
    font = load_font(38 * SCALE)
    probe = Image.new("RGBA", (10, 10))
    text_bounds = ImageDraw.Draw(probe).textbbox((0, 0), TEXT, font=font)
    text_width = text_bounds[2] - text_bounds[0]
    text_height = text_bounds[3] - text_bounds[1]

    mark_size = 40 * SCALE
    gap = 12 * SCALE
    width = mark_size + gap + text_width + PADDING * 2
    image = Image.new("RGBA", (width, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    mark_x = PADDING
    mark_y = (HEIGHT - mark_size) // 2
    radius = int(mark_size * 0.28)
    draw.rounded_rectangle(
        [mark_x, mark_y, mark_x + mark_size, mark_y + mark_size],
        radius=radius,
        outline=(255, 255, 255, 255),
        width=int(3.5 * SCALE),
    )

    triangle = mark_size * 0.30
    center_x = mark_x + mark_size / 2
    center_y = mark_y + mark_size / 2
    draw.polygon(
        [
            (center_x - triangle * 0.55, center_y - triangle),
            (center_x - triangle * 0.55, center_y + triangle),
            (center_x + triangle * 0.85, center_y),
        ],
        fill=(255, 255, 255, 255),
    )
    draw.text(
        (
            mark_x + mark_size + gap - text_bounds[0],
            (HEIGHT - text_height) // 2 - text_bounds[1],
        ),
        TEXT,
        font=font,
        fill=(255, 255, 255, 255),
    )

    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), (0, 0), image.getchannel("A"))
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(2.5 * SCALE)))
    result = Image.alpha_composite(shadow, image)

    result.save(OUTPUT_PATH)
    print(f"Watermark saved to {OUTPUT_PATH} ({result.width}x{result.height})")


if __name__ == "__main__":
    main()
