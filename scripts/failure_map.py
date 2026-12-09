"""M1b: where the post-filter fails on this song -> timing/failure_map.json and A/B clips in audio/check/.

music-deslop's fallback passes the input through wherever the model's raw output turns noisy. The master is the
no-fallback run (the model's change everywhere), so in those passages the master carries the model's failure. This
maps them: the regions from the fallback run's log (log/render_logs/m1b_postfilter.log), checked against the audio by
subtracting the with-fallback run from the no-fallback run (inside a region the difference is the failing change;
outside, the two should be identical), with each region's level, where its energy sits, and the lines and shots it
covers (timing/map.json). After Folks Like Us's scripts/failure_map.py (same author, MIT).
Clips per region, from 2 s before to 2 s after: F<n>_nofallback, F<n>_fallback, F<n>_artifact (the difference, +20 dB).
Usage: .venv/bin/python -I scripts/failure_map.py
"""
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
EDL = json.load(open(ROOT / "config/edl.json"))
MAP = json.load(open(ROOT / "timing/map.json"))
SR = 48000


def db(x):
    return round(float(10 * np.log10((x ** 2).mean() + 1e-20)), 1)


def main():
    nf, _ = sf.read(str(ROOT / EDL["masters"]["nofallback"]), dtype="float64", always_2d=True)
    fb, _ = sf.read(str(ROOT / EDL["masters"]["fallback"]), dtype="float64", always_2d=True)
    pre, _ = sf.read(str(ROOT / EDL["masters"]["premix"]), dtype="float64", always_2d=True)
    n = min(len(nf), len(fb), len(pre))
    nf, fb, pre = nf[:n], fb[:n], pre[:n]
    diff = nf - fb
    log = (ROOT / "log/render_logs/m1b_postfilter.log").read_text()
    regs = [(int(a) * 60 + float(b), int(c) * 60 + float(d))
            for a, b, c, d in re.findall(r"fallback (\d+):([\d.]+)-(\d+):([\d.]+):", log)]
    off = MAP["segments"][1]["edit_start"] - MAP["segments"][1]["song_from"]
    inside = np.zeros(n, bool)
    out = []
    for k, (a, b) in enumerate(regs, 1):
        i, j = int(a * SR), int(b * SR)
        inside[max(0, i - SR):j + SR] = True  # the fallback fades over 0.5 s
        d = diff[i:j]
        spec = np.abs(np.fft.rfft(d.mean(1) * np.hanning(len(d)))) ** 2
        f = np.fft.rfftfreq(len(d), 1 / SR)
        tot = spec.sum() + 1e-30
        bands = {name: round(float(100 * spec[(f >= lo) & (f < hi)].sum() / tot), 1)
                 for name, lo, hi in (("under 1 kHz", 0, 1e3), ("1-4 kHz", 1e3, 4e3), ("4-10 kHz", 4e3, 1e4),
                                      ("over 10 kHz", 1e4, 24e3))}
        # where in the region it is strongest: 0.5 s windows of the difference
        w = SR // 2
        lv = [db(d[m:m + w]) for m in range(0, len(d) - w + 1, w)]
        m = int(np.argmax(lv))
        lines = [l["text"] for l in MAP["lines"] if l["song_end"] > a and l["song_start"] < b]
        shots = [s["id"] for s in MAP["shots"] if s["song_start"] is not None and s["song_end"] is not None
                 and s["song_end"] > a and s["song_start"] < b]
        bells = [c["id"] for c in MAP["bells"] if a - 0.5 <= c["song_s"] <= b]
        out.append({"id": f"F{k}", "song_s": [a, b], "edit_s": [round(a + off, 2), round(b + off, 2)],
                    "dur_s": round(b - a, 1), "artifact_db": db(d), "master_db": db(nf[i:j]),
                    "relative_db": round(db(d) - db(nf[i:j]), 1),
                    "model_change_relative_db": round(db((nf - pre)[i:j]) - db(nf[i:j]), 1),
                    "strongest_0.5s": {"song_s": round(a + m * 0.5, 1), "relative_db": round(lv[m] - db(nf[i:j]), 1)},
                    "energy_percent": bands, "lines": lines, "shots": shots, "bells": bells,
                    "confirmed_by_ear": None})
        c0, c1 = max(0, i - 2 * SR), min(n, j + 2 * SR)
        for name, x in (("nofallback", nf), ("fallback", fb), ("artifact", diff * 10)):
            sf.write(str(ROOT / f"audio/check/F{k}_{name}.wav"), np.clip(x[c0:c1], -1, 1), SR, subtype="PCM_24")
        out[-1]["clip_offset_s"] = round(c0 / SR, 2)
    res = {"_doc": "Passages where music-deslop's fallback would step in on the premix (song time; edit time = +8 s). "
                   "The master is the no-fallback run, so it carries the model's failing change there. artifact = "
                   "no-fallback minus with-fallback. relative_db is against the master in the same span. "
                   "confirmed_by_ear is the human's. Made by scripts/failure_map.py.",
           "outside_regions_difference_db": db(diff[~inside]),
           "whole_song": {"model_change_relative_db": round(db(nf - pre) - db(nf), 1)},
           "total_s": round(sum(b - a for a, b in regs), 1), "regions": out}
    json.dump(res, open(ROOT / "timing/failure_map.json", "w"), indent=1, ensure_ascii=False)
    print("outside regions:", res["outside_regions_difference_db"], "dB; total", res["total_s"], "s; whole-song change",
          res["whole_song"]["model_change_relative_db"], "dB rel")
    for r in out:
        print(f"{r['id']} {r['song_s'][0]:6.1f}-{r['song_s'][1]:6.1f} ({r['dur_s']:4.1f} s) artifact {r['artifact_db']} dB, "
              f"{r['relative_db']} rel (peak window {r['strongest_0.5s']}), model change {r['model_change_relative_db']} rel; "
              f"{r['energy_percent']}\n     shots {r['shots'][0]}-{r['shots'][-1]} bells {r['bells']} | " + " / ".join(r["lines"]))


if __name__ == "__main__":
    main()
