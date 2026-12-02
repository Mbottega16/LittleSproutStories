"""Make one picture per game from the finished book art.

Each game gets its own scene where the friends are doing something that fits
the game, so no two game pictures repeat. Change SCENES to swap a picture,
then run:  python scripts/make_game_art.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "game-art"
SIZE = (600, 400)

# game id: (book art file, zoom, horizontal centre 0..1, vertical centre 0..1)
SCENES = {
    "sound_it_out": ("book3-page7", 1.18, 0.55, 0.56),     # reading a page together
    "whos_missing": ("book14-page8", 1.10, 0.50, 0.55),    # all four looking closely
    "pose_parade": ("book11-page1", 1.06, 0.52, 0.52),     # all four jumping
    "feelings_faces": ("book4-page1", 1.12, 0.50, 0.55),   # a worried face and a happy one
    "rhyme_time": ("book3-page5", 1.12, 0.45, 0.55),       # story time, laughing
    "sentence_builder": ("book9-page5", 1.12, 0.45, 0.55), # sorting letters into order
    "word_dash": ("book8-page1", 1.15, 0.42, 0.58),        # running through the gate
    "garden_harvest": ("book14-page5", 1.08, 0.50, 0.55),  # grabbing in the garden
    "helper_detective": ("book2-page4", 1.10, 0.48, 0.55), # a police officer and a map
    "block_balance": ("book15-page6", 1.22, 0.45, 0.62),   # building on the rug
    "bug_safari": ("book8-page9", 1.08, 0.50, 0.55),       # watching a bee
    "river_hop": ("book18-page4", 1.08, 0.50, 0.55),       # peering into the river
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for game, (name, zoom, cx, cy) in SCENES.items():
        img = Image.open(ROOT / "assets" / f"{name}.webp").convert("RGB")
        w, h = img.width / zoom, img.height / zoom
        left = min(max(cx * img.width - w / 2, 0), img.width - w)
        top = min(max(cy * img.height - h / 2, 0), img.height - h)
        tile = img.crop((round(left), round(top), round(left + w), round(top + h)))
        tile.resize(SIZE, Image.LANCZOS).save(OUT / f"{game}.webp", "WEBP", quality=82, method=6)
        print(f"{game:18s} <- {name}")


if __name__ == "__main__":
    main()
