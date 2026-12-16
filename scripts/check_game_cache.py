"""
Offline check for the games: every picture or sound file a game can load must be
in the service worker's install-time cache (sw.js PRECACHE) and exist on disk.
Otherwise the game shows a broken picture when a child plays it with no connection.

What it reads in each games/*.html:
  - every literal '../assets/...' file path (sprite maps, backgrounds, game art);
  - '../assets/backgrounds/'+place+'.jpg' -> each place:"..." in the game;
  - spritePath(id, expr, pose) -> the game's CHARS x the (expression, pose) pairs it asks for
    (setBuddy calls), or CHARS x expressions x poses where the game lists them separately.
Any other path built at run time ('../assets/...'+x) fails the check, because it
can't be verified; teach this script the new pattern when that happens.

The games make their sound with Web Audio (no audio files). If a game ever loads
an .mp3/.wav/.ogg or an .svg, the literal-path rule above covers it.

Usage (from repo root):  python scripts/check_game_cache.py   (exit 1 on any gap)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SW = (ROOT / "sw.js").read_text(encoding="utf-8")
ASSET_EXT = r"(?:png|jpe?g|webp|gif|svg|mp3|wav|ogg|m4a)"


def js_list(name: str, src: str) -> list:
    m = re.search(r"const\s+" + name + r"\s*=\s*\[(.*?)\];", src, re.S)
    if not m:
        return []
    return re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))


def precache_set() -> set:
    urls = set()
    for name in ("SHELL", "GAME_PAGES", "GAME_BACKGROUNDS", "GAME_ART"):
        urls.update(js_list(name, SW))
    for place in js_list("HELPER_PLACES", SW):
        urls.add(f"./assets/backgrounds/{place}.jpg")
    happy, other = js_list("HAPPY_POSES", SW), js_list("OTHER_POSES", SW)
    for cid in js_list("SPRITE_CHARACTERS", SW):
        for mood in js_list("SPRITE_MOODS", SW):
            for pose in (happy if mood == "happy" else other):
                urls.add(f"./assets/sprites/{cid}_{mood}_{pose}.png")
    if not urls:
        sys.exit("Could not read the precache lists from sw.js.")
    return urls


def game_needs(html: str) -> tuple:
    """Returns (set of './assets/...' URLs the game can load, list of unverifiable patterns)."""
    needs = {"./" + m for m in re.findall(r"\.\./(assets/[^'\"\s)]+\." + ASSET_EXT + r")\b", html)}
    unknown = []
    for m in re.finditer(r"['\"]\.\./(assets/[^'\"]*)['\"]\s*\+\s*([A-Za-z_$][\w$]*)", html):
        prefix, var = m.group(1), m.group(2)
        if prefix == "assets/backgrounds/":
            places = re.findall(r"\bplace\s*:\s*['\"]([\w-]+)['\"]", html)
            if not places:
                unknown.append(m.group(0))
            needs.update(f"./assets/backgrounds/{p}.jpg" for p in places)
        elif prefix == "assets/sprites/" and "function spritePath" in html:
            ids = [c for c in re.findall(r"\[\s*['\"]([a-z]+)['\"]\s*,\s*['\"][A-Z]", html)]
            if "function setBuddy" in html:
                # Rhyme Time / Sentence Builder: the picture is spritePath(id, expr||'happy', pose), so the
                # real combinations are the (expression, pose) pairs the setBuddy(...) calls ask for.
                default = (re.findall(r"\bexpr\s*\|\|\s*['\"](\w+)['\"]", html) or [None])[0]
                sentence_poses = re.findall(r"\bp\s*:\s*['\"](\w+)['\"]", html) + \
                    re.findall(r"\bcurrentPose\s*=\s*['\"](\w+)['\"]", html)
                pairs = set()
                for call in re.finditer(r"(?<!function )setBuddy\(([^()]*)\)", html):
                    args = [a.strip() for a in call.group(1).split(",")]
                    lit = lambda a: (re.fullmatch(r"['\"](\w+)['\"]", a) or [None, None])[1]
                    expr = lit(args[2]) if len(args) > 2 else default
                    if lit(args[0]):
                        poses = [lit(args[0])]
                    elif args[0] == "currentPose" and sentence_poses:
                        poses = sentence_poses
                    else:
                        poses = []
                    if not (expr and poses):
                        unknown.append(call.group(0))
                    pairs.update((expr, pose) for pose in poses)
                if not (ids and pairs):
                    unknown.append(m.group(0))
                needs.update(f"./assets/sprites/{i}_{e}_{p}.png" for i in ids for e, p in pairs)
            else:
                exprs = js_list("EXPRESSIONS", html) or []
                exprs += re.findall(r"spritePath\([^,]+,\s*['\"](\w+)['\"]", html)
                poses = js_list("POSES", html) + re.findall(r"setBuddy\(\s*['\"](\w+)['\"]", html)
                if not (ids and exprs and poses):
                    unknown.append(m.group(0))
                needs.update(f"./assets/sprites/{i}_{e}_{p}.png" for i in ids for e in set(exprs) for p in set(poses))
        else:
            unknown.append(m.group(0))
    return needs, unknown


def main() -> int:
    cached = precache_set()
    problems = 0
    games = sorted((ROOT / "games").glob("*.html")) + sorted((ROOT / "games").glob("*.css"))
    total = 0
    for game in games:
        needs, unknown = game_needs(game.read_text(encoding="utf-8"))
        total += len(needs)
        if f"./games/{game.name}" not in cached:
            print(f"FAIL {game.name}: the game page itself is not in sw.js GAME_PAGES")
            problems += 1
        for u in sorted(needs):
            if not (ROOT / u[2:]).exists():
                print(f"FAIL {game.name}: {u} is not on disk")
                problems += 1
            elif u not in cached:
                print(f"FAIL {game.name}: {u} is not precached in sw.js")
                problems += 1
        for pat in unknown:
            print(f"FAIL {game.name}: can't verify run-time path {pat!r} (teach check_game_cache.py)")
            problems += 1
    if problems:
        print(f"\n{problems} problem(s). Add the files to sw.js (GAME_ART / HELPER_PLACES) and bump CACHE_VERSION.")
        return 1
    print(f"OK: all {len(games)} game files' {total} asset loads are precached and on disk.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
