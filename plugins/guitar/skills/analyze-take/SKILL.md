---
name: analyze-take
description: Listen to a guitar or bass recording (WAV) by analyzing it in code - level, tuning, key, chords, tempo, timing against a click, and scoring of single-note fretboard drills. Use when Colin sends or mentions a recording, a take, or a drill to check.
---

# Analyze a take

The teacher's ears. Runs `scripts/analyze_take.py` on a WAV and turns the numbers into teaching.

## Setup (once)

`pip install librosa soundfile numpy`

## Run it

- Song take: `python scripts/analyze_take.py take.wav`
- With a click: add `--bpm 108` for timing against the click (rushing or dragging, % within 30 ms)
- Fretboard drill: `python scripts/analyze_take.py drill.wav --expect C,E --bpm 50 --beats-per-note 2`
  Reports % right notes, % on the beat, wrong notes with times, which notes were late, skipped beats.
- `--json` for raw output.

## Recording guide (tell Colin when it matters)

- Reaper, Scarlett front input with INST on. Peaks around −12 to −6 dBFS.
- Click on for anything about timing. Record the click's bleed, or count in, if possible.
- Export WAV (any sample rate). 30–90 seconds is plenty.

## Turning results into teaching

1. Start with something true and good, with a number if possible.
2. Then **one** thing to work on, with a concrete exercise.
3. Present fuzzy items as questions, not verdicts.

## Known blind spots

- Chords come from 1-second windows. Inversions and drop-2 voicings can be misread (a D read as Am happened before). Ask before correcting him.
- Strum patterns, dynamics and feel are rough.
- In drill mode, the first note's timing and an occasional single flag can be artifacts. Look at the pattern across the take, not one note.
- If the level is very low, say so first; everything else gets less reliable.

After a drill check, log it with `fretboard-trainer`.
