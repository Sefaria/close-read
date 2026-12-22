# Research

Source-of-truth artifacts for Close Read sheets, especially Mode 4 (Nechama parsha).

## Layout

- `parshiyot/<parsha>.md` — Per-parsha research pack: full Nechama corpus inventory,
  proposed structure, and per-leaf source notes. The pack is the audit trail; every
  claim about Nechama in `data/<parsha>.json` should trace back here.
- `parshiyot/<parsha>-raw/` — Frozen snapshot of every gilayon for the parsha (the bottom
  of the paper trail), with `manifest.json` and `verification.json`.
- `parshiyot/<parsha>-survey.{json,md}` — Generated survey. Don't hand-edit; re-run the script.
- `parshiyot/<parsha>-harvest/` — Structured per-leaf data extracted from Sefaria sheets.
  One JSON file per chosen gilayon, with her section headers + chosen sources + her
  questions, ready to feed into the JSON builder.
- `scripts/` — Builder and harvester scripts:
  - `snapshot_parsha.py` — Stage 1a: freeze every gilayon for a parsha into
    `parshiyot/<parsha>-raw/` (one JSON per sheet + `manifest.json` with sha256s). Reads
    the local prod-restore Mongo (the API with `User-Agent: Sefaria/close-read` works too).
    Verify against live and record it in `<parsha>-raw/verification.json` (see
    `bereshit-raw/` for the method).
  - `survey_parsha.py` — Stage 1b: mechanical survey of the raw snapshot. Every header,
    ref, question and prose item is listed with its `sources[]` index, plus a summary
    table, verse coverage and a Hebrew/Gregorian year check →
    `parshiyot/<parsha>-survey.{json,md}`. Supersedes `pull_headers.py`, which kept its
    data in `/tmp` and lost the paper trail.
  - `fetch_verses.py` — Stage 3: cache a parsha's verses (MAM Hebrew with Masoretic breaks +
    Sefaria's default English, footnotes stripped, divine name normalized) →
    `parshiyot/<parsha>-verses.json`.
  - `harvest_bereshit.py` — Stage 3: per-leaf data from the raw snapshot + scan checks +
    `overrides.json` + `triage.json` (+ a verified transcription where the digitization lost her
    questions) → `parshiyot/bereshit-harvest/`, plus the generated `bereshit-scancheck/REVIEW.md`.
  - `bereshit_lib.py` — Stage 4 helpers: harvest access, verbatim `cut()`, card builders
    with `cite`/`en_basis`, verse panels by bare letters, Leningrad folio panels.
  - `bereshit_leaves/<theme>.py` — one `leaf_<year>()` per gilayon.
  - `check_leaves.py <parsha> <theme> [year]` — run the real data and provenance tests on one theme in
    memory.
  - `build_bereshit.py` — Stage 4: the sheet JSON. Her Hebrew is sliced from the harvest, never
    typed; every quoted card carries `cite`/`en_basis`, checked by `tests/test_provenance.py`.
  - `nechama_lib.py` — the shared Stage 4 library; `bereshit_lib.py` and `noach_lib.py` point it at
    their parsha.
  - `harvest_noach.py`, `noach_leaves/`, `build_noach.py` — the newest build, and the one to copy.
    `harvest_bereshit.py` has three known bugs (`parshiyot/noach.md` §8).

  **Historical, don't copy or expect to run:** `pull_headers.py`, `harvest.py`, `clean_verses.py`,
  `build_nasso.py` and `verses.json` made `data/nasso.json` before the scan-checked pipeline. They
  use absolute paths from the original author's machine and `/tmp/nechama` inputs that no longer
  exist. To change Nasso, edit `data/nasso.json` directly or rebuild it with the current pipeline.

## Adding a new parsha

Follow the [`nechama-parsha` skill](../.claude/skills/nechama-parsha/SKILL.md), with Noach as the
template: snapshot → survey → design (**stop for sign-off**) → scan check, triage and harvest →
draft leaves → `python3 -m pytest`.
