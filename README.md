# Close Read

A scrollytelling reader for Torah study, in the style of the NYT's "Close Read". The verse stays pinned while commentary cards scroll past, lighting up the words they discuss. Static HTML/CSS/JS with no build step; each reading is one JSON file.

**Live site:** https://sefaria.github.io/close-read/

## Quick start

```bash
python3 -m http.server 8080      # then open http://localhost:8080
```

```bash
pip install -r requirements-dev.txt && python3 -m playwright install chromium
python3 -m pytest
```

Pushing to `main` deploys the site to GitHub Pages (`.github/workflows/pages.yml`). Tests run on every PR. There are no servers, secrets or environment variables.

## Where things are

| Looking for | Go to |
|---|---|
| Design decisions, conventions, test overview (people and coding agents) | [CLAUDE.md](CLAUDE.md) (`AGENTS.md` links to it) |
| How the engine works | [docs/architecture.md](docs/architecture.md) |
| The JSON format | [docs/data-format.md](docs/data-format.md) |
| Making a reading from a Sefaria sheet | [docs/conversion-guide.md](docs/conversion-guide.md), and the `close-read-sheet` skill in `.claude/skills/` |
| Building a Nechama Leibowitz parsha | the [`nechama-parsha` skill](.claude/skills/nechama-parsha/SKILL.md) and [research/README.md](research/README.md) |
| Evidence behind the Nechama readings | `research/parshiyot/<parsha>.md` |
| "The King and the Warrior" video | [video/learning-to-read-midrash-2](video/learning-to-read-midrash-2/README.md) |
| Per-module notes and gotchas (Sefaria staff) | the private Sefaria wiki, `wiki/areas/engineering/repos/close-read/` |

## Unfinished work

**Beha'alotcha** (5 themes, 13 leaves) is on the branch `feat/behaalotcha-parsha`, not on `main`. It was built in June 2026 with the older Nasso-style process, before quotes were checked against Nechama's original scans. Its research pack says "Shipped", but it was never merged. To land it:

1. Merge or rebase onto `main`.
2. Decide whether to rebuild it with the scan-checked pipeline (recommended; see the `nechama-parsha` skill). Its cards have no `cite`, so `test_provenance.py` can't check them.
3. Add `category` and `shows` to its `data/index.json` entry, then run `python3 scripts/build_previews.py --images behaalotcha`.
4. In its scripts, replace the absolute paths and `/tmp/nechama` inputs, and send `User-Agent: Sefaria/close-read` in `pull_beha.py`.
5. Run the full test suite, which it has never been through.

**Nasso** is live but also predates the scan-checked pipeline: some of its question cards are English paraphrases, not Nechama's words. It's the first candidate for a rebuild.

**Open editorial questions:** Bereshit ([pack §10](research/parshiyot/bereshit.md)), Noach ([pack §9](research/parshiyot/noach.md)), and two on highlighting, marked as strict expected failures in the tests: Nasso's theme intros highlight on their first step, and repeated English phrases in `minhag-overview` light up twice.
