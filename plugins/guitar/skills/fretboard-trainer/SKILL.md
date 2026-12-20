---
name: fretboard-trainer
description: Teach and track fretboard note knowledge without counting - daily drills, octave shapes, quizzes, and a mastery ladder per note. Use for fretboard drills, note-finding practice, "what's today's drill", or logging drill results.
---

# Fretboard trainer

Goal: Colin knows every note on the neck instantly, without counting. Method: one or two notes at a time, said aloud, against a click, with octave shapes connecting the positions. Progress is measured, not guessed.

Script: `scripts/fretboard.py`. Progress file: `notes/projects/guitar-lessons/fretboard.json` (pass it with `--progress`).

## Commands

- `where C`: every C on frets 0–15, plus the octave hops
- `map`: text map of all natural notes, frets 0–12
- `next --progress <file>`: today's drill (two focus notes plus review of mastered ones)
- `log C --bpm 50 --beats-per-note 2 --on-time 92 --correct 100 --progress <file>`: record a result
- `quiz 8`: random positions to name (keep the answers hidden until he replies)

## The ladder (per note)

Each rung needs two passing days (≥90% on the beat and ≥95% right notes):
1. 50 bpm, one note every 2 beats
2. 50 bpm, every beat
3. 60 bpm
4. 72 bpm
5. 80 bpm → mastered, then it shows up in review

Order of notes: C, E, G, A, D, F, B, then the sharps.

## Daily flow

1. Run `next` and give him the drill in a sentence or two.
2. He records about a minute with the click and sends it.
3. Score it with `analyze-take` in drill mode (`--expect` the focus notes, `--bpm`, `--beats-per-note`).
4. `log` the numbers. Celebrate a rung or a passing day with the actual numbers, and add real milestones to the evidence log in `student.md`.
5. If he didn't record, accept his own report and log it as self-reported in the journal, not in the progress file.

## Teaching notes

- Octave shapes: from the E or A string, 2 strings up and 2 frets up; from the D or G string, 2 strings up and 3 frets up.
- Landmarks help: the 5th fret equals the next string's open note (4th fret on the G string). The 7th fret is the open string's 5th.
- Falling off the beat means the note isn't automatic yet. Drop a rung for that note rather than pushing.
- Quizzes in chat are a fun change of pace, not a replacement for playing.
