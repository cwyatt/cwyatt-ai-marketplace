---
name: jam-track
description: Generate a backing track (drums, bass, strummed chords) for any chord progression and tempo, plus the chord tones to target over it. Use for improvisation, blues and soloing practice, playing over Colin's own song progression, or practicing time with a band feel.
---

# Jam track

Makes something to play over: a WAV with a one-bar count-in, drums, a bass line and strummed chords, plus a list of target notes per chord.

Script: `scripts/jam_track.py` (needs `pip install numpy soundfile`).
Save tracks to `notes/projects/guitar-lessons/tracks/` with a descriptive name (e.g. `blues-A-shuffle-80.wav`).

## Examples

- His song's progression: `--chords "A Bm C#m D E A" --bpm 90`
- 12-bar blues in A, shuffle: `--chords "A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7" --bpm 80 --feel shuffle --loops 3`
- Quick-change blues: start with `A7 D7 A7 A7 ...`
- Slow minor groove: `--chords "Am Am Dm Am" --bpm 70`
- He plays the chords himself (bass and drums only): add `--no-guitar`
- Options: `--beats` per bar, `--bars-per-chord`, `--loops`, `--feel straight|shuffle`, `--no-drums`

Chord types: major, m, 7, maj7, m7, dim, m7b5, sus2, sus4, 6, 9.

## How to use it in a lesson

1. Pick one target: "land on the 3rd of each chord", "only use A minor pentatonic, box 1", "call and response: two bars on, two bars off".
2. Give him the WAV and the one target. Nothing more.
3. Invite him to record himself over it and send the take to `analyze-take` if he wants feedback on timing.
4. Play-for-joy rounds have no target at all.

The sound is simple, more practice partner than polished band. Slower is better for learning a new target.
