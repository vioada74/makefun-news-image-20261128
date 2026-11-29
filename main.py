"""Probe entrypoint for news-image-20261128.

Draws a placeholder front page. Replaced by the real implementation
(draw_frontpage.py + main.py) once the probe check passes.
"""

import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


def build(out_path):
    img = Image.new("RGB", (1024, 1024), (10, 18, 38))
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, 984, 984], outline=(212, 175, 55), width=4)
    draw.text((80, 480), "PROBE - 28 NOVEMBER 2026", fill=(240, 238, 225))
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    build(os.path.join(HERE, "entry.png"))
