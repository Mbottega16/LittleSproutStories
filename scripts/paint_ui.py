"""Paint the watercolor pieces the games use: buttons, tiles, washes and the
action games' scenery, so nothing on screen is a flat computer shape.

Uses the brush from paint_logo.py.

Usage:  python scripts/paint_ui.py
Needs numpy and Pillow. The output is the same on every run (fixed seeds).
"""
import numpy as np
from PIL import Image

from paint_logo import INK, ROOT, SIZE, Paper, bezier, blur, circle, mask_of, noise, path

OUT = ROOT / "assets" / "ui"


def rgba(p):
    a = np.clip(p.a, 0, 1)
    rgb = np.where(a[..., None] > 1e-4, p.rgb / np.maximum(a, 1e-4)[..., None], 0)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).astype(np.uint8))


def save(name, p, size, box=None):
    img = rgba(p)
    if box:
        img = img.crop(box)
    img.resize(size, Image.LANCZOS).save(OUT / f"{name}.webp", quality=88, method=6)
    print("wrote", name)


def rounded(x0, y0, x1, y1, r, n=24):
    """Outline of a rounded rectangle, for washes."""
    pts = []
    for cx, cy, start in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                          (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        t = np.radians(np.linspace(start, start + 90, n))
        pts.extend(np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], axis=1))
    return np.array(pts, dtype=np.float32)


def swatch(name, colour, seed, size, strength=0.95, wobble=18, rim=1.2, inset=50, radius=300, coats=1):
    p = Paper()
    for coat in range(coats):
        p.wash(rounded(inset, inset, SIZE - inset, SIZE - inset, radius), colour, seed + coat * 3,
               strength=strength, wobble=wobble, rim=rim, soft=2.5, bloom_strength=0.25 if coats == 1 else 0.1)
    save(name, p, size)


def controls():
    swatch("button-sun", (248, 188, 48), 11, (480, 160), strength=1.0, inset=36, radius=250, coats=2)
    swatch("button-leaf", (48, 108, 70), 23, (480, 160), strength=1.0, inset=36, radius=250, coats=3)
    swatch("tile", (247, 200, 84), 37, (200, 200), strength=0.95, wobble=14, radius=240)
    swatch("choice", (228, 196, 130), 41, (320, 160), strength=0.42, radius=260)
    swatch("wash-yes", (112, 170, 92), 53, (320, 320), strength=0.55, wobble=34, radius=420)
    swatch("wash-no", (214, 110, 140), 67, (320, 320), strength=0.42, wobble=34, radius=420)
    swatch("curtain", (176, 72, 130), 71, (800, 300), strength=0.95, wobble=20, radius=200)


def backdrop(p, name):
    """Lay a painting on cream paper and save it 800x600."""
    base = Image.new("RGBA", (SIZE, SIZE), (251, 246, 236, 255))
    base.alpha_composite(rgba(p))
    base.convert("RGB").crop((0, 0, SIZE, 768)).resize((800, 600), Image.LANCZOS) \
        .save(OUT / f"{name}.webp", quality=86, method=6)
    print("wrote", name)


def river():
    p = Paper()
    full = lambda y0, y1: rounded(-80, y0, SIZE + 80, y1, 40)
    p.wash(full(-80, 300), (178, 214, 236), 101, strength=0.75, wobble=30, rim=0.2, soft=8)
    rng = np.random.default_rng(5)
    for i in range(22):                                    # far trees
        x, r = i * 52 + rng.integers(-20, 20), rng.integers(38, 82)
        colour = ((110, 156, 96), (138, 172, 90), (84, 136, 100))[i % 3]
        p.wash(circle(x, 262 - r * 0.45, r), colour, 110 + i, strength=0.8, wobble=20, rim=1.0, soft=3)
    p.wash(full(250, 340), (168, 184, 104), 140, strength=0.95, wobble=16, rim=1.0)
    p.wash(full(322, 1100), (94, 160, 196), 141, strength=0.92, wobble=14, rim=0.9)
    p.wash(full(520, 1100), (54, 116, 166), 142, strength=0.55, wobble=50, rim=0.2, soft=24)
    for i in range(26):                                    # light on the water
        x, y = rng.integers(0, SIZE), rng.integers(360, 750)
        w = rng.integers(40, 130)
        p.over((236, 248, 250), blur(mask_of(rounded(x, y, x + w, y + 9, 4)), 3) * 0.55)
    backdrop(p, "river-bg")


def lilypad():
    p = Paper()
    t = np.linspace(0.28, 2 * np.pi - 0.28, 160)
    pad = np.concatenate([[(512, 512)], np.stack([512 + 470 * np.cos(t), 512 + 470 * np.sin(t)], 1),
                          [(512, 512)]])
    p.wash(pad, (92, 158, 76), 151, strength=1.0, wobble=10, rim=1.4)
    for i, a in enumerate((0.9, 1.8, 2.8, 3.7, 4.6, 5.4)):
        end = (512 + 390 * np.cos(a), 512 + 390 * np.sin(a))
        p.ink(np.array([(512, 512), end], np.float32), 160 + i, width=14, alpha=0.4)
    p.ink(pad, 170, width=16, alpha=0.7)
    save("lilypad", p, (240, 240))


def log():
    p = Paper()
    body = rounded(30, 330, 994, 690, 170)
    p.wash(body, (150, 102, 66), 181, strength=1.0, wobble=10, rim=1.4)
    for i, y in enumerate((420, 505, 595)):
        p.ink(bezier((110, y), (380, y - 30), (640, y + 34), (860, y - 6)), 190 + i, width=13, alpha=0.45)
    end = np.stack([890 + 78 * np.cos(np.linspace(0, 6.3, 90)), 510 + 160 * np.sin(np.linspace(0, 6.3, 90))], 1)
    p.wash(end, (222, 184, 128), 195, strength=1.0, wobble=5)
    p.ink(end, 196, width=12)
    p.ink(body, 197, width=14)
    save("log", p, (240, 80), box=(0, 300, SIZE, 720))


def soil():
    p = Paper()
    p.wash(rounded(-80, -80, SIZE + 80, SIZE + 80, 40), (112, 76, 52), 201, strength=1.0,
           wobble=10, rim=0, soft=4)
    p.wash(rounded(-80, 380, SIZE + 80, SIZE + 80, 40), (78, 50, 34), 202, strength=0.6,
           wobble=50, rim=0.3, soft=30)
    p.wash(rounded(-80, -80, SIZE + 80, SIZE + 80, 40), (108, 74, 50), 204, strength=0.7,
           wobble=10, rim=0, soft=4, bloom_strength=0)
    rng = np.random.default_rng(12)
    for i, y in enumerate((120, 420, 660)):
        p.ink(bezier((-20, y), (260, y + 90), (560, y - 70), (1050, y + 60)), 210 + i, width=14, alpha=0.35)
    for i in range(34):                                    # pebbles
        x, y, r = rng.integers(0, SIZE), rng.integers(0, 768), rng.integers(8, 22)
        p.wash(circle(x, y, r, 40), (176, 148, 118), 220 + i, strength=0.75, wobble=5, rim=0.8, soft=1.2)
    backdrop(p, "soil-bg")


def dirt():
    for name, colour, seed, specks in (("dirt", (166, 118, 78), 261, True), ("hole", (64, 40, 28), 271, False)):
        p = Paper()
        shape = rounded(40, 40, 984, 984, 190)
        p.wash(shape, colour, seed, strength=1.0, wobble=26, rim=1.4)
        p.wash(shape, colour, seed + 50, strength=0.7, wobble=26, rim=0.3, bloom_strength=0)
        if specks:
            rng = np.random.default_rng(seed)
            for i in range(16):
                x, y, r = rng.integers(160, 860), rng.integers(160, 860), rng.integers(28, 76)
                p.wash(circle(x, y, r, 40), (132, 90, 58), seed + i + 1, strength=0.7, wobble=14,
                       rim=1.2, soft=2)
        p.ink(shape, seed + 40, width=16, alpha=0.5)
        save(name, p, (160, 160))


def ladybug():
    p = Paper()
    for i, (a, b) in enumerate((((250, 520), (110, 450)), ((250, 660), (100, 700)), ((310, 780), (210, 900)),
                                ((774, 520), (914, 450)), ((774, 660), (924, 700)), ((714, 780), (814, 900)))):
        p.ink(np.array([a, b], np.float32), 300 + i, width=36, alpha=0.95)
    for seed in (310, 312, 314):
        p.wash(circle(512, 300, 160), (58, 46, 44), seed, strength=1.0, bloom_strength=0)
    shell = circle(512, 600, 310)
    p.wash(shell, (214, 62, 48), 311, strength=1.0, rim=1.4, bloom_strength=0.15)
    for i, (x, y, r) in enumerate(((390, 500, 62), (650, 520, 58), (360, 700, 52), (640, 720, 66), (512, 830, 40))):
        p.wash(circle(x, y, r), (48, 36, 36), 320 + i, strength=0.95, wobble=8, bloom_strength=0)
    p.ink(np.array([(512, 292), (512, 906)], np.float32), 330, width=18, alpha=0.8)
    p.ink(shell, 331, width=18)
    for i, x in enumerate((446, 578)):
        p.over((255, 250, 236), blur(mask_of(circle(x, 250, 30, 30)), 1))
        p.over((40, 30, 30), blur(mask_of(circle(x, 254, 15, 30)), 1))
    save("ladybug", p, (200, 200))


def butterfly():
    p = Paper()
    for i, side in enumerate((-1, 1)):
        x = lambda v: 512 + side * v
        upper = path(((x(20), 500), (x(150), 150), (x(470), 130), (x(450), 360)),
                     ((x(450), 360), (x(440), 520), (x(220), 560), (x(20), 500)))
        lower = path(((x(20), 530), (x(230), 520), (x(400), 640), (x(330), 790)),
                     ((x(330), 790), (x(230), 900), (x(60), 740), (x(20), 530)))
        p.wash(upper, (104, 178, 222), 350 + i, strength=0.95, rim=1.5)
        p.wash(lower, (150, 140, 214), 360 + i, strength=0.95, rim=1.5)
        p.wash(circle(x(280), 330, 80), (252, 214, 96), 370 + i, strength=0.9, wobble=16)
        p.ink(upper, 380 + i, width=16)
        p.ink(lower, 390 + i, width=16)
        p.ink(bezier((x(14), 360), (x(40), 250), (x(90), 200), (x(150), 180)), 400 + i, width=16, alpha=0.9)
    body = rounded(474, 350, 550, 790, 38)
    p.wash(body, (84, 62, 54), 410, strength=1.0, wobble=4)
    p.ink(body, 411, width=12)
    save("butterfly", p, (200, 200))


def caterpillar():
    p = Paper()
    spots = ((190, 640), (330, 580), (470, 640), (610, 590))
    for i, (x, y) in enumerate(spots):
        p.wash(circle(x, y, 120), (150, 190, 72) if i % 2 else (122, 170, 70), 450 + i, strength=1.0)
        p.ink(circle(x, y, 120), 460 + i, width=14)
    p.wash(circle(780, 540, 160), (168, 202, 80), 470, strength=1.0)
    p.ink(circle(780, 540, 160), 471, width=16)
    for i, (a, b) in enumerate((((720, 400), (670, 270)), ((840, 400), (910, 280)))):
        p.ink(np.array([a, b], np.float32), 480 + i, width=20, alpha=0.9)
        p.wash(circle(b[0], b[1], 34), (220, 110, 80), 490 + i, strength=1.0, wobble=5)
    for i, x in enumerate((730, 838)):
        p.over((255, 250, 236), blur(mask_of(circle(x, 515, 38, 30)), 1))
        p.over((40, 30, 30), blur(mask_of(circle(x + 6, 520, 19, 30)), 1))
    p.ink(bezier((730, 605), (760, 645), (810, 645), (840, 605)), 495, width=16, alpha=0.9)
    save("caterpillar", p, (200, 200))


def grain():
    """Mottled pigment laid over the colored blocks."""
    p = Paper()
    p.over((110, 74, 46), np.clip((noise(501, 12) - 0.42) * 0.8, 0, 1) + (noise(502, 260) - 0.5) * 0.22)
    p.over((255, 250, 236), np.clip((noise(503, 9) - 0.55) * 1.3, 0, 1))
    save("block-grain", p, (256, 256))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for make in (controls, river, lilypad, log, soil, dirt, ladybug, butterfly, caterpillar, grain):
        make()
