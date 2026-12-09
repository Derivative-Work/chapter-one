"""M1b: the take with its own bell as the chime -> audio/sfx/bell_chime.wav and audio/mix/chapter-one-premix.wav.

The human asked for the chimes to be the take's tubular bell, pulled from the stems (human interventions 5). The take
strikes one bell alone at 16.04 s, just before the narration: the percussion stem is silent before it (-80 dB) and
carries the strike and four seconds of ring; the "other" stem carries more of the ring. That strike is the chime, one
sample every time (brief). It is laid onto Suno's export at the song times in config/edl.json "bells" BEFORE the
post-filter, so the bells are post-filtered wherever they sound (scripts/postfilter.sh runs next). No cut, no stretch:
the premix is the take plus the bells, on the take's timeline.
Usage: .venv/bin/python -I scripts/premix.py
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
EDL = json.load(open(ROOT / "config/edl.json"))
B = EDL["bell"]
SR = 48000


def main():
    a, b = int(B["song_s"][0] * SR), int(B["song_s"][1] * SR)
    bell = 0
    for stem in B["stems"]:
        x, sr = sf.read(str(ROOT / stem), start=a, stop=b, dtype="float64", always_2d=True)
        assert sr == SR
        bell = bell + x
    n_in, n_out = int(B["fade_in_ms"] * SR / 1000), int(B["fade_out_s"] * SR)
    bell[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    bell[-n_out:] *= np.cos(np.linspace(0, np.pi / 2, n_out))[:, None] ** 2
    sf.write(str(ROOT / "audio/sfx/bell_chime.wav"), bell, SR, subtype="PCM_24")
    song, _ = sf.read(str(ROOT / EDL["take"]), dtype="float64", always_2d=True)
    mix = song.copy()
    rep = []
    for c in EDL["bells"]:
        if c.get("in_take"):  # the take's own bells: nothing added
            continue
        i = int(round((c["song_s"] - B["onset_s"] + B["song_s"][0]) * SR))  # the strike itself lands on song_s
        g = 10 ** (c["gain_db"] / 20)
        y = bell[:max(0, len(mix) - i)] * g
        mix[i:i + len(y)] += y
        w = slice(int(c["song_s"] * SR), int((c["song_s"] + 0.5) * SR))
        lvl = lambda z: round(float(10 * np.log10((z ** 2).mean() + 1e-20)), 1)  # noqa: E731
        rep.append({"id": c["id"], "song_s": c["song_s"], "gain_db": c["gain_db"], "bell_db_first_0.5s":
                    lvl(bell[int((B["onset_s"] - B["song_s"][0]) * SR):][:SR // 2] * g), "song_db_there": lvl(song[w])})
    peak = float(np.abs(mix).max())
    assert peak < 1.0, peak
    sf.write(str(ROOT / "audio/mix/chapter-one-premix.wav"), mix, SR, subtype="PCM_24")
    out = {"bell": {"dur_s": round(len(bell) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(bell).max())), 1)},
           "placed": rep, "premix_peak_dbfs": round(20 * np.log10(peak), 2)}
    json.dump(out, open(ROOT / "timing/premix.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
