#!/usr/bin/env python3
"""
Build the printable PDF of each storybook from its spec, so the PDFs never drift
from the books on screen. Letter pages: the whole picture on top, the read-aloud
story under it, then the child's line in large type.

Needs PyMuPDF and Pillow (not repo dependencies).

Usage (from repo root):  python scripts/build_pdfs.py              # every book
                         python scripts/build_pdfs.py Book1_...    # one book
"""
import io
import json
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H, M = 612, 792, 46
PAPER = (250 / 255, 246 / 255, 236 / 255)
CSS = """
body { font-family: sans-serif; color: #2b2b2b; }
.story { font-size: 14px; line-height: 1.45; }
.child { font-size: 22px; line-height: 1.4; font-weight: bold; color: #2f5d40; margin-top: 16px; }
.quiz { font-size: 14px; margin-top: 18px; line-height: 1.7; }
.kicker { font-size: 12px; color: #2f5d40; text-align: center; }
h1 { font-size: 27px; color: #2f5d40; text-align: center; margin: 8px 0; }
.sub { font-size: 14px; text-align: center; }
h2 { font-size: 20px; color: #2f5d40; margin: 0 0 4px 0; }
h3 { font-size: 14px; color: #2f5d40; margin: 14px 0 4px 0; }
.g { font-size: 12px; line-height: 1.45; margin: 0 0 7px 0; }
"""


def picture(name: str) -> bytes:
    buf = io.BytesIO()
    Image.open(ROOT / "assets" / name).convert("RGB").save(buf, "JPEG", quality=85)
    return buf.getvalue()


def new_page(doc, number: int):
    page = doc.new_page(width=W, height=H)
    page.draw_rect(page.rect, color=None, fill=PAPER)
    page.insert_text((W - M, H - 24), str(number), fontsize=9, color=(0.45, 0.45, 0.45))
    return page


def art(page, name: str, box: fitz.Rect):
    """Place the whole picture inside box, centred, never cropped."""
    data = picture(name)
    w, h = Image.open(io.BytesIO(data)).size
    k = min(box.width / w, box.height / h)
    x, y = box.x0 + (box.width - w * k) / 2, box.y0
    page.insert_image(fitz.Rect(x, y, x + w * k, y + h * k), stream=data)


def text(page, box: fitz.Rect, html: str):
    spare, _ = page.insert_htmlbox(box, html, css=CSS)
    if spare < 0:
        sys.exit(f"text does not fit on PDF page {page.number + 1}")


def build(spec: dict) -> Path:
    doc = fitz.open()
    pic = fitz.Rect(0, 0, W, 408)
    below = fitz.Rect(M, 432, W - M, H - 40)

    cover = new_page(doc, 1)
    art(cover, spec["cover"]["image"], pic)
    text(cover, below, f'<div class="kicker">Little Sprout Stories</div><h1>{spec["cover"]["h1_html"]}</h1>'
                       f'<div class="sub">{spec["cover"]["subtitle"]}</div>')

    for i, p in enumerate(spec["pages"], start=2):
        page = new_page(doc, i)
        art(page, p["image"], pic)
        html = f'<div class="story">{p["text_a"]}</div><div class="child">{p["text_b"]}</div>'
        q = p.get("quiz")
        if q:
            html += f'<div class="quiz"><b>{q["question"]}</b><br>' + "<br>".join(
                f"&#9675; {o}" for o in q["options"]) + "</div>"
        text(page, below, html)

    e = spec["end_screen"]
    end = new_page(doc, len(spec["pages"]) + 2)
    art(end, spec["pages"][-1]["image"], fitz.Rect(M, 36, W - M, 300))
    words = e.get("practice_words") or []
    html = (f'<h2>Great reading, {e["badge_label_html"]}!</h2><h3>For Grown-Ups</h3>'
            f'<p class="g"><b>Ask your child:</b> {e["ask"]}</p>'
            f'<p class="g"><b>Words to grow on:</b> {e["words_to_grow"]}</p>')
    if words:
        html += f'<p class="g"><b>Practice these words:</b> {", ".join(words)}</p>'
    html += (f'<p class="g"><b>The bigger picture:</b> {e["bigger_picture"]}</p>'
             f'<p class="g">Standards: {e["standards"]}</p>')
    text(end, fitz.Rect(M, 320, W - M, H - 40), html)

    out = ROOT / "books" / f'{spec["book_id"]}.pdf'
    doc.set_metadata({"title": spec["title"], "author": "Little Sprout Stories"})
    doc.subset_fonts()
    doc.save(out, garbage=3, deflate=True)
    return out


def main() -> int:
    wanted = sys.argv[1:]
    for spec_path in sorted((ROOT / "build_pipeline" / "specs").glob("*.json")):
        if wanted and spec_path.stem not in wanted:
            continue
        out = build(json.loads(spec_path.read_text(encoding="utf-8")))
        print(f"{out.name}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
