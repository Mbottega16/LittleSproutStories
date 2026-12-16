"""Paint the watercolor logo mark: a sprout growing from an open book.

Draws the shapes in code, then gives them watercolor behaviour (uneven
edges, pigment pooling at the rim, paper grain) and a thin brown ink line,
to match the painted icons and book art.

Usage:
    python scripts/paint_logo.py                  # writes assets/logo-sprout.webp
    python scripts/paint_logo.py --variants DIR   # writes all three designs to DIR
Needs numpy and Pillow. The output is the same on every run (fixed seeds).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
ROOT = Path(__file__).resolve().parent.parent
INK = (82, 58, 38)


def noise(seed, cells):
    """Smooth value noise in 0..1 on a SIZE x SIZE grid."""
    rng = np.random.default_rng(seed)
    small = (rng.random((cells, cells)) * 255).astype(np.uint8)
    big = Image.fromarray(small).resize((SIZE, SIZE), Image.BICUBIC)
    return np.asarray(big, dtype=np.float32) / 255.0


def bezier(p0, p1, p2, p3, n=90):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.array(p, dtype=np.float32) for p in (p0, p1, p2, p3))
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1
            + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)


def path(*segments):
    return np.concatenate([bezier(*s) for s in segments])


def mask_of(points):
    img = Image.new("L", (SIZE * 2, SIZE * 2), 0)
    ImageDraw.Draw(img).polygon([(float(x) * 2, float(y) * 2) for x, y in points], fill=255)
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    return np.asarray(img, dtype=np.float32) / 255.0


def warp(mask, seed, amount):
    dx = (noise(seed, 22) - 0.5) * amount * 2 + (noise(seed + 1, 90) - 0.5) * amount * 0.6
    dy = (noise(seed + 2, 22) - 0.5) * amount * 2 + (noise(seed + 3, 90) - 0.5) * amount * 0.6
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    xs = np.clip(xx + dx, 0, SIZE - 1).astype(np.int32)
    ys = np.clip(yy + dy, 0, SIZE - 1).astype(np.int32)
    return mask[ys, xs]


def blur(arr, radius):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


class Paper:
    def __init__(self):
        self.rgb = np.zeros((SIZE, SIZE, 3), dtype=np.float32)  # premultiplied
        self.a = np.zeros((SIZE, SIZE), dtype=np.float32)

    def over(self, color, alpha):
        alpha = np.clip(alpha, 0, 1)
        col = np.broadcast_to(np.array(color, dtype=np.float32) / 255.0 if np.ndim(color) == 1
                              else color / 255.0, self.rgb.shape)
        self.rgb = col * alpha[..., None] + self.rgb * (1 - alpha[..., None])
        self.a = alpha + self.a * (1 - alpha)

    def wash(self, points, color, seed, strength=0.9, wobble=7.0, rim=1.1, soft=1.6,
             bloom_strength=0.62):
        m = blur(warp(mask_of(points), seed, wobble), soft)
        pool = np.clip(m - blur(m, 16), 0, 1) * rim          # pigment gathers at the rim
        body = m * (0.8 + 0.8 * (noise(seed + 7, 8) - 0.5))  # uneven wash
        grain = 0.9 + 0.2 * noise(seed + 9, 300)
        self.over(color, (body * strength + pool) * grain)
        deep = np.array(color, dtype=np.float32) * 0.72
        self.over(deep, pool * 0.55 * grain)
        # a lighter bloom, like water dropped into a drying wash
        bloom = blur(np.clip((noise(seed + 11, 7) - 0.62) * 4, 0, 1), 12) * m
        light = np.array(color, dtype=np.float32) * 0.35 + 255 * 0.65
        self.over(light, bloom * bloom_strength)

    def ink(self, points, seed, width=9.0, alpha=0.7):
        rng = np.random.default_rng(seed)
        img = Image.new("L", (SIZE * 2, SIZE * 2), 0)
        d = ImageDraw.Draw(img)
        pts = np.asarray(points, dtype=np.float32)
        dense = []
        for a, b in zip(pts[:-1], pts[1:]):
            steps = max(2, int(np.hypot(*(b - a)) / 2))
            dense.extend(a + (b - a) * t for t in np.linspace(0, 1, steps, endpoint=False))
        phase = rng.random() * 6.28
        for i, (x, y) in enumerate(dense):
            w = width * (0.78 + 0.3 * np.sin(i / 37.0 + phase) + 0.08 * rng.random())
            taper = min(1.0, 0.45 + i / 30.0, 0.45 + (len(dense) - i) / 30.0)
            r = w * taper
            d.ellipse([x * 2 - r, y * 2 - r, x * 2 + r, y * 2 + r], fill=255)
        m = np.asarray(img.resize((SIZE, SIZE), Image.LANCZOS), dtype=np.float32) / 255.0
        self.over(INK, m * alpha * (0.85 + 0.3 * noise(seed + 5, 160)))

    def image(self):
        a = np.clip(self.a, 0, 1)
        rgb = np.where(a[..., None] > 1e-4, self.rgb / np.maximum(a, 1e-4)[..., None], 0)
        out = np.dstack([np.clip(rgb, 0, 1), a])
        img = Image.fromarray((out * 255).astype(np.uint8))
        box = img.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
        img = img.crop((max(box[0] - 8, 0), max(box[1] - 8, 0),
                        min(box[2] + 8, SIZE), min(box[3] + 8, SIZE)))
        side = max(img.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
        return square


def circle(cx, cy, r, n=160):
    t = np.linspace(0, 2 * np.pi, n)
    return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], axis=1)


def sprout(p, base_y):
    """Stem and two leaves; base_y is where the stem leaves the book or soil."""
    stem = bezier((512, base_y), (500, base_y - 120), (530, 470), (508, 400))
    left_top = bezier((512, 478), (430, 330), (270, 290), (170, 330))
    left_low = bezier((170, 330), (220, 470), (390, 545), (512, 478))
    right_top = bezier((510, 412), (530, 230), (690, 140), (870, 170))
    right_low = bezier((870, 170), (840, 340), (690, 455), (510, 412))
    left = np.concatenate([left_top, left_low])
    right = np.concatenate([right_top, right_low])
    p.wash(left, (96, 158, 78), 31, strength=0.93)
    p.wash(right, (128, 180, 70), 47, strength=0.93)
    # a second glaze on the lower half of each leaf gives it a fold
    p.wash(np.concatenate([left_low, bezier((512, 478), (420, 440), (300, 380), (170, 330))]),
           (52, 118, 74), 53, strength=0.5, rim=0.4)
    p.wash(np.concatenate([right_low, bezier((510, 412), (600, 330), (720, 240), (870, 170))]),
           (66, 134, 66), 59, strength=0.5, rim=0.4)
    p.ink(left_top, 61)
    p.ink(left_low, 62)
    p.ink(right_top, 63)
    p.ink(right_low, 64)
    p.ink(bezier((490, 462), (420, 430), (330, 385), (240, 352)), 65, width=7, alpha=0.6)
    p.ink(bezier((528, 392), (590, 320), (690, 250), (790, 210)), 66, width=7, alpha=0.6)
    p.ink(stem, 67, width=25, alpha=0.85)
    stem_fill = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(stem_fill).line([(float(x), float(y)) for x, y in stem], fill=255, width=17)
    p.over((86, 140, 70), np.asarray(stem_fill, dtype=np.float32) / 255.0)


def book_design():
    p = Paper()
    p.wash(circle(512, 400, 292), (250, 190, 62), 3, strength=0.55, wobble=26, rim=0.5, soft=7)
    left_top = bezier((512, 710), (390, 620), (230, 610), (86, 668))
    right_top = bezier((512, 710), (634, 620), (794, 610), (938, 668))
    left_bot = bezier((118, 838), (250, 786), (400, 796), (512, 872))
    right_bot = bezier((512, 872), (624, 796), (774, 786), (906, 838))
    cover = path(((60, 690), (62, 750), (80, 830), (92, 878)),
                 ((92, 878), (250, 830), (400, 840), (512, 930)),
                 ((512, 930), (624, 840), (774, 830), (932, 878)),
                 ((932, 878), (944, 830), (962, 750), (964, 690)),
                 ((964, 690), (820, 640), (640, 660), (512, 760)),
                 ((512, 760), (384, 660), (204, 640), (60, 690)))
    p.wash(cover, (205, 108, 62), 11, strength=0.95)
    p.ink(cover, 12, width=8.5)
    left = np.concatenate([left_top, bezier((86, 668), (96, 730), (110, 790), (118, 838)),
                           left_bot, bezier((512, 872), (512, 820), (512, 760), (512, 710))])
    right = np.concatenate([right_top, bezier((938, 668), (928, 730), (914, 790), (906, 838)),
                            right_bot[::-1], bezier((512, 872), (512, 820), (512, 760), (512, 710))])
    p.over((255, 250, 236), blur(mask_of(left), 1.5))
    p.over((255, 250, 236), blur(mask_of(right), 1.5))
    p.wash(left, (232, 204, 150), 19, strength=0.34, rim=0.8)
    p.wash(right, (232, 204, 150), 23, strength=0.26, rim=0.8)
    for i, seg in enumerate((left_top, left_bot, right_top, right_bot)):
        p.ink(seg, 70 + i, width=8.5)
    p.ink(bezier((86, 668), (96, 730), (110, 790), (118, 838)), 80)
    p.ink(bezier((938, 668), (928, 730), (914, 790), (906, 838)), 81)
    p.ink(bezier((512, 712), (512, 760), (512, 820), (512, 870)), 82, width=9)
    for i, dy in enumerate((44, 92)):
        p.ink(bezier((176, 668 + dy), (270, 640 + dy), (380, 652 + dy), (452, 690 + dy)), 90 + i, width=6, alpha=0.42)
        p.ink(bezier((572, 690 + dy), (644, 652 + dy), (754, 640 + dy), (848, 668 + dy)), 94 + i, width=6, alpha=0.42)
    sprout(p, 722)
    return p.image()


def wash_design():
    p = Paper()
    p.wash(circle(515, 470, 455), (250, 208, 100), 5, strength=0.5, wobble=30, rim=0.9, soft=5)
    p.wash(circle(470, 540, 330), (160, 200, 120), 9, strength=0.28, wobble=40, rim=0.3, soft=14)
    mound = path(((220, 800), (320, 690), (420, 720), (512, 712)),
                 ((512, 712), (640, 700), (720, 700), (810, 800)),
                 ((810, 800), (660, 850), (370, 850), (220, 800)))
    p.wash(mound, (150, 100, 62), 15, strength=0.92)
    p.ink(mound, 16)
    sprout(p, 740)
    return p.image()


def soil_design():
    p = Paper()
    mound = path(((150, 840), (290, 690), (420, 715), (512, 708)),
                 ((512, 708), (640, 695), (750, 695), (880, 840)),
                 ((880, 840), (700, 900), (340, 900), (150, 840)))
    p.wash(mound, (166, 108, 66), 25, strength=0.94)
    p.ink(mound, 26, width=10)
    sprout(p, 738)
    return p.image()


DESIGNS = {"book": book_design, "wash": wash_design, "soil": soil_design}


def main():
    if "--variants" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--variants") + 1])
        out.mkdir(parents=True, exist_ok=True)
        for name, make in DESIGNS.items():
            make().save(out / f"logo-{name}.png")
            print("wrote", out / f"logo-{name}.png")
        return
    target = ROOT / "assets" / "logo-sprout.webp"
    book_design().resize((256, 256), Image.LANCZOS).save(target, "WEBP", quality=94, method=6)
    print("wrote", target.relative_to(ROOT))


if __name__ == "__main__":
    main()
