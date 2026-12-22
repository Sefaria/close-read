# The King and the Warrior (video)

A ~9-minute narrated video of the Close Read sheet `learning-to-read-midrash-2`
(Simi Peters, *Learning to Read Midrash*, ch. 2). The sources, as the Close Read
page renders them, are the picture; the cards became the narration.

- [`the-king-and-the-warrior.mp4`](https://github.com/Sefaria/close-read/releases/tag/video-king-and-the-warrior-v1)
  — 1080p30, H.264/AAC, −16 LUFS, English subtitle track. 283 MB, so it's a release asset, not in git
- `the-king-and-the-warrior.srt` — the same captions as a sidecar
- `script.md` — readable script (generated from `cues.json`)
- `cues.json` — the source of truth: each cue's spoken text, caption, voice and shot

## Pipeline

The individual voice clips and stills were not kept. A re-render generates new voice takes, so it
won't be identical to the released video; to make small edits, start from the released file.

Needs `OR_KEY` (OpenRouter), ffmpeg, Playwright/Chromium, Pillow, numpy.

1. `python3 audio.py cues.json AUDIO_DIR` — each cue via `openai/gpt-audio`
   (narrator `marin`, sources `ash`). Hebrew is written in Hebrew letters in `say`
   so it is spoken in Israeli Hebrew; `cap` holds the transliterated caption.
   Every clip is checked by `google/gemini-3.1-pro-preview` listening as a strict
   Hebrew-speaking dialogue coach (`listen.py`); fails retry up to 3× with a
   stress-marked pronunciation guide. Clips are edge-trimmed and normalized to −18 LUFS.
2. `python3 run_take.py cues.json AUDIO_DIR d-1 d-9` — the matching run is recorded
   as one continuous take and cut at the narrator's pauses (each piece re-checked),
   so the list flows while highlights still change on each pair.
3. `python3 capture.py cues.json SHOTS_DIR` — serves the repo, opens the sheet at
   1920×1080 @2x, scrolls each verse's step into place, sets the cue's exact
   highlight with `TextEffects.highlight()`, and saves a 4K still per shot.
4. `python3 render.py cues.json AUDIO_DIR SHOTS_DIR out.mp4 --music music.json` —
   timeline from clip lengths, eased camera with crossfades over the stills,
   mixed audio (music: one Lyria 3 clip, `music-lyria.mp3`, under the title and
   over the credits), SRT. `--range FIRST:LAST` renders a slice.
5. `python3 mixqa.py out.mp4 START END` — Gemini review of a stretch of the mix.

`music.json` places the clip relative to cues: under the title (from 1.2 s before it,
15.5 s at gain 0.12) and over the credits (its resolving last 12 s at gain 0.35).
