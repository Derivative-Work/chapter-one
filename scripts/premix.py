"""M1b: the take with its own bell as the chime -> audio/sfx/bell_chime.wav and audio/mix/chapter-one-premix.wav.

The human asked for the chimes to be the take's tubular bells, pulled from the stems, and chose the run at about
23-27 s (human interventions 5, 6). That run is a melody on the percussion stem, alone there, coming down to the
tonic before "Chapter One."; its last three notes (config/edl.json "bell") are the chime. Where it is added, each
note is set on a pulse of the music (bells[].beats_s; human interventions 7): the notes are moved, never stretched,
each cut just before the next one's strike with a short crossfade. audio/sfx/bell_chime.wav is the clip as played.
It is laid onto Suno's export at the song times in config/edl.json "bells" BEFORE the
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


def on_beats(bell, beats):
    """The clip with each note's strike moved onto its beat -> (audio, first sample in the song)."""
    notes, s0 = B["notes_s"], B["song_s"][0]
    pre, xf = int(0.015 * SR), int(B["xfade_ms"] * SR / 1000)
    cuts = [0] + [int(round((t - s0) * SR)) - pre for t in notes[1:]] + [len(bell)]  # in the clip
    offs = [int(round((bt - (t - s0)) * SR)) for bt, t in zip(beats, notes)]  # clip sample 0 -> song sample, per note
    start = offs[0]
    out = np.zeros((offs[-1] + len(bell) - start, bell.shape[1]))
    for k in range(len(notes)):
        a = cuts[k]
        # this note runs until the next one starts in the song (plus the crossfade), wherever that falls in the clip
        e = len(bell) if k == len(notes) - 1 else min(len(bell), cuts[k + 1] + offs[k + 1] - offs[k] + xf)
        seg = bell[a:e].copy()
        if k > 0:
            seg[:xf] *= np.linspace(0, 1, xf)[:, None]
        if k < len(notes) - 1:
            seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
        o = a + offs[k] - start
        out[o:o + len(seg)] += seg
    return out, start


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
        g = 10 ** (c["gain_db"] / 20)
        y, i = on_beats(bell, c["beats_s"])
        y = y[:max(0, len(mix) - i)] * g
        mix[i:i + len(y)] += y
        w = slice(int(c["song_s"] * SR), int((c["song_s"] + 0.5) * SR))
        lvl = lambda z: round(float(10 * np.log10((z ** 2).mean() + 1e-20)), 1)  # noqa: E731
        rep.append({"id": c["id"], "song_s": c["song_s"], "gain_db": c["gain_db"], "bell_db_first_0.5s":
                    lvl(bell[int((B["onset_s"] - B["song_s"][0]) * SR):][:SR // 2] * g), "song_db_there": lvl(song[w]),
                    "beats_s": c["beats_s"], "added_from_s": round(i / SR, 3), "added_dur_s": round(len(y) / SR, 3)})
    peak = float(np.abs(mix).max())
    assert peak < 1.0, peak
    sf.write(str(ROOT / "audio/mix/chapter-one-premix.wav"), mix, SR, subtype="PCM_24")
    out = {"bell": {"dur_s": round(len(bell) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(bell).max())), 1)},
           "placed": rep, "premix_peak_dbfs": round(20 * np.log10(peak), 2)}
    json.dump(out, open(ROOT / "timing/premix.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
