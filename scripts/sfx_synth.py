"""M1: placeholder post sounds, made in code -> audio/sfx/*.wav (48 kHz mono, 24-bit).

The brief asks for each added sound "from a logged source" (the chime: one glockenspiel sample, the human's or CC0).
The agent has no recordings, so these are synthesised stand-ins that put every cue on the timeline for the M1 listen;
the human approves them or supplies sources (decisions 6). Every sound is deterministic: noise comes from
config/seeds.json "sfx". Since the M1 gate the chime is the take's own bell (scripts/premix.py, human interventions 5);
chime.wav here is unused and kept in case the bell doesn't work by ear.
Usage: .venv/bin/python -I scripts/sfx_synth.py [--chime-hz 2349.32]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
RNG = np.random.default_rng(json.load(open(ROOT / "config/seeds.json"))["sfx"])


def t(dur):
    return np.arange(int(dur * SR)) / SR


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="high", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x)


def norm(x, peak_db):
    return x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)


def chime(f0):
    """A struck metal bar: the free-bar partials (1, 2.756, 5.404, 8.933) with fast-decaying upper modes."""
    x = t(3.0)
    y = sum(a * np.sin(2 * np.pi * f0 * r * x) * np.exp(-x * d)
            for r, a, d in ((1, 1.0, 1.9), (2.756, 0.35, 5.0), (5.404, 0.12, 11.0), (8.933, 0.05, 20.0)))
    click = band(RNG.standard_normal(len(x)), 3000, 9000) * np.exp(-x * 900) * 0.25
    return norm((y + click) * np.minimum(1, x / 0.001), -9)


def thump(f=72, dur=0.45, noise=0.35, drop=25, decay=14):
    x = t(dur)
    y = np.sin(2 * np.pi * (f * x + drop * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * decay)
    n = band(RNG.standard_normal(len(x)), 300, 2500) * np.exp(-x * 60) * noise
    return (y + n) * np.minimum(1, x / 0.002)


def swish(dur, lo, hi, shape=2.0):
    x = t(dur)
    env = np.sin(np.pi * x / dur) ** shape
    return band(RNG.standard_normal(len(x)), lo, hi) * env


def crackle(dur):
    n = int(dur * SR)
    y = band(RNG.standard_normal(n), None, 60) * 6.0          # rumble
    y += band(RNG.standard_normal(n), 2000, 9000) * 0.012      # surface hiss
    for i in RNG.integers(0, n - 200, int(dur * 14)):          # ticks
        a = RNG.uniform(0.05, 0.6) * RNG.choice([-1, 1])
        k = RNG.integers(8, 60)
        y[i:i + k] += a * np.exp(-np.arange(k) / (k / 4))
    turn = int(SR * 60 / 33.333)                               # one pop per turn of the record
    for i in range(int(0.3 * SR), n - 400, turn):
        y[i:i + 300] += 0.9 * np.exp(-np.arange(300) / 40) * np.sin(np.arange(300) / 6)
    return band(y, 20, 11000, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chime-hz", type=float, default=2349.32)  # D7: D sounds at all three in-song chime spots (production log 6)
    a = ap.parse_args()
    out = ROOT / "audio/sfx"
    out.mkdir(parents=True, exist_ok=True)
    x = t(12.0)
    room = band(np.cumsum(RNG.standard_normal(len(x))) / 60, 40, 900, 1) + band(RNG.standard_normal(len(x)), 200, 4000, 1) * 0.02
    room *= 1 + 0.15 * np.sin(2 * np.pi * 0.13 * x)
    fade = int(1.0 * SR)                                        # loopable: crossfade the ends
    room[:fade] = room[:fade] * np.linspace(0, 1, fade) + room[-fade:] * np.linspace(1, 0, fade)
    room = room[:-fade]
    needle = np.zeros(int(1.2 * SR))
    th = thump(55, 0.5, 0.6, 15, 18)
    needle[:len(th)] += th
    k = int(0.09 * SR)
    needle[k:k + 400] += 0.8 * np.exp(-np.arange(400) / 30) * np.sin(np.arange(400) / 3)
    arm = np.zeros(int(0.9 * SR))
    for at, f in ((0.0, 2400), (0.07, 1700)):
        i = int(at * SR)
        arm[i:i + 600] += np.exp(-np.arange(600) / 60) * np.sin(2 * np.pi * f * np.arange(600) / SR)
    th = thump(110, 0.35, 0.2, 10, 28) * 0.5
    i = int(0.16 * SR)
    arm[i:i + len(th)] += th
    flick = np.zeros(int(0.3 * SR))
    s = swish(0.09, 1500, 7000, 1.0)
    flick[:len(s)] += s
    th = thump(140, 0.2, 0.5, 5, 45) * 0.6
    i = int(0.07 * SR)
    flick[i:i + len(th)] += th
    sounds = {
        "chime": chime(a.chime_hz),
        "stamp_thump": norm(thump(), -6),
        "book_slam": norm(thump(58, 0.8, 0.9, 40, 9) + np.r_[swish(0.12, 400, 5000, 0.5) * 0.8, np.zeros(int(0.68 * SR))], -3),
        "page_turn": norm(swish(0.55, 1200, 8000, 1.5) + np.r_[np.zeros(int(0.3 * SR)), swish(0.25, 2500, 9000, 1.0) * 0.6], -18),
        "sleeve_flick": norm(flick, -14),
        "needle_drop": norm(needle, -8),
        "crackle_loop": norm(crackle(24.0), -14),
        "tone_arm_click": norm(arm, -10),
        "room_tone": norm(room, -38),
    }
    for name in ("stamp_thump", "sleeve_flick", "page_turn"):  # made by scripts/sfx_broadband.py since M6 (human interventions 58, 59)
        sounds.pop(name)
    p = ROOT / "timing/sfx.json"
    meta = json.load(open(p)) if p.exists() else {"files": {}}
    meta["chime_hz"] = a.chime_hz
    for name, y in sounds.items():
        sf.write(str(out / f"{name}.wav"), y.astype("float32"), SR, subtype="PCM_24")
        meta["files"][name] = {"dur_s": round(len(y) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(y).max())), 1)}
        print(f"{name:16s} {len(y) / SR:6.2f} s  peak {meta['files'][name]['peak_dbfs']:6.1f} dBFS")
    json.dump(meta, open(p, "w"), indent=1)


if __name__ == "__main__":
    main()
