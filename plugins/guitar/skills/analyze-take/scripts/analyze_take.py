#!/usr/bin/env python3
"""Analyze a guitar recording: level, tuning, key, chords, tempo/timing, and
(optionally) check a single-note fretboard drill against a click.

Usage:
  python analyze_take.py take.wav                      # song take summary
  python analyze_take.py take.wav --bpm 108            # + timing vs a click at 108
  python analyze_take.py drill.wav --expect C,E --bpm 50 [--beats-per-note 1]
  add --json for machine-readable output

Needs: pip install librosa soundfile numpy
"""
import argparse, json, sys
import numpy as np
import librosa

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
FLATS = {'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'}
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def db(x):
    return float(20 * np.log10(max(float(x), 1e-12)))


def level_report(y):
    peak = db(np.abs(y).max())
    rms = db(np.sqrt(np.mean(y ** 2)))
    if peak > -1:
        advice = "Too hot: peaks near 0 dBFS risk clipping. Lower the input gain a little."
    elif peak < -20:
        advice = f"Quiet: raise the input gain about {int(-12 - peak)} dB so peaks land around -12 to -6 dBFS."
    else:
        advice = "Good recording level."
    return {"peak_dbfs": round(peak, 1), "rms_dbfs": round(rms, 1), "advice": advice}


def key_estimate(chroma_mean):
    best = None
    for i in range(12):
        for name, prof in (("major", MAJ), ("minor", MIN)):
            r = np.corrcoef(np.roll(prof, i), chroma_mean)[0, 1]
            if best is None or r > best[0]:
                best = (r, f"{NAMES[i]} {name}")
    return best[1], round(float(best[0]), 2)


def chord_timeline(y, sr, win=1.0):
    yh = librosa.effects.harmonic(y)
    ch = librosa.feature.chroma_cqt(y=yh, sr=sr)
    t = librosa.times_like(ch, sr=sr)
    tmpl = {}
    for r in range(12):
        for q, iv in (('', [0, 4, 7]), ('m', [0, 3, 7]), ('7', [0, 4, 7, 10])):
            v = np.zeros(12); v[[(r + i) % 12 for i in iv]] = 1
            tmpl[NAMES[r] + q] = v / np.linalg.norm(v)
    seq = []
    for s in np.arange(0, t[-1], win):
        m = (t >= s) & (t < s + win)
        if not m.any():
            continue
        v = ch[:, m].mean(1)
        if v.sum() < 1e-6:
            continue
        v = v / np.linalg.norm(v)
        name = max(tmpl, key=lambda k: tmpl[k] @ v - (0.06 if k.endswith('7') else 0))
        seq.append((float(s), name))
    runs = []
    for s, c in seq:
        if runs and runs[-1][1] == c:
            runs[-1][2] = s + win
        else:
            runs.append([s, c, s + win])
    return ch.mean(1), [{"start": round(a, 1), "end": round(b, 1), "chord": c} for a, c, b in runs]


def tempo_report(y, sr):
    oenv = librosa.onset.onset_strength(y=y, sr=sr)
    tempo = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=oenv, sr=sr))[0])
    segs = []
    seg_len = 15
    dur = len(y) / sr
    for a in np.arange(0, max(dur - 5, 1), seg_len):
        f0, f1 = librosa.time_to_frames([a, min(a + seg_len, dur)], sr=sr)
        if f1 - f0 < 50:
            continue
        tb = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=oenv[f0:f1], sr=sr, start_bpm=tempo))[0])
        segs.append({"from_s": int(a), "bpm": round(tb, 1)})
    return round(tempo, 1), segs


def fit_grid(onsets, period):
    best = None
    for ph in np.linspace(0, period, 240, endpoint=False):
        dev = ((onsets - ph + period / 2) % period) - period / 2
        s = np.median(np.abs(dev))
        if best is None or s < best[0]:
            best = (s, ph, dev)
    return best


def timing_vs_click(onsets, bpm, subdiv=2):
    period = 60.0 / bpm / subdiv
    _, ph, dev = fit_grid(onsets, period)
    ms = dev * 1000
    return {
        "grid": f"{bpm} bpm, {'eighth' if subdiv == 2 else 'beat' if subdiv == 1 else str(subdiv)} notes",
        "median_abs_ms": round(float(np.median(np.abs(ms))), 1),
        "pct_within_30ms": round(float(np.mean(np.abs(ms) <= 30) * 100), 1),
        "mean_ms": round(float(np.mean(ms)), 1),
        "tendency": "rushing (ahead of the click)" if np.mean(ms) < -8 else
                    "dragging (behind the click)" if np.mean(ms) > 8 else "centered on the click",
        "note": "Grid phase is fitted from the playing itself; a click bleed or count-in makes this more exact.",
    }


def drill_check(y, sr, expect, bpm, beats_per_note):
    expect = [FLATS.get(e.strip(), e.strip().upper().replace('B#', 'C')) for e in expect.split(',')]
    raw = librosa.onset.onset_detect(y=y, sr=sr, units='time', backtrack=False)
    min_gap = 0.45 * 60.0 / bpm * beats_per_note  # drills are one note per slot
    onsets = []
    for o in raw:  # one pick can trigger twice; keep the first of any close pair
        if not onsets or o - onsets[-1] >= min_gap:
            onsets.append(float(o))
    results = []
    for i, o in enumerate(onsets):
        end = min(o + 0.35, onsets[i + 1] if i + 1 < len(onsets) else o + 0.35)
        a, b = int((o + 0.03) * sr), int(end * sr)
        if b - a < int(0.08 * sr):
            continue
        f0, vf, _ = librosa.pyin(y[a:b], fmin=70, fmax=1200, sr=sr, frame_length=2048)
        f = f0[vf] if vf is not None else np.array([])
        if len(f) == 0:
            continue
        midi = float(np.median(librosa.hz_to_midi(f)))
        pc = NAMES[int(round(midi)) % 12]
        cents = (midi - round(midi)) * 100
        results.append({"t": round(float(o), 2), "note": f"{pc}{int(round(midi)) // 12 - 1}",
                        "pc": pc, "cents": round(cents), "ok": pc in expect})
    if not results:
        return {"error": "No clear single notes found. Check level and that it's single notes, not chords."}
    t = np.array([r["t"] for r in results])
    period = 60.0 / bpm * beats_per_note
    _, ph, dev = fit_grid(t, period)
    tol = 0.06 if bpm <= 70 else 0.04
    for r, d in zip(results, dev):
        r["timing_ms"] = round(float(d * 1000))
        r["on_time"] = bool(abs(d) <= tol)
    gaps = np.diff(t)
    missed_beats = int(np.sum(np.round(gaps / period) - 1).clip(0)) if len(gaps) else 0
    late = {}
    for r in results:
        if not r["on_time"]:
            late[r["pc"]] = late.get(r["pc"], 0) + 1
    return {
        "expected": expect,
        "notes_played": len(results),
        "pct_correct_note": round(100 * np.mean([r["ok"] for r in results]), 1),
        "pct_on_time": round(100 * np.mean([r["on_time"] for r in results]), 1),
        "tolerance_ms": int(tol * 1000),
        "skipped_beats": missed_beats,
        "off_time_by_note": late,
        "wrong_notes": [r for r in results if not r["ok"]][:10],
        "avg_cents_off": round(float(np.mean([abs(r["cents"]) for r in results])), 1),
        "sequence": " ".join(r["note"] + ("" if r["on_time"] else "*") for r in results),
        "legend": "* = more than tolerance off the beat",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--expect", help="drill mode: comma-separated note names, e.g. C,E")
    ap.add_argument("--beats-per-note", type=float, default=1.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    y, sr = librosa.load(a.wav, sr=22050, mono=True)
    out = {"file": a.wav, "duration_s": round(len(y) / sr, 1), "level": level_report(y)}
    yn = y / (np.abs(y).max() + 1e-9)
    out["tuning_cents"] = round(float(librosa.estimate_tuning(y=yn, sr=sr)) * 100)

    if a.expect:
        if not a.bpm:
            sys.exit("--expect needs --bpm (the metronome tempo)")
        out["drill"] = drill_check(yn, sr, a.expect, a.bpm, a.beats_per_note)
    else:
        chroma_mean, chords = chord_timeline(yn, sr)
        out["key"], out["key_confidence"] = key_estimate(chroma_mean)
        out["chords"] = chords
        out["tempo_bpm"], out["tempo_by_section"] = tempo_report(yn, sr)
        if a.bpm:
            on = librosa.onset.onset_detect(y=yn, sr=sr, units='time')
            out["timing"] = timing_vs_click(on, a.bpm)
        out["caveats"] = ["Chord names come from 1-second windows; drop-2 and other inversions can be misread (e.g. D as Am).",
                          "Strum patterns, dynamics and feel are only roughly measured; treat them as questions."]

    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"File: {out['file']}  ({out['duration_s']} s)")
    lv = out["level"]; print(f"Level: peak {lv['peak_dbfs']} dBFS, rms {lv['rms_dbfs']} dBFS. {lv['advice']}")
    print(f"Tuning: {out['tuning_cents']:+d} cents from A440")
    if "drill" in out:
        d = out["drill"]
        if "error" in d:
            print(d["error"]); return
        for k in ("expected", "notes_played", "pct_correct_note", "pct_on_time", "tolerance_ms",
                  "skipped_beats", "off_time_by_note", "avg_cents_off"):
            print(f"{k}: {d[k]}")
        print("sequence:", d["sequence"], f"  ({d['legend']})")
        for w in d["wrong_notes"]:
            print(f"  wrong note at {w['t']} s: {w['note']}")
    else:
        print(f"Key: {out['key']} (confidence {out['key_confidence']})")
        print("Chords: " + "  ".join(f"{c['start']:.0f}s {c['chord']}" for c in out["chords"]))
        print(f"Tempo: ~{out['tempo_bpm']} bpm; by section: " +
              ", ".join(f"{s['from_s']}s {s['bpm']}" for s in out["tempo_by_section"]))
        if "timing" in out:
            print("Timing vs click:", json.dumps(out["timing"]))
        for c in out["caveats"]:
            print("Note:", c)


if __name__ == "__main__":
    main()
