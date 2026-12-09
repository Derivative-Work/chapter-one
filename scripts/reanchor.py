"""Before M4: move the cuts that sit on estimated bar lines onto what is actually played there.

The bar lines (timing/bars.json) are a grid estimated from the harmony, and by ear they drift in the opening (human
interventions 8). 17 shots cut on one ("bar_near" in config/shots.json). For each, this finds the strongest note
onset within +-WINDOW s of the bar line, in the rhythm stems first (drums, percussion, bass) and, where they are
silent, in the whole take, and writes it into the shot as "song_s" (the bar line is kept as "was_bar_near"). A cut
with no clear onset nearby keeps its bar line. Also writes timing/reanchor.json and audio/check/click_cuts.wav: the
take at -6 dB with a click on each of these cuts, to check by ear.
Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/reanchor.py [--write]
"""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
WINDOW, HOP, SR = 0.30, 256, 22050
STEMS = ["2 Drums", "6 Percussion", "3 Bass"]
# The opening (human interventions 20): the rhythm-stem onsets there are the bass's pickups, which land before the
# beat, and the estimated bar lines are about 0.6 s early. The downbeats are the bass drum's: two hits in the drum stem
# (35-130 Hz band) at 32.427 and 35.602 s, one bar (3.175 s) apart. The bar before them has a drum hit at 29.263 s; the
# bar after has no drum at all, so it is one bar on from the last hit (38.777 s; the fill that follows ends on 42.0 s,
# one more bar on, which agrees).
KICK = {"5": (29.263, "drum hit one bar before the first bass drum"), "6": (32.427, "bass drum"),
        "7": (35.602, "bass drum"), "8": (38.777, "one bar after the last bass drum (no drum plays here)")}
BARS = np.array([b["s"] for b in json.load(open(ROOT / "timing/bars.json"))["bars"]])


def onsets(y):
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    fr = librosa.onset.onset_detect(onset_envelope=env, sr=SR, hop_length=HOP, backtrack=False)
    return librosa.frames_to_time(fr, sr=SR, hop_length=HOP), env[fr] / (np.percentile(env, 99) + 1e-9)


def main():
    take, _ = librosa.load(ROOT / "audio/song/chapter-one-suno.wav", sr=SR, mono=True)
    rhythm = sum(librosa.load(ROOT / f"audio/stems/suno/{s}.wav", sr=SR, mono=True)[0] for s in STEMS)
    sources = (("rhythm stems", onsets(rhythm), 0.25), ("whole take", onsets(take), 0.25))
    cfg_path = ROOT / "config/shots.json"
    cfg = json.load(open(cfg_path))
    rows = []
    for shot in cfg["shots"]:
        c = shot["cut"]
        near = c.get("bar_near", c.get("was_bar_near"))
        if near is None:
            continue
        bar = float(BARS[np.argmin(np.abs(BARS - near))])
        row = {"shot": shot["id"], "bar_s": round(bar, 3), "cut_s": round(bar, 3), "shift_ms": 0, "on": "bar line (no clear onset)"}
        for name, (t, st), floor in sources:
            m = np.abs(t - bar) <= WINDOW
            if m.any() and st[m].max() >= floor:
                # the strongest onset; among those within 80% of it, the one nearest the bar line
                cand = t[m][st[m] >= 0.8 * st[m].max()]
                best = float(cand[np.argmin(np.abs(cand - bar))])
                row.update(cut_s=round(best, 3), shift_ms=round((best - bar) * 1000), on=name,
                           strength=round(float(st[m][np.argmin(np.abs(t[m] - best))]), 2))
                break
        if shot["id"] in KICK:
            t_k, why = KICK[shot["id"]]
            row.update(cut_s=t_k, shift_ms=round((t_k - bar) * 1000), on=why)
            row.pop("strength", None)
        rows.append(row)
        if "--write" in sys.argv:
            c.pop("bar_near", None)
            c["was_bar_near"] = near
            c["song_s"] = row["cut_s"]
            c["anchored_on"] = row["on"]
    for r in rows:
        print(f"{r['shot']:>3}  bar {r['bar_s']:8.3f}  cut {r['cut_s']:8.3f}  {r['shift_ms']:+5d} ms  {r['on']}")
    json.dump({"_doc": __doc__.split("\n\n")[1], "window_s": WINDOW, "cuts": rows}, open(ROOT / "timing/reanchor.json", "w"), indent=1)
    if "--write" in sys.argv:
        json.dump(cfg, open(cfg_path, "w"), indent=1, ensure_ascii=False)
        open(cfg_path, "a").write("\n")
    y, sr = sf.read(ROOT / "audio/song/chapter-one-suno.wav")
    y = y * 0.5
    n = int(0.03 * sr)
    click = (np.sin(2 * np.pi * 2000 * np.arange(n) / sr) * np.hanning(n) * 0.6)[:, None]
    for r in rows:
        i = int(r["cut_s"] * sr)
        y[i:i + n] += click[: len(y[i:i + n])]
    out = ROOT / "audio/check/click_cuts.wav"
    sf.write(out, np.clip(y, -1, 1), sr)
    print(out)


main()
