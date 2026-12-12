"""The added chimes, before and after a change, for the ear (human interventions 52): each spot where a chime is added
(config/edl.json "bells"), four seconds before it to five after, first from the master as it was, then from the
master as it is, a second of quiet between; both post-filtered, as the video carries them.
Usage: .venv/bin/python -I scripts/chime_audition.py <the old master.wav> [<out name>]
  -> review/m5/<out name, chimes>.wav and .mp3
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
EDL = json.load(open(ROOT / "config/edl.json"))
old, sr = sf.read(sys.argv[1], dtype="float64", always_2d=True)
new, _ = sf.read(str(ROOT / "audio/mix/chapter-one-premix-m6f10k-nofallback.wav"), dtype="float64", always_2d=True)
gap, cuts = np.zeros((sr, 2)), []
for c in EDL["bells"]:
    if c.get("in_take"):
        continue
    w = slice(int((c["song_s"] - 4.0) * sr), int((c["song_s"] + 5.0) * sr))
    cuts += [old[w], gap, new[w], gap]
    print(c["id"], c["song_s"], c.get("notes"), "differs by", round(float(20 * np.log10(np.abs(new[w] - old[w]).max() + 1e-12)), 1), "dB at most")
out = ROOT / "review/m5" / ((sys.argv[2] if len(sys.argv) > 2 else "chimes") + ".wav")
sf.write(str(out), np.concatenate(cuts[:-1]), sr, subtype="PCM_24")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(out), "-b:a", "192k", str(out.with_suffix(".mp3"))], check=True)
print(out, round(sum(len(c) for c in cuts[:-1]) / sr, 1), "s")
