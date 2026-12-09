"""M1b: the take with its own bells as the chime -> audio/sfx/bell_chime.wav and audio/mix/chapter-one-premix.wav.

The human asked for the chimes to be the take's tubular bells, pulled from the stems, and chose the run at about
23-27 s (human interventions 5, 6). That run is a melody on the percussion stem, alone there, coming down to the
tonic before "Chapter One."; three of its notes (config/edl.json "bell") are the chime. Where it is added
(config/edl.json "bells"), each note is set on a pulse of the music (beats_s; human interventions 7): the notes are
moved, never stretched, each ending where the next begins with a short crossfade; the last rings out.
It is laid onto Suno's export BEFORE the post-filter, so the bells are post-filtered wherever they sound
(scripts/postfilter.sh runs next). No cut, no stretch: the premix is the take plus the bells, on the take's timeline.
audio/sfx/bell_chime.wav is the chime alone, on the first spot's beats.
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


def on_beats(stem, beats):
    """The chime with each note's strike on its beat -> (audio, first sample in the song)."""
    notes = B["notes"]
    xf, fi, fo = int(B["xfade_ms"] * SR / 1000), int(B["fade_in_ms"] * SR / 1000), int(B["fade_out_s"] * SR)
    # where each piece starts in the song
    starts = [int(round((bt - (n["onset_s"] - n["from_s"])) * SR)) for bt, n in zip(beats, notes)]
    segs = []
    for k, n in enumerate(notes):
        a = int(round(n["from_s"] * SR))
        length = int(round((n["to_s"] - n["from_s"]) * SR)) if k == len(notes) - 1 else starts[k + 1] - starts[k] + xf
        seg = stem[a:a + length].copy()
        f_in = fi if k == 0 else xf
        seg[:f_in] *= np.linspace(0, 1, f_in)[:, None]
        if k == len(notes) - 1:
            seg[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
        else:
            seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
        segs.append(seg)
    out = np.zeros((starts[-1] + len(segs[-1]) - starts[0], stem.shape[1]))
    for s, seg in zip(starts, segs):
        out[s - starts[0]:s - starts[0] + len(seg)] += seg
    return out, starts[0]


def main():
    stem, sr = sf.read(str(ROOT / B["stem"]), dtype="float64", always_2d=True)
    assert sr == SR
    song, _ = sf.read(str(ROOT / EDL["take"]), dtype="float64", always_2d=True)
    mix = song.copy()
    lvl = lambda z: round(float(10 * np.log10((z ** 2).mean() + 1e-20)), 1)  # noqa: E731
    rep, alone = [], None
    for c in EDL["bells"]:
        if c.get("in_take"):  # the take's own bells: nothing added
            continue
        g = 10 ** (c["gain_db"] / 20)
        y, i = on_beats(stem, c["beats_s"])
        if alone is None:
            alone = y
        y = y[:max(0, len(mix) - i)] * g
        mix[i:i + len(y)] += y
        w = slice(int(c["song_s"] * SR), int((c["song_s"] + 0.5) * SR))
        rep.append({"id": c["id"], "song_s": c["song_s"], "gain_db": c["gain_db"], "beats_s": c["beats_s"],
                    "bell_db_first_0.5s": lvl(y[int(0.03 * SR):][:SR // 2]), "song_db_there": lvl(song[w]),
                    "added_from_s": round(i / SR, 3), "added_dur_s": round(len(y) / SR, 3)})
    sf.write(str(ROOT / "audio/sfx/bell_chime.wav"), alone, SR, subtype="PCM_24")
    peak = float(np.abs(mix).max())
    assert peak < 1.0, peak
    sf.write(str(ROOT / "audio/mix/chapter-one-premix.wav"), mix, SR, subtype="PCM_24")
    out = {"bell": {"dur_s": round(len(alone) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(alone).max())), 1)},
           "placed": rep, "premix_peak_dbfs": round(20 * np.log10(peak), 2)}
    json.dump(out, open(ROOT / "timing/premix.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
