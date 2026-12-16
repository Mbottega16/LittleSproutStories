# Little Sprout Stories — rules & map (read this first)

Interactive phonics storybooks (ages 4–7) and educational mini-games (ages 3–12) for early readers, plus a Maryland family resources hub and COPPA-compliant physical rewards/merch backend.

**History:** [`HISTORY.md`](HISTORY.md), newest first — read it when a task touches past work.
**Business side:** the owner's my-brain vault, `projects/little-sprout-stories/context.md`.
- **Repo:** PC `~/OneDrive/Desktop/AI Projects/LittleSprouts`, Mac `projects/little-sprout-stories/app` in the vault (`Mbottega16/LittleSproutStories`, **public**)
- **Live Site:** https://mbottega16.github.io/LittleSproutStories/ (GitHub Pages deploys straight from `main`)

## What this is
- **What:** eighteen phonics storybooks (Books 1–12 and 14–19) starring four recurring kids
  (Maya, Marcus, Sophie, James) and twelve games, built on a **"Double Engine"** model: every page pairs
  a decodable line the child reads with vocabulary-rich text a parent reads aloud. Read-aloud with word
  highlighting, badges and progress, offline support, installable as a PWA.
- **For:** early readers ages 4–7 (games up to 12), handed a home or classroom tablet by a
  parent or teacher — which is why progress stays on the device and nothing is transmitted.
- **Platform:** a static site — plain HTML/CSS/JS, no build step for the site, no server, no
  dependencies. The separate `rewards-api/` backend (reward box, shop, cork board) is
  code-complete but not deployed.
- **What "done" looks like:** books and games a young child can use alone, safely, with the
  family pages around them; the rewards backend live only after the owner signs off.

## Settled decisions (don't re-argue)

1. **"If it's on `main`, it's live."** GitHub Pages deploys directly from `main`. Non-trivial feature work goes on a feature branch + PR unless the user asks to land on `main`.
2. **Never hand-edit `books/*.html`** — edit the JSON spec in `build_pipeline/specs/` (or the shared templates in `build_pipeline/templates/`, or `build_pipeline/render.py`), then run `python build_pipeline/build.py`. This works again since 2026-11-22: the specs were rebuilt from the live books and the output is byte-identical to `books/`. `scripts/pipeline_roundtrip.py` checks it and CI runs it, so a hand edit to a book makes CI fail. If you must hand-edit a book, run `python build_pipeline/extract_spec.py --all` right after, to copy the edit back into the spec.
3. **COPPA & Zero Passive Tracking.** All child reading progress, stars, and badges stay strictly in browser `localStorage`. No third-party analytics or tracking pixels on kid-facing pages. Physical mailing addresses in `rewards-api` are collected only via Stripe Checkout (payment-as-parental-consent) and auto-purged after 90 days.
4. **Double Engine Pedagogy (owner, restated 2026-12-16).** The two engines are the decodable text the child reads (`text_b`) beside the vocabulary-rich text a parent reads aloud (`text_a`). Social-emotional learning is not an engine, and emotional-regulation techniques are no longer part of the stories (too much). The "For Grown-Ups" panels no longer have `feeling` or `try_this`; keep `ask` out of factual comprehension games.
5. **No failure states for kids:** games use non-punitive streaks, not timers or losses.
6. **Plain HTML/CSS/JS only** — any new feature (flashcards, an OER library) follows the
   site's no-build-step, no-dependency convention, not React.
7. **Book 13 was scrapped intentionally — never renumber the books.**
8. **The rewards backend lives here** (`rewards-api/`, consolidated 2026-09-03); the old
   `LittleSprout-Rewards` repo is archived. No secrets were ever committed.

## How it's built

The frontend is **zero-dependency vanilla HTML5/CSS3/ES6 JS** (no bundler, no `package.json`, no npm runtime) with a PWA service worker (`sw.js` + `manifest.json`).

| Path | Role |
|---|---|
| `build_pipeline/` | **Authoritative book generator.** `specs/<Book>.json` hold each book's content (cover, 12 pages, quizzes, For Grown-Ups panel). `templates/book_head.html` and `book_tail.html` hold the shared CSS and JS. `render.py` builds a book; `python build_pipeline/build.py` rebuilds `books/*.html`. `extract_spec.py` copies a published book back into its spec. `generate_story.py` drafts stories in the OLD sprite-scene format (it no longer renders as is) and Piper TTS audio. See `build_pipeline/README.md`. |
| `books/` | 18 generated storybooks (`Book1`–`Book12`, `Book14`–`Book19`; Book 13 was scrapped intentionally — never renumber). |
| `games/` | 12 standalone HTML5/JS mini-games (`feelings_faces`, `pose_parade`, `rhyme_time`, `sentence_builder`, `sound_it_out`, `whos_missing`, `word_dash`, `helper_detective`, `garden_harvest`, `block_balance`, `bug_safari`, `river_hop`) sharing sprites and `localStorage` star progress. |
| `rewards-api/` | Standalone FastAPI + SQLAlchemy + Stripe + Printify backend for the $10 physical reward box, merch shop, and community cork-board moderation. Deployed separately on Render (`render.yaml`, `rootDir: rewards-api`). |
| `scripts/` | Verification, art import, and build guards (`link_check.py`, `cache_bump_guard.py`, `placeholder_audit.py`, `pipeline_roundtrip.py`, `analyze_decodability.py`, `build_phonics_scope.py`, `check_game_cache.py`, `generate_sitemap.py`, `import_character_art.py`, `import_background_art.py`). |

**Root HTML pages (13 active entry points — not loose scratch files)**
- **Reader & Family Pages:** `index.html` (main catalog, badge shelf, 5-stage reading plan), `characters.html` ("Meet the Friends": Maya, Marcus, Sophie, James), `reading-passport.html` (printable 14-location passport), `book-nook.html` & `book-nook-bookplate.html` (book donation hub & printable bookplates).
- **Maryland & Educator Pages:** `resources.html` (Maryland Family Resources Hub — 30 programs and organizations under 7 topics), `grants.html` (Maryland ECE grants & scholarships), `stats.html` (Common Core RL/SL crosswalk, 4-tier phonics levels), `board.html` (moderated community cork board).
- **Commerce, Legal & Admin:** `rewards.html` ($10 Stripe Checkout reward box), `shop.html` (Printify merch shop), `privacy.html` (COPPA-compliant policy: client-side `localStorage` only, 90-day address auto-purge), `admin.html` (cookie-gated moderation & order fulfillment dashboard).

## Commands & Verification

```powershell
# Local static preview
python -m http.server 8000

# Rebuild all books (or pass a single spec name)
python build_pipeline/build.py

# Pre-push verification checks (run before committing/pushing)
python scripts/link_check.py
python scripts/cache_bump_guard.py
python scripts/placeholder_audit.py
python scripts/pipeline_roundtrip.py   # books/ must equal what the specs render (CI runs this)
python scripts/check_game_cache.py     # every picture a game can load is in sw.js's offline cache

# Headless browser smoke test: all books + games load with 0 console errors (needs Playwright
# available to node; it is not a repo dependency). Serves this folder itself on a free port.
node scripts/smoke_playwright.mjs

# Phonics skill filter on the home page: regenerate its data after a book's text changes
python scripts/build_phonics_scope.py           # rewrite the data block in index.html
python scripts/build_phonics_scope.py --check   # exit 1 if index.html is out of date

# Reading levels and the approved-word check for every book's practice line
python scripts/analyze_decodability.py          # report
python scripts/analyze_decodability.py --write  # refresh reading_level + practice_words in the specs, then rebuild

# Backend (rewards-api) test suite
rewards-api\.venv\Scripts\pytest rewards-api/tests -q
```

On the Mac use `python3`, and `rewards-api/.venv/bin/pytest` if that venv exists.

## Never Read / Noise Zones (Do Not Scan)

To keep context clean and avoid scanning thousands of vendor/binary files, **never read or grep inside**:
- `rewards-api/.venv/` — 7,580+ Python virtual environment files.
- `raw_art/` — 389 MB of unprocessed character/background source zips and PSD/PNG sheets.
- `assets/audio/`, `assets/sprites/`, `assets/backgrounds/`, `assets/resource-photos/` — binary media assets (use `scripts/` to inspect or import art).
- `books/*.html` — **generated output** from `build_pipeline/specs/*.json`. Do not hand-edit or read all 18 generated HTML books to understand the structure; read `build_pipeline/README.md`, `build_pipeline/render.py` and one spec instead. (The shared CSS and JS are in `build_pipeline/templates/`.)
- `data/*.db` — local SQLite working database.

## Rules & Gotchas

- **Look (owner, 2026-12-02):** no boxed panels, label pills, eyebrow labels, emoji decoration or captions under every picture. Content sits on the paper. Keep the soft watercolor finish. Games share `games/games.css`; painted pieces come from `scripts/paint_ui.py` and `scripts/paint_garden_items.py` (re-run them rather than drawing flat shapes in CSS or canvas). After importing character art run `scripts/clean_sprite_cutouts.py`. For the two engines, see settled decision 4; "Social-emotional learning" is no longer one of their names.
- **Home page items use `.item` and `.item-launch`.** `renderProgress()` marks finished books and played games through those classes.
- **Reward box counts the 14 community-helper books only** (`HELPER_BOOKS` in `index.html`). The badge shelf counts all 18.

- **Bump `CACHE_VERSION` in `sw.js` when changing site assets.** `.git/hooks/pre-push` (on the PC) runs `scripts/cache_bump_guard.py` and `scripts/link_check.py` and will block pushes if cached files changed without bumping `CACHE_VERSION`. The agent docs (`CLAUDE.md`, `AGENTS.md`, `HISTORY.md`, `.claudeignore`) are not cached and don't need a bump.
- **PR #10's three features are in (2026-11-22):** the split read-aloud ("Read the story to me" reads only the story; the small "Hint" button reads only the child's practice line), the "Practice these words" line in the For Grown-Ups panel, and the reading-level tag on each cover. They live in the templates and `render.py`.
- **`analyze_decodability.py --check` fails on the published text, on purpose.** The 12-page books use many words that are not in the approved list (for example fire, hose, safe, care, keep, time, right, soil, learn). Whether to approve them (Tier 3 words with picture support) or rewrite the lines is the owner's call. Do not approve words just to make the check pass, and keep `--check` out of the pre-push hook until that is decided.
- **Several open PRs branch independently off `main`** and overlap in `index.html` and
  `sw.js` `CACHE_VERSION` — expect to resolve those on each merge.
- **Games for older kids use only the factual helper layer** from the specs.
- **Nothing that costs money or goes live** (Render deploy, live Stripe keys) without the
  owner's explicit sign-off.
- **This repo is public:** keep private business notes in the owner's vault, not here.

## Session Handoff (Last Worked On · Current State · Next Up)

*Overwrite this at the end of every session; move the previous handoff into `HISTORY.md` first.*

- **Last Worked On (2026-12-16, Mac; Claude):** removed the calming routines from stories and grown-ups pages; home page shows the two engines; watercolor restyle of the storybook reader and all 12 games; new Garden Harvest art; sprite cut-outs cleaned. `CACHE_VERSION` is `littlesprout-v57`.
- **Current State:** on `main` (live). Link, placeholder, cache, phonics and round-trip checks pass; headless smoke 30/30. Not checked: a real phone or tablet, Safari, sound.
- **Next Up:**
  1. Art that needs regenerating: supporting adults who change look between pages, Sophie's outfit in Book 6, James and Sophie sprite clothes not matching the books, `marcus_happy_sitting` and `maya_neutral_sitting` cropped, emoji picture clues in Rhyme Time / Sound It Out / Word Dash (list in the owner's vault, `projects/little-sprout-stories/plans/`).
  2. Owner decision: approve the flagged Stream B words in `10_Decodable_Word_List.md` or rewrite those lines.
  3. `Little Sprout Stories Web.url` points to `littlesproutstories.com`, which did not load in a test; confirm whether that domain is real.
  4. Deploy `rewards-api/` and connect live Stripe keys only with explicit spend/publish sign-off.
  5. The `/sprout-access` checklist still looks for `.hotspot` and `.helper-slot`, which the current books no longer have.
