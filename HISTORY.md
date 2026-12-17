# Little Sprout Stories — history

Every session's log, **newest first**. Read on demand, not at startup. The current
snapshot is the Session Handoff at the bottom of `CLAUDE.md`.

**Adding an entry:** at the end of a session, move the old handoff here as a new entry
at the top, then overwrite the handoff. One entry per session, 5–10 lines:

```
## YYYY-MM-DD — <what, in a few words>
*<machine: Mac | PC> · <agent: Claude | Antigravity> · commits `abc1234`*
- **Changed:** what is different now, for the user and in the code.
- **Why:** the ask or the problem, and any decision made (with its reason).
- **Verified:** what was run and what it said; what was NOT checked.
- **Left open:** anything unfinished or waiting on the owner.
```

This repo is public, so private planning notes stay in the owner's vault, not here.

---

## 2026-12-16 handoff (restyle session, moved from CLAUDE.md)

- **Last Worked On (2026-12-16, Mac; Claude):** removed the calming routines from stories and grown-ups pages; home page shows the two engines; watercolor restyle of the storybook reader and all 12 games; new Garden Harvest art; sprite cut-outs cleaned. `CACHE_VERSION` is `littlesprout-v57`.
- **Current State:** on `main` (live). Link, placeholder, cache, phonics and round-trip checks pass; headless smoke 30/30. Not checked: a real phone or tablet, Safari, sound.

## 2026-12-02 handoff (moved from CLAUDE.md on 2026-12-16)

- **Last Worked On (2026-12-02, PC; Claude, then Gemini/Antigravity, then Claude):** the owner's polish list. New watercolor logo; home page rebuilt (scene pictures, two engines, level shelves, badge medallions); other pages flattened; new in-game poses and motion; paper start screens for the four action games; one text line on book covers; resources page rebuilt with 8 new Maryland entries and the dead links fixed. `CACHE_VERSION` is `littlesprout-v49`.
- **Current State (2026-12-02):** on branch `polish/2026-12-anti-slop`, **not merged**, so the live site is unchanged. `pipeline_roundtrip.py` (now passes on Windows too), `link_check.py`, `placeholder_audit.py` pass. Headless: home page checks, all 12 games, all 18 books pass. Not checked: a real phone, Safari, and sound.
- **Next Up:**
  1. Owner review of the branch, then merge on the owner's word only.
  2. Owner decision: approve the flagged Stream B words in `10_Decodable_Word_List.md` or rewrite those lines (`python scripts/analyze_decodability.py`).
  3. `Little Sprout Stories Web.url` points to `littlesproutstories.com`, which did not load in a test; confirm whether that domain is real.
  4. Deploy `rewards-api/` and connect live Stripe keys only with explicit spend/publish sign-off.
  5. The `/sprout-access` checklist still looks for `.hotspot` and `.helper-slot`, which the current books no longer have.

## 2026-12-02 — polish pass: logo, home page, games, books, Maryland resources

*PC · Claude, then Gemini/Antigravity, then Claude · branch `polish/2026-12-anti-slop`*
- **Changed:** Painted logo on every page. Home page: pictures where the friends act inside each scene, two engines with two icons each, four reading-level shelves, two centred rows of badge medallions (the shelf now counts all 18 books, not 14). Twelve different game pictures; more poses, idle motion and a neutral reaction to a miss inside the games; paper start screens for the four action games. Book covers carry one text line instead of two pills. Resources page is a plain directory with 30 entries.
- **Why:** The owner said the site still looked AI-made (panels, pills, captions) and asked for a readable watercolor logo and more Maryland early childhood resources.
- **Verified:** book round trip, internal links, placeholder audit; headless checks of the home page, 12 games and 18 books. Anti-slop audit on `index.html` 45 → 86 (part of that gain comes from renamed classes, not visible change). NOT checked: a real phone, Safari, sound, the printable PDFs.
- **Left open:** owner review and merge. Removed Ready At Five (site gone), Maryland Learning Links (now forwards elsewhere) and the Children's Book Bank (now Portland, Oregon only).

---

## 2026-11-22 — build pipeline back in step; reading levels corrected; PR #10 features in

*Cloud · Claude · branch `claude/sync-render-py`*
- **Changed:** Merged PR #17. Found that the specs in `build_pipeline/specs/` were old (8 pages per book; the live books have 12 pages and different text). Rewrote `extract_spec.py` and `render.py` for the current template, moved the shared head and script into `build_pipeline/templates/`, and rebuilt all 18 specs from the live books. `build.py` output is byte-identical to `books/` again. Added `scripts/pipeline_roundtrip.py` and a CI step that fails if `books/` and the specs drift apart. Ported PR #10's three features (split read-aloud with a Hint button, "Practice these words", reading-level tag on the cover). Corrected 13 of 18 reading levels on `index.html` and `stats.html`.
- **Why:** The owner asked to finish everything. PR #17 had computed the level pills from the old specs, so most levels were wrong on the live site. Fixing the pipeline first made the real text available to the analyzer.
- **Verified:** Round trip is byte-identical for all 18 books; `build.py` run for real changed nothing before the features were added. Headless Chrome, all 18 books: the story button speaks only the story, the Hint button only the practice line, the cover tag and practice words match the specs, no page errors. Site smoke test: 0 bad pages, no broken covers after scrolling. `link_check.py`, `placeholder_audit.py`, `cache_bump_guard.py` pass. NOT checked: the printable PDFs (text did not change), a real phone or tablet, the live site after the merge.
- **Left open:** `analyze_decodability.py --check` fails on the published text (many words are not in the approved list). That is the owner's call: approve the words or rewrite the lines. Removed the "rope" approval from PR #17 (no book uses it).

## 2026-11-21 — finish open work: merge branches, Books 16–19 on the homepage, domain fix

*Cloud · Claude · branch `claude/finish-open-work`*
- **Changed:** Merged the open feature branches (visitor flow, shop coming-soon, games for older kids, character games). Took only the analyzer and `stats.html` from the phonics branch. Added Books 16–19 cards, an 18-book stats crosswalk, six games in the `sw.js` precache (`littlesprout-v43`), and `mbottega16.github.io` as the one site domain.
- **Why:** The owner asked to finish all unfinished work and fix stale docs. Books 16–19 are not in `ALL_BOOKS`, because the reward box promises "finish all 14 books".
- **Verified:** `link_check.py`, `placeholder_audit.py`, `cache_bump_guard.py` pass. NOT checked: the live site, and a browser run of the new cards.
- **Later the same day:** approved the Books 16–19 flagged words (analyzer + word list). Added reading-level pills to all 18 homepage cards. Smoke-tested every page headless. Found that `render.py` no longer reproduces the published books (a test rebuild changed all 18; reverted) — recorded as a warning in `CLAUDE.md`. `CACHE_VERSION` v44.
- **Left open:** bring `render.py` in line with the published books, then port the skipped PR #10 features (split read-aloud, practice words, cover badge); `rewards-api` deploy needs the owner's sign-off.

## 2026-10-29 — community center multi-variant background art import & cache bump

*PC · Antigravity*
- **Changed:** Imported `raw_art/LittleSprout_community-center_Backgrounds.zip` into `assets/backgrounds/` (`center_1.jpg` .. `center_5.jpg` and `center.jpg`). Updated `scripts/import_background_art.py` with specific zip/slug argument targeting and `--skip-existing` support. Bumped `sw.js` `CACHE_VERSION` from `littlesprout-v35` to `littlesprout-v36`. All 13 backdrop locations now have complete 5-variant coverage (78 total images).
- **Why:** The community center was the sole remaining location running on single-variant art.
- **Verified:** `python scripts/link_check.py` passed (712 local links verified, 0 broken). `python scripts/placeholder_audit.py` passed (0 placeholders). `cache_bump_guard.py` verified against `sw.js` v36 bump.
- **Left open:** Review and merge the open feature PRs (#9–#13).

## 2026-10-24 — docs restructured to the uniform standard

*Mac · Claude · docs only, no site change*
- **Changed:** `CLAUDE.md` now opens with the big picture and follows the standard seven sections, with the product's settled decisions moved in. `scripts/cache_bump_guard.py` now also skips `AGENTS.md`, `HISTORY.md` and `.claudeignore` — none are cached by the service worker, so a docs-only push no longer needs a `CACHE_VERSION` bump. The handoff now lists all five open PRs (#12 was missing). This file is new.
- **Why:** one structure across every repo — a short always-read file, and a log read only when needed.
- **Verified:** every line of the old `CLAUDE.md` checked against the new files; the guard's rule applied to this commit flags nothing (the script itself needs Python 3.10+, which this Mac lacks — its system Python is 3.9).
- **Left open:** none.

## 2026-10-17 — the state recorded in the old handoff

*From the old `CLAUDE.md`, word for word:*

- **Last Worked On:**
  - Merged PR #8 (`9e3a3c9`): community cork-board moderation + `admin.html` dashboard, SEO cards (`8ea8df1`), and Maryland resource card photos (`12ea472`).
  - Added Books 16–19 (classic fable adaptations: *Tortoise and the Hare*, *Lion and the Mouse*, *Boy Who Cried Wolf*, *Ant and the Grasshopper*) and staged community center background pack into `raw_art/`.
  - Prepared 4 open feature branches/PRs: PR #9 (`visitor-flow-and-nav`), PR #10 (`phonics-scope-and-sequence`), PR #11 (`games-for-older-kids`: Word Dash & Helper Detective), and PR #13 (`shop-coming-soon`).
- **Current State (2026-10-17):**
  - `main` is live with 18 books, 6 games, Maryland Family Resources Hub, and consolidated `rewards-api/`.
  - `rewards-api` is code-complete and tested; live Render + Stripe deployment waits on user go-ahead.
- **What Needs To Be Worked On Next:**
  1. Review and merge the 4 open feature PRs (#9, #10, #11, #13) in sequence, resolving shared `index.html` / `sw.js` `CACHE_VERSION` conflicts on each merge.
  2. Run `python scripts/import_background_art.py` on the community center background pack in `raw_art/` if new location scenes are scheduled.
  3. Deploy `rewards-api/` to Render + connect live Stripe keys only when the owner gives the explicit spend/publish sign-off.

## Before 2026-10-17

See `git log` and the merged pull requests. Earlier session notes are kept privately in the owner's vault.
