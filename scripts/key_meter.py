"""Measure on the take itself what shot 78c's caption would say: is the last chorus a step higher than the first
time the same chorus is sung, and does any passage run in an odd meter?
Usage: .venv/bin/python -I scripts/key_meter.py"""
import json
import numpy as np
import librosa

m = json.load(open("timing/map.json"))
y, sr = librosa.load("audio/song/chapter-one-suno.wav", sr=22050, mono=True)
yh = librosa.effects.harmonic(y)
C = librosa.feature.chroma_cqt(y=yh, sr=sr, hop_length=512)
t = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=512)
NOTES = "C C# D D# E F F# G G# A A# B".split()

def chroma(a, b):
    v = C[:, (t >= a) & (t < b)].mean(axis=1)
    return v / np.linalg.norm(v)

def lines(section, has):
    return [l for l in m["lines"] if l["section"] == section and has in l["text"].lower()]

print("== key: the same chorus, first and last time")
for sec in ("The Founders' Oath", "Grand Reprise", "Chapter One"):
    ls = [l for l in m["lines"] if l["section"] == sec]
    print(sec, [(round(l["song_start"], 1), l["text"][:38]) for l in ls])
def best_shift(a, b):
    return sorted(((float(np.dot(np.roll(a, k), b)), k) for k in range(12)), reverse=True)[:3]
pairs = []
oath = [l for l in m["lines"] if l["section"] == "The Founders' Oath"]
rep = [l for l in m["lines"] if l["section"] == "Grand Reprise"]
for lo in oath:
    for lr in rep:
        wa, wb = set(lo["text"].lower().split()), set(lr["text"].lower().split())
        if len(wa & wb) >= max(3, 0.7 * min(len(wa), len(wb))):
            a, b = chroma(lo["song_start"], lo["song_end"]), chroma(lr["song_start"], lr["song_end"])
            bs = best_shift(a, b)
            pairs.append(bs[0][1])
            print(f"  {lo['text'][:34]!r} @{lo['song_start']:.1f} vs {lr['text'][:34]!r} @{lr['song_start']:.1f}: "
                  + ", ".join(f"shift {k:+d} corr {c:.3f}" for c, k in bs))
print("  best shifts (semitones the reprise is above the oath):", pairs)

print("== key: the reprise before and after the downbeat of the line the brief names")
name = [l for l in rep if "take the name" in l["text"].lower()]
if name:
    d = name[0]["song_start"]
    a, b = chroma(rep[0]["song_start"], d), chroma(d, rep[-1]["song_end"] + 4)
    print(f"  split at {d:.1f} s:", ", ".join(f"shift {k:+d} corr {c:.3f}" for c, k in best_shift(a, b)))
print("== tonal centre by passage (strongest pitch classes; Krumhansl major/minor fit)")
maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
for p in m["grid"]["passages"]:
    v = chroma(p["from_s"], p["to_s"])
    fits = [(np.corrcoef(np.roll(maj, k), v)[0, 1], NOTES[k] + " major") for k in range(12)] + \
           [(np.corrcoef(np.roll(mnr, k), v)[0, 1], NOTES[k] + " minor") for k in range(12)]
    fits.sort(reverse=True)
    top = ", ".join(NOTES[i] for i in np.argsort(-v)[:4])
    print(f"  {p['passage'][:34]:34s} {p['from_s']:6.1f}-{p['to_s']:6.1f}  top {top:14s} {fits[0][1]} {fits[0][0]:.2f} / {fits[1][1]} {fits[1][0]:.2f}")

print("== meter: how the accents repeat, in pulses, passage by passage")
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
ot = librosa.frames_to_time(np.arange(len(oenv)), sr=sr, hop_length=256)
pulses = np.array(m["grid"]["pulses_edit_s"]) - 8.0
for p in m["grid"]["passages"]:
    ps = pulses[(pulses >= p["from_s"]) & (pulses < p["to_s"])]
    if len(ps) < 40:
        print(f"  {p['passage'][:34]:34s} too short"); continue
    # onset strength at each pulse and at the half pulse
    grid = np.sort(np.concatenate([ps, ps[:-1] + np.diff(ps) / 2]))
    s = np.array([oenv[(ot >= g - 0.04) & (ot < g + 0.04)].max() for g in grid])
    s = s - s.mean()
    ac = {lag: float(np.dot(s[:-lag], s[lag:]) / np.dot(s, s)) for lag in range(2, 33)}
    order = sorted(ac, key=ac.get, reverse=True)[:5]
    print(f"  {p['passage'][:34]:34s} pulse {np.median(np.diff(ps)):.3f} s  strongest repeats (half-pulses): "
          + ", ".join(f"{k}:{ac[k]:.2f}" for k in order)
          + f"   | 8:{ac[8]:.2f} 16:{ac[16]:.2f} vs 6:{ac[6]:.2f} 10:{ac[10]:.2f} 12:{ac[12]:.2f} 14:{ac[14]:.2f} 20:{ac[20]:.2f}")
