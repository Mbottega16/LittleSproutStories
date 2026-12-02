"""Remove the paper square behind each painted spot icon.

Reads assets/icon-<name>.webp and writes assets/spot-<name>.webp with a clear
background, so the painting sits straight on the page with no box around it.

Usage: python scripts/cut_out_spot_icons.py
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
NAMES = ["decodable", "tapwords", "feelings", "checks", "parents", "teachers", "kids"]
MARK = (255, 0, 255)


def cut(name):
    img = Image.open(ROOT / "assets" / f"icon-{name}.webp").convert("RGB")
    # flood the paper from the border, so pale areas inside the drawing stay
    work = img.filter(ImageFilter.GaussianBlur(1.2))
    w, h = work.size
    edge = [(x, y) for x in range(0, w, 16) for y in (0, h - 1)]
    edge += [(x, y) for y in range(0, h, 16) for x in (0, w - 1)]
    for point in edge:
        if work.getpixel(point) != MARK:
            ImageDraw.floodfill(work, point, MARK, thresh=30)
    paper = ImageChops.difference(work, Image.new("RGB", work.size, MARK)).convert("L")
    alpha = paper.point(lambda v: 255 if v else 0).filter(ImageFilter.GaussianBlur(1.6))
    out = img.convert("RGBA")
    out.putalpha(alpha)
    out = out.crop(alpha.point(lambda v: 255 if v > 20 else 0).getbbox())
    side = max(out.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(out, ((side - out.width) // 2, (side - out.height) // 2))
    square.resize((240, 240), Image.LANCZOS).save(
        ROOT / "assets" / f"spot-{name}.webp", "WEBP", quality=90, method=6)


if __name__ == "__main__":
    for n in NAMES:
        cut(n)
        print(f"assets/spot-{n}.webp")
