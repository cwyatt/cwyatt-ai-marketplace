#!/usr/bin/env python3
"""Fretboard trainer: where every note lives, what to drill next, and progress.

Usage:
  python fretboard.py where C            # every C on the neck (frets 0-15), with octave-shape hops
  python fretboard.py map                 # text fretboard of all natural notes
  python fretboard.py next  --progress P  # today's drill from progress file P (JSON)
  python fretboard.py log C --bpm 50 --beats-per-note 1 --on-time 85 --correct 100 --progress P
  python fretboard.py quiz 8              # random positions to name (answers at the end)
"""
import argparse, json, os, random, datetime

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
STRINGS = [('E', 4), ('A', 9), ('D', 2), ('G', 7), ('B', 11), ('e', 4)]  # low to high
ORDER = ['C', 'E', 'G', 'A', 'D', 'F', 'B', 'F#', 'A#', 'C#', 'D#', 'G#']
# Mastery ladder: each rung must be passed (>=90% on time, >=95% correct) on two separate days.
LADDER = [(50, 2), (50, 1), (60, 1), (72, 1), (80, 1)]  # (bpm, beats per note)


def positions(note, max_fret=15):
    pc = NAMES.index(note)
    out = []
    for s, (name, open_pc) in enumerate(STRINGS):
        frets = [f for f in range(max_fret + 1) if (open_pc + f) % 12 == pc]
        out.append((name, frets))
    return out


def cmd_where(note):
    print(f"Every {note} (frets 0-15), low string to high:")
    for name, frets in positions(note):
        print(f"  {name} string: frets {', '.join(map(str, frets))}")
    print("\nOctave hops: from E or A string, 2 strings up + 2 frets up.")
    print("             from D or G string, 2 strings up + 3 frets up (the B string shift).")


def cmd_map():
    nat = {'C', 'D', 'E', 'F', 'G', 'A', 'B'}
    print("fret  " + " ".join(f"{f:>3}" for f in range(13)))
    for name, open_pc in reversed(STRINGS):
        row = []
        for f in range(13):
            n = NAMES[(open_pc + f) % 12]
            row.append(f"{n if n in nat else '.':>3}")
        print(f"{name:>4}  " + " ".join(row))
    print("Dots at 3 5 7 9 12. Landmarks: 5th fret = next string's open note (except G->B at 4th).")


def load(p):
    if p and os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"notes": {}, "log": []}


def save(p, d):
    with open(p, 'w') as f:
        json.dump(d, f, indent=2)


def rung_of(state):
    return state.get("rung", 0)


def cmd_next(p):
    d = load(p)
    notes = d["notes"]
    active = [n for n in ORDER if n in notes and notes[n].get("rung", 0) < len(LADDER)]
    mastered = [n for n in ORDER if n in notes and notes[n].get("rung", 0) >= len(LADDER)]
    if len(active) < 2:
        for n in ORDER:
            if n not in notes:
                notes[n] = {"rung": 0, "passes": 0}
                active.append(n)
                if len(active) >= 2:
                    break
        save(p, d)
    focus = active[:2]
    review = random.sample(mastered, min(2, len(mastered))) if mastered else []
    print(f"Today's drill (about 5 minutes):")
    for n in focus:
        bpm, bpn = LADDER[min(notes[n]['rung'], len(LADDER) - 1)]
        each = "every beat" if bpn == 1 else f"every {bpn} beats"
        print(f"  {n}: metronome {bpm}, one {n} {each}, say it aloud. Rung {notes[n]['rung'] + 1}/{len(LADDER)}"
              f" ({notes[n].get('passes', 0)}/2 passing days)")
    if review:
        print(f"  Review (mix in, 1 minute): {', '.join(review)}")
    print("Pass = 90% on time and 95% right notes. Record it and run analyze_take.py with --expect to score it.")


def cmd_log(p, note, bpm, bpn, on_time, correct):
    d = load(p)
    s = d["notes"].setdefault(note, {"rung": 0, "passes": 0})
    today = datetime.date.today().isoformat()
    d["log"].append({"date": today, "note": note, "bpm": bpm, "beats_per_note": bpn,
                     "on_time": on_time, "correct": correct})
    target = LADDER[min(s["rung"], len(LADDER) - 1)]
    passed = on_time >= 90 and correct >= 95 and bpm >= target[0] and bpn <= target[1]
    if passed and s.get("last_pass") != today:
        s["passes"] = s.get("passes", 0) + 1
        s["last_pass"] = today
        if s["passes"] >= 2:
            s["rung"] += 1
            s["passes"] = 0
            print(f"{note}: moved up to rung {s['rung'] + 1}" if s["rung"] < len(LADDER) else f"{note}: mastered!")
        else:
            print(f"{note}: passing day recorded (1/2 at this rung).")
    else:
        print(f"{note}: logged. {'Already passed today.' if passed else 'Not a pass yet; same rung next time.'}")
    save(p, d)


def cmd_quiz(k):
    qs = []
    for _ in range(k):
        s = random.randrange(6)
        f = random.randint(0, 12)
        name, open_pc = STRINGS[s]
        qs.append((name, f, NAMES[(open_pc + f) % 12]))
    for i, (name, f, _) in enumerate(qs, 1):
        print(f"{i}. {name} string, fret {f}")
    print("\nAnswers: " + ", ".join(f"{i}:{n}" for i, (_, _, n) in enumerate(qs, 1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['where', 'map', 'next', 'log', 'quiz'])
    ap.add_argument('arg', nargs='?')
    ap.add_argument('--progress', default='fretboard.json')
    ap.add_argument('--bpm', type=float, default=50)
    ap.add_argument('--beats-per-note', type=float, default=1)
    ap.add_argument('--on-time', type=float, default=0)
    ap.add_argument('--correct', type=float, default=0)
    a = ap.parse_args()
    if a.cmd == 'where':
        cmd_where(a.arg.upper() if a.arg else 'C')
    elif a.cmd == 'map':
        cmd_map()
    elif a.cmd == 'next':
        cmd_next(a.progress)
    elif a.cmd == 'log':
        cmd_log(a.progress, a.arg.upper(), a.bpm, a.beats_per_note, a.on_time, a.correct)
    elif a.cmd == 'quiz':
        cmd_quiz(int(a.arg or 8))


if __name__ == '__main__':
    main()
