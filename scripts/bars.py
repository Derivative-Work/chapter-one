"""M1 timing: estimate bar lines on the take -> timing/bars.json, and a click track to check them by ear.

The take has no project tempo and Suno flattened the odd meters (planning chat 7), so the grid is measured:
1. Pulse: librosa's beat tracker on the drums, percussion and bass stems (timing/m0_audio_checks.json), about 152 per
   minute, taken as eighth notes at 76 bpm.
2. Bars: 8 pulses (4/4 at 76 bpm). In each passage (config below: the movements, split where the arrangement changes)
   the bar phase is the one where the harmony changes most: chroma (CQT) of the bass, keyboard, guitar, strings and
   synth stems, median per pulse, cosine distance between neighbouring pulses, averaged per phase (mod 8).
   "margin" = the best phase's mean change over the runner-up's that is not its half-bar twin; under 1.3 the phase is
   a guess. A half-bar twin (phase + 4) scoring close means the harmony moves twice a bar there.
3. audio/check/click_bars.wav: the song at -6 dB with a high click on each bar line and a low one on the half bar.
An estimate for placing cuts, to be checked by ear (docs/plan.md, M1 gate). CPU, about 30 s.
Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/bars.py
"""
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/timing.json"))
PULSES = np.array(json.load(open(ROOT / CFG["beats"]["from"]))["beat_track_rhythm_stems"]["beats_s"])
PER_BAR = CFG["beats"]["pulses_per_bar"]
# Passages: [name, from_s, to_s]. Boundaries read off the aligned lyrics (timing/words.json) and the level checks.
PASSAGES = CFG["bar_passages"]
HARMONY = ["3 Bass", "5 Keyboard", "4 Guitar", "7 Strings", "8 Synth"]


def main():
    x = 0
    for n in HARMONY:
        a, sr = sf.read(str(ROOT / f"audio/stems/suno/{n}.wav"), dtype="float32")
        x = x + a.mean(1)
    y = librosa.resample(x, orig_sr=sr, target_sr=22050)
    C = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512)
    bf = librosa.time_to_frames(PULSES, sr=22050, hop_length=512)
    Cb = librosa.util.sync(C, bf, aggregate=np.median)[:, 1:]
    Cb = Cb / (np.linalg.norm(Cb, axis=0, keepdims=True) + 1e-9)
    nov = np.r_[0, 1 - (Cb[:, 1:] * Cb[:, :-1]).sum(0)][:len(PULSES) - 1]  # nov[i]: change entering pulse i
    out, bars = [], []
    for name, a, b in PASSAGES:
        idx = np.where((PULSES[:-1] >= a) & (PULSES[:-1] < b))[0]
        f = np.array([float(np.mean(nov[idx[idx % PER_BAR == k]])) if (idx % PER_BAR == k).any() else 0.0
                      for k in range(PER_BAR)])
        k = int(np.argmax(f))
        twin = (k + PER_BAR // 2) % PER_BAR
        rest = max(f[j] for j in range(PER_BAR) if j not in (k, twin))
        margin = round(float(f[k] / (rest + 1e-9)), 2)
        lines = [int(i) for i in idx if i % PER_BAR == k]
        out.append({"passage": name, "from_s": a, "to_s": b, "phase": k, "margin": margin,
                    "half_bar_twin_ratio": round(float(f[twin] / (f[k] + 1e-9)), 2),
                    "mean_change_by_phase": [round(float(v), 3) for v in f], "n_bars": len(lines)})
        bars += [{"s": round(float(PULSES[i]), 3), "pulse": i, "passage": name, "half_s":
                  round(float(PULSES[min(i + PER_BAR // 2, len(PULSES) - 1)]), 3)} for i in lines]
        print(f"{name:28s} {a:6.1f}-{b:6.1f} phase {k} margin {margin:5.2f} twin {out[-1]['half_bar_twin_ratio']:.2f} "
              f"bars {len(lines):3d} first {PULSES[lines[0]] if lines else 0:.2f}")
    json.dump({"_doc": "Estimated bar lines (song time). Made by scripts/bars.py; see its docstring. Check by ear "
                       "against audio/check/click_bars.wav.",
               "pulse_median_s": round(float(np.median(np.diff(PULSES))), 4), "pulses_per_bar": PER_BAR,
               "passages": out, "bars": bars}, open(ROOT / "timing/bars.json", "w"), indent=1)
    song, sr = sf.read(str(ROOT / CFG["master"]), dtype="float32", always_2d=True)
    mix = song * 0.5
    t = np.arange(int(0.03 * sr)) / sr
    hi = (0.5 * np.sin(2 * np.pi * 2000 * t) * np.exp(-t * 150)).astype("float32")
    lo = (0.3 * np.sin(2 * np.pi * 1000 * t) * np.exp(-t * 150)).astype("float32")
    for b in bars:
        for s, c in ((b["s"], hi), (b["half_s"], lo)):
            i = int(s * sr)
            if i + len(c) <= len(mix):
                mix[i:i + len(c)] += c[:, None]
    (ROOT / "audio/check").mkdir(exist_ok=True)
    sf.write(str(ROOT / "audio/check/click_bars.wav"), mix, sr, subtype="PCM_16")


if __name__ == "__main__":
    main()
