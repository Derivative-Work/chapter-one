"""M1: apply the audio edit list -> edit/audio/chapter-one-edit-<master>.wav (48 kHz stereo, 24-bit).

Reads timing/map.json (scripts/timing_map.py): the song segments are copied sample for sample onto the edit timeline
with their fades (never stretched), the added sounds are laid on top, and one gain brings the song to the brief's
-14 LUFS integrated if the true peak allows (config/edl.json loudness; no limiter: the final master is M6's).
Also writes a cut-check copy with a tick on every shot cut.
Usage: .venv/bin/python -I scripts/audio_edit.py [nofallback|fallback|premix ...]      (CPU, a few seconds each)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
EDL = json.load(open(ROOT / "config/edl.json"))
MAP = json.load(open(ROOT / "timing/map.json"))
SR = 48000


def loudness(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    tail = out[out.rfind("Summary:"):]
    return {"lufs_i": float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)),
            "lra": float(re.search(r"LRA:\s+(-?[\d.]+) LU", tail).group(1)),
            "true_peak_dbtp": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))}


def fade(x, n_in=0, n_out=0):
    x = x.copy()
    if n_in:
        x[:n_in] *= np.linspace(0, 1, n_in)[:, None] ** 2
    if n_out:
        x[-n_out:] *= np.cos(np.linspace(0, np.pi / 2, n_out))[:, None] ** 2
    return x


def build(name):
    src = ROOT / EDL["masters"][name]
    song, sr = sf.read(str(src), dtype="float64", always_2d=True)
    assert sr == SR
    n = int(round(MAP["duration"] * SR))
    music = np.zeros((n, 2))
    for s in MAP["segments"]:
        if s["type"] != "song":
            continue
        a, b = int(round(s["song_from"] * SR)), int(round(s["song_to"] * SR))
        x = fade(song[a:b], int(s["fade_in_ms"] * SR / 1000), int(s["fade_out_ms"] * SR / 1000))
        i = int(round(s["edit_start"] * SR))
        music[i:i + len(x)] += x
    fx = np.zeros((n, 2))
    for s in MAP["sounds"]:
        if "song_s" in s:  # a stem clip
            y, _ = sf.read(str(ROOT / s["source"]), start=int(s["song_s"][0] * SR), stop=int(s["song_s"][1] * SR),
                           dtype="float64", always_2d=True)
            y = fade(y, int(0.01 * SR), int(s.get("fade_out_ms", 0) * SR / 1000))
        else:
            y, _ = sf.read(str(ROOT / f"audio/sfx/{s['source']}.wav"), dtype="float64", always_2d=True)
            y = np.repeat(y, 2, axis=1) if y.shape[1] == 1 else y
            want = int(round(s["dur"] * SR))
            if want > len(y):
                y = np.tile(y, (want // len(y) + 1, 1))
            y = fade(y[:want], int(s.get("fade_in_s", 0) * SR), int(s.get("fade_out_s", 0.005) * SR))
        y = y * 10 ** (s["gain_db"] / 20)
        i = int(round(s["edit_start"] * SR))
        y = y[:max(0, n - i)]
        fx[i:i + len(y)] += y
    out_dir = ROOT / "edit/audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / f".tmp-{name}.wav"
    sf.write(str(tmp), music + fx, SR, subtype="PCM_24")
    before = loudness(tmp)
    gain = min(EDL["loudness"]["target_lufs"] - before["lufs_i"],
               EDL["loudness"]["max_true_peak_dbtp"] - before["true_peak_dbtp"])
    mix = (music + fx) * 10 ** (gain / 20)
    out = out_dir / f"chapter-one-edit-{name}.wav"
    sf.write(str(out), mix, SR, subtype="PCM_24")
    tmp.unlink()
    after = loudness(out)
    ticks = mix * 0.7
    t = np.arange(int(0.012 * SR)) / SR
    tick = 0.25 * np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 400)
    for s in MAP["shots"][1:]:
        i = int(s["start"] * SR)
        ticks[i:i + len(tick)] += tick[:, None]
    sf.write(str(out_dir / f"chapter-one-edit-{name}-cutcheck.wav"), ticks, SR, subtype="PCM_16")
    rec = {"master": str(src.relative_to(ROOT)), "out": str(out.relative_to(ROOT)), "dur_s": round(n / SR, 3),
           "before_gain": before, "gain_db": round(gain, 2), "after_gain": after}
    print(json.dumps(rec))
    return rec


if __name__ == "__main__":
    names = sys.argv[1:] or [n for n in EDL["masters"] if (ROOT / EDL["masters"][n]).exists()]
    res = {n: build(n) for n in names}
    p = ROOT / "timing/audio_edit.json"
    old = json.load(open(p)) if p.exists() else {}
    old.update(res)
    json.dump(old, open(p, "w"), indent=1)
