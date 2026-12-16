"""Paint Garden Harvest's falling items (sunflower, tomato, spoiled tomato).

Uses the brush from paint_logo.py so the items match the book art.

Usage:  python scripts/paint_garden_items.py
Needs numpy and Pillow. The output is the same on every run (fixed seeds).
"""
import numpy as np

from paint_logo import INK, ROOT, Paper, bezier, blur, circle, mask_of, path

OUT = ROOT / "assets" / "games"
LEAF = (96, 150, 76)


def leaf(p, base, tip, bulge, seed, color=LEAF):
    base, tip = np.array(base, float), np.array(tip, float)
    d = tip - base
    n = np.array([-d[1], d[0]]) / np.hypot(*d) * bulge
    a = bezier(base, base + d * 0.3 + n, base + d * 0.7 + n, tip)
    b = bezier(tip, base + d * 0.7 - n, base + d * 0.3 - n, base)
    shape = np.concatenate([a, b])
    p.wash(shape, color, seed, strength=0.95, wobble=5)
    p.ink(a, seed + 1, width=8)
    p.ink(b, seed + 2, width=8)


def sunflower():
    p = Paper()
    p.ink(bezier((512, 560), (500, 700), (540, 820), (512, 990)), 5, width=38, alpha=0.9)
    p.wash(path(((500, 560), (486, 700), (526, 820), (498, 990)),
                ((498, 990), (512, 1000), (520, 1000), (532, 990)),
                ((532, 990), (556, 820), (516, 700), (528, 560))), (96, 140, 66), 6, strength=1.0, wobble=3)
    leaf(p, (505, 850), (210, 760), 100, 11)
    leaf(p, (522, 900), (800, 790), 100, 17)
    centre = np.array((512, 390), float)
    for ring, (count, reach, colour, offset) in enumerate(
            ((14, 372, (240, 164, 40), 0.22), (14, 330, (252, 196, 52), 0.0))):
        for i in range(count):
            t = 2 * np.pi * i / count + offset
            u = np.array((np.cos(t), np.sin(t)))
            leaf_colour = colour
            leaf(p, centre + u * 110, centre + u * reach, 64, 100 + ring * 200 + i * 5, leaf_colour)
    disc = circle(512, 390, 165)
    p.wash(disc, (132, 82, 42), 41, strength=1.0, wobble=6)
    p.wash(circle(520, 400, 105), (92, 54, 30), 43, strength=0.8, wobble=9)
    rng = np.random.default_rng(9)
    for _ in range(46):
        r, t = 140 * np.sqrt(rng.random()), rng.random() * 6.28
        p.over((66, 38, 22), blur(mask_of(circle(512 + r * np.cos(t), 390 + r * np.sin(t), 9, 16)), 1) * 0.75)
    p.ink(disc, 45, width=9)
    return p.image()


def tomato_body(cx=512, cy=570):
    return path(((cx, cy - 290), (cx + 250, cy - 380), (cx + 440, cy - 130), (cx + 390, cy + 100)),
                ((cx + 390, cy + 100), (cx + 340, cy + 340), (cx + 110, cy + 370), (cx, cy + 350)),
                ((cx, cy + 350), (cx - 110, cy + 370), (cx - 340, cy + 340), (cx - 390, cy + 100)),
                ((cx - 390, cy + 100), (cx - 440, cy - 130), (cx - 250, cy - 380), (cx, cy - 290)))


def calyx(p, tips, colour, seed):
    for i, tip in enumerate(tips):
        leaf(p, (512, 300), tip, 52, seed + i * 5, colour)


def tomato():
    p = Paper()
    body = tomato_body()
    p.wash(body, (216, 66, 48), 201, strength=1.0, rim=1.4, bloom_strength=0.12)
    p.wash(circle(600, 700, 230), (170, 36, 40), 203, strength=0.4, wobble=30, rim=0.1, soft=30, bloom_strength=0)
    p.over((255, 240, 226), blur(mask_of(circle(355, 455, 62)), 26) * 0.85)
    p.ink(body, 205, width=10)
    calyx(p, ((250, 330), (360, 150), (640, 140), (780, 340), (540, 430)), LEAF, 210)
    p.ink(bezier((512, 300), (500, 220), (520, 170), (570, 110)), 240, width=30, alpha=0.9)
    return p.image()


def spoiled():
    p = Paper()
    body = tomato_body(512, 590)
    body[:, 1] = 940 - (940 - body[:, 1]) * 0.86          # slumped
    p.wash(body, (138, 134, 62), 301, strength=1.0, wobble=18, rim=1.5, bloom_strength=0.2)
    for i, (x, y, r, a) in enumerate(((260, 620, 80, .75), (750, 760, 100, .7), (730, 520, 55, .65),
                                       (330, 820, 58, .65))):
        p.wash(circle(x, y, r), (102, 72, 40), 310 + i, strength=a, wobble=24, rim=1.0, soft=5,
               bloom_strength=0)
    p.ink(body, 330, width=10)
    calyx(p, ((270, 450), (330, 260), (700, 280), (770, 470)), (128, 108, 56), 340)
    p.ink(bezier((512, 320), (500, 250), (560, 230), (630, 270)), 360, width=28, alpha=0.9)
    # a tired mouth so a young player reads it as "not this one"
    for i, x in enumerate((405, 610)):
        p.ink(circle(x, 620, 15, 40), 370 + i, width=17, alpha=0.95)
    p.ink(bezier((440, 730), (480, 690), (540, 690), (580, 730)), 380, width=15, alpha=0.95)
    return p.image()


if __name__ == "__main__":
    for name, make in (("garden_sunflower", sunflower), ("garden_tomato", tomato),
                       ("garden_spoiled", spoiled)):
        make().resize((320, 320)).save(OUT / f"{name}.webp", quality=90, method=6)
        print("wrote", name)
