#!/usr/bin/env python3
"""Generate a simple backing track (drums, bass, strummed chords) as a WAV,
and print the chord tones to target over each chord.

Usage:
  python jam_track.py --chords "A Bm C#m D E A" --bpm 90 --out jam.wav
  python jam_track.py --chords "A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7" --bpm 80 --feel shuffle --loops 3
Options: --beats 4 (per bar)  --bars-per-chord 1  --loops 4  --feel straight|shuffle
         --no-guitar (bass+drums only, so you play the chords)  --no-drums

Needs: pip install numpy soundfile
"""
import argparse, re
import numpy as np
import soundfile as sf

SR = 44100
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
FLATS = {'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#', 'Cb': 'B', 'Fb': 'E'}
QUALITIES = {
    '': [0, 4, 7], 'maj': [0, 4, 7], 'm': [0, 3, 7], 'min': [0, 3, 7],
    '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11], 'm7': [0, 3, 7, 10],
    'dim': [0, 3, 6], 'm7b5': [0, 3, 6, 10], 'sus2': [0, 2, 7], 'sus4': [0, 5, 7], '6': [0, 4, 7, 9],
    '9': [0, 4, 7, 10, 14],
}
DEGREE = {0: 'R', 2: '9', 3: 'b3', 4: '3', 5: '4', 6: 'b5', 7: '5', 9: '6', 10: 'b7', 11: '7', 14: '9'}


def parse(ch):
    m = re.match(r'^([A-G][#b]?)(.*)$', ch)
    if not m:
        raise SystemExit(f"Can't read chord '{ch}'")
    root, q = m.groups()
    root = FLATS.get(root, root)
    if q not in QUALITIES:
        raise SystemExit(f"Unknown chord quality '{q}' in '{ch}'. Known: {', '.join(k or 'major' for k in QUALITIES)}")
    return NAMES.index(root), QUALITIES[q]


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def pluck_fast(freq, dur):
    # vectorised Karplus-Strong approximation: decaying harmonics
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    for h in range(1, 9):
        sig += (0.7 ** (h - 1)) * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * (2.0 + 1.5 * h))
    return sig


def bass_note(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.01) * np.exp(-t * 2.5)
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * env


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare():
    t = np.arange(int(0.22 * SR)) / SR
    return (np.random.uniform(-1, 1, len(t)) * 0.6 + 0.4 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18)


def hat():
    t = np.arange(int(0.06 * SR)) / SR
    n = np.random.uniform(-1, 1, len(t))
    n = np.diff(np.concatenate([[0], n]))  # crude high-pass
    return n * np.exp(-t * 70)


def add(track, sig, at, gain):
    i = int(at * SR)
    j = min(len(track), i + len(sig))
    if i < len(track):
        track[i:j] += gain * sig[:j - i]


def voicing(root, iv):
    # guitar-ish voicing between E3 and E4
    notes = []
    base = 52 + ((root - 4) % 12)  # root at or above E3
    for x in iv:
        notes.append(base + x)
    return sorted(n if n < 72 else n - 12 for n in notes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chords', required=True)
    ap.add_argument('--bpm', type=float, default=90)
    ap.add_argument('--beats', type=int, default=4)
    ap.add_argument('--bars-per-chord', type=float, default=1)
    ap.add_argument('--loops', type=int, default=4)
    ap.add_argument('--feel', choices=['straight', 'shuffle'], default='straight')
    ap.add_argument('--no-guitar', action='store_true')
    ap.add_argument('--no-drums', action='store_true')
    ap.add_argument('--out', default='jam.wav')
    a = ap.parse_args()

    chords = a.chords.split()
    parsed = [parse(c) for c in chords]
    beat = 60.0 / a.bpm
    bar = beat * a.beats
    chord_len = bar * a.bars_per_chord
    count_in = bar
    total = count_in + chord_len * len(chords) * a.loops + 2.0
    drums = np.zeros(int(total * SR)); bass = np.zeros_like(drums); gtr = np.zeros_like(drums)
    off8 = (2 / 3) if a.feel == 'shuffle' else 0.5

    # count-in: hats on the beats
    for b in range(a.beats):
        add(drums, hat(), b * beat, 0.8)

    t0 = count_in
    for _ in range(a.loops):
        for (root, iv) in parsed:
            nbeats = int(round(chord_len / beat))
            broot = 40 + ((root - 4) % 12)  # bass root E2..D#3
            for b in range(nbeats):
                tb = t0 + b * beat
                pos = b % a.beats
                if not a.no_drums:
                    add(drums, hat(), tb, 0.35)
                    add(drums, hat(), tb + off8 * beat, 0.25)
                    if pos in (0, 2) or (a.beats == 3 and pos == 0):
                        add(drums, kick(), tb, 0.9)
                    if pos in (1, 3):
                        add(drums, snare(), tb, 0.5)
                # bass: root on 1, fifth on 3, approach on the last beat of the chord
                if pos == 0 or b == 0:
                    add(bass, bass_note(hz(broot), beat * 1.8), tb, 0.6)
                elif pos == 2:
                    add(bass, bass_note(hz(broot + 7), beat * 1.8), tb, 0.5)
            if not a.no_guitar:
                for b in range(nbeats):
                    tb = t0 + b * beat
                    for k, n in enumerate(voicing(root, iv)):
                        add(gtr, pluck_fast(hz(n), beat * 1.5), tb + 0.012 * k, 0.16 if b % 2 == 0 else 0.11)
                    if a.feel == 'straight':
                        for k, n in enumerate(reversed(voicing(root, iv))):
                            add(gtr, pluck_fast(hz(n), beat * 0.8), tb + off8 * beat + 0.01 * k, 0.07)
            t0 += chord_len

    mix = 0.9 * drums + 1.0 * bass + 1.0 * gtr
    mix /= (np.abs(mix).max() + 1e-9) / 0.8
    sf.write(a.out, np.stack([mix, mix], axis=1), SR)
    print(f"Wrote {a.out}: {len(chords)} chords x {a.loops} loops at {a.bpm} bpm "
          f"({a.feel}), one bar count-in, {total:.0f} s.")
    print("\nTarget notes (chord tones) for each chord:")
    for c, (root, iv) in zip(chords, parsed):
        tones = ", ".join(f"{NAMES[(root + x) % 12]}({DEGREE.get(x, x)})" for x in iv)
        print(f"  {c:6s} {tones}")


if __name__ == '__main__':
    main()
