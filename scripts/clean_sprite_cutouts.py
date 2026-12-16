"""Clean up character cut-outs: white paper left between legs and arms, and
floating bits (question marks, motion lines, splashes) around the figure.

Run after importing new character art, then look at the sprites: white shirts
and eyes are protected by position, not understood.

Usage:  python scripts/clean_sprite_cutouts.py          # fix sprites in place
        python scripts/clean_sprite_cutouts.py --check  # list, change nothing
Needs numpy and Pillow.
"""
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

SPRITES = Path(__file__).resolve().parent.parent / "assets" / "sprites"
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def components(mask):
    height, width = mask.shape
    seen = np.zeros_like(mask)
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        queue = deque([(y0, x0)])
        seen[y0, x0] = True
        pixels = []
        while queue:
            y, x = queue.popleft()
            pixels.append((y, x))
            for dy, dx in NEIGHBOURS:
                a, b = y + dy, x + dx
                if 0 <= a < height and 0 <= b < width and mask[a, b] and not seen[a, b]:
                    seen[a, b] = True
                    queue.append((a, b))
        yield np.array(pixels)


def is_clothing_or_face(name, cy, cx):
    middle = abs(cx - 0.5)
    if cy < 0.42 and middle < 0.14:                     # eyes and teeth
        return True
    # Maya's white top and Marcus's pale shirt stripe
    return name.startswith(("maya", "marcus")) and cy < 0.62 and middle < 0.25


def clean(path):
    img = np.array(Image.open(path).convert("RGBA"))
    height, width = img.shape[:2]
    rgb = img[..., :3].astype(int)
    alpha = img[..., 3]
    drop = np.zeros((height, width), bool)

    parts = sorted(components(alpha > 30), key=len, reverse=True)
    for part in parts[1:]:
        low = part[:, 0].mean() / height >= 0.8        # the painted ground shadow stays
        if len(part) < 25 or (not low and len(part) < 0.08 * len(parts[0])):
            drop[part[:, 0], part[:, 1]] = True

    white = (alpha > 200) & (rgb.min(-1) > 232) & (rgb.max(-1) - rgb.min(-1) < 16)
    fringe = (rgb.min(-1) > 205) & (rgb.max(-1) - rgb.min(-1) < 30)
    for part in components(white):
        cy, cx = part[:, 0].mean() / height, part[:, 1].mean() / width
        if len(part) < max(30, height * width / 500) or cy >= 0.9 or is_clothing_or_face(path.name, cy, cx):
            continue
        drop[part[:, 0], part[:, 1]] = True
        for y, x in part:                              # take the pale rim with it
            for dy, dx in NEIGHBOURS:
                a, b = y + dy, x + dx
                if 0 <= a < height and 0 <= b < width and fringe[a, b]:
                    drop[a, b] = True

    if path.name == "james_happy_jumping.png":         # a blue splash under his feet
        rows = np.arange(height)[:, None] > 0.65 * height
        drop |= rows & (rgb[..., 1] > 185) & (rgb[..., 2] > 200) & (rgb[..., 2] >= rgb[..., 0])

    changed = int((drop & (alpha > 0)).sum())
    if changed:
        img[drop] = 0
    return changed, Image.fromarray(img)


def main():
    check = "--check" in sys.argv
    total = 0
    for path in sorted(SPRITES.glob("*.png")):
        changed, img = clean(path)
        if changed < 4:
            continue
        total += 1
        if check:
            print(f"{path.name}: {changed} pixels")
        else:
            img.quantize(255, method=Image.Quantize.FASTOCTREE).save(path, optimize=True)
    print(f"{total} sprite(s) {'need cleaning' if check else 'cleaned'}")


if __name__ == "__main__":
    main()
