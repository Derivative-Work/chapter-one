"""M1b: the take with its own bells as the chime -> audio/sfx/bell_chime.wav and audio/mix/chapter-one-premix.wav.

The human asked for the chimes to be the take's tubular bells, pulled from the stems, and chose the run at about
23-27 s (human interventions 5, 6). That run is a melody on the percussion stem, alone there, coming down to the
tonic before "Chapter One."; three of its notes (config/edl.json "bell") are the chime. Where it is added
(config/edl.json "bells"), each note is set on a pulse of the music (beats_s; human interventions 7): the notes are
moved, never stretched, each ending where the next begins with a short crossfade; the last rings out.
It is laid onto Suno's export BEFORE the post-filter, so the bells are post-filtered wherever they sound
(scripts/postfilter.sh runs next). No cut, no stretch: the premix is the take plus the bells, on the take's timeline.
audio/sfx/bell_chime.wav is the chime alone, on the first spot's beats.

Since human interventions 52 ("see about turning the bells into a sampler instrument, then play notes that make sense
in the chords surrounding it") a spot with `notes` is played on the sampler (config/edl.json "bell_sampler"): three
clear notes of the take's last run of bells, each played at any pitch by resampling. `fit` reports, for each pulse of
a spot, how well each of the twelve notes sits with what the other stems play while it sounds: the share of that
note in their chroma, less 0.7 of the stronger of its two neighbours a semitone away (a clash).
Usage: .venv/bin/python -I scripts/premix.py   -> the premix, timing/premix.json (with the fit of each note played);
       to hear a change beside what it replaces: scripts/chime_audition.py, after scripts/postfilter.sh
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


NAMES = "C C# D D# E F F# G G# A A# B".split()


def hz(note, a4):
    return a4 * 2 ** ((NAMES.index(note[:-1]) + 12 * (int(note[-1]) + 1) - 69) / 12)


def samples(stem):
    """The sampler's notes, cleaned and levelled -> [(Hz as measured, audio, the strike's sample in it)]."""
    from scipy.signal import butter, iirnotch, sosfiltfilt, tf2sos
    Z = EDL["bell_sampler"]
    out = []
    for n in Z["samples"]:
        y = stem[int(round(n["from_s"] * SR)):int(round(n["to_s"] * SR))].copy()
        f0 = hz(n["note"], Z["a4_hz"])
        sp = np.abs(np.fft.rfft(y.mean(1) * np.hanning(len(y)), 1 << 19))
        fr = np.fft.rfftfreq(1 << 19, 1 / SR)
        near = (fr > f0 * 2 ** (-1 / 12)) & (fr < f0 * 2 ** (1 / 12))
        f = float(fr[near][sp[near].argmax()])  # its own pitch: the take's bells are a few cents off
        w = 2 ** (Z["clean_cents"] / 1200)
        raw = float(np.sqrt((y ** 2).mean()))
        y = sosfiltfilt(butter(3, [f / w, f * w], btype="band", fs=SR, output="sos"), y, axis=0)
        for h in n.get("notch_hz", []):
            y = sosfiltfilt(tf2sos(*iirnotch(h, 25, fs=SR)), y, axis=0)
        fi, fo = int(Z["fade_in_ms"] * SR / 1000), int(Z["fade_out_s"] * SR)
        y[:fi] *= np.linspace(0, 1, fi)[:, None]
        y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
        kept = float(np.sqrt((y ** 2).mean()))
        y *= 10 ** (Z["level_dbfs"] / 20) / np.abs(y).max()
        out.append({"note": n["note"], "hz": f, "cents": round(1200 * np.log2(f / f0), 1), "audio": y,
                    "strike": int(round((n["onset_s"] - n["from_s"]) * SR)), "kept_db": round(20 * np.log10(kept / raw), 2)})
    return out


def play(smp, notes, beats):
    """The notes on the sampler, each strike on its beat -> (audio, first sample in the song, what was played)."""
    import soxr
    Z = EDL["bell_sampler"]
    damp, parts, told = int(Z["damp_s"] * SR), [], []
    for k, (nt, bt) in enumerate(zip(notes, beats)):
        f = hz(nt, Z["a4_hz"])
        s_ = min(smp, key=lambda q: abs(np.log2(f / q["hz"])))
        r = f / s_["hz"]
        y = soxr.resample(s_["audio"], SR * r, SR, quality="VHQ") if abs(r - 1) > 1e-6 else s_["audio"].copy()
        strike = int(round(s_["strike"] / r))
        if k + 1 < len(notes):  # it rings on under the next note, and is let go
            cut = strike + int(round((beats[k + 1] - bt) * SR))
            if cut < len(y):
                y = y[:cut + damp]
                tail = min(damp, len(y) - cut)
                y[cut:cut + tail] *= np.cos(np.linspace(0, np.pi / 2, damp))[:tail, None] ** 2
        parts.append((int(round(bt * SR)) - strike, y))
        told.append({"note": nt, "hz": round(f, 2), "from_sample": s_["note"], "semitones": round(12 * np.log2(r), 2), "rings_s": round((len(y) - strike) / SR, 2)})
    i0 = min(i for i, _ in parts)
    out = np.zeros((max(i + len(y) for i, y in parts) - i0, 2))
    for i, y in parts:
        out[i - i0:i - i0 + len(y)] += y
    return out, i0, told


def fit(beats):
    """For each pulse, how each of the twelve notes sits with the other stems while a bell struck there sounds."""
    import librosa
    Z = EDL["bell_sampler"]
    a, b, hop = beats[0], beats[-1] + Z["ring_s"], 1024
    tot = 0
    for p in sorted((ROOT / B["stem"]).parent.glob("*.wav")):
        if any(k in p.name for k in ("Percussion", "Drums")):
            continue
        y = sf.read(str(p), start=int((a - 1) * SR), stop=int((b + 1) * SR), dtype="float32", always_2d=True)[0].mean(1)
        if np.abs(y).max() < 1e-4:
            continue
        c = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=hop, bins_per_octave=36, norm=None, fmin=librosa.note_to_hz("C2"), n_octaves=5)
        tot = tot + (0.4 if "Bass" in p.name else 1.0) * c
    tot = tot[:, int(SR / hop):]
    rows = []
    for k, bt in enumerate(beats):
        end = beats[k + 1] if k + 1 < len(beats) else bt + Z["ring_s"]
        i0, i1 = int((bt - a) * SR / hop), int((end - a) * SR / hop)
        w = np.exp(-np.arange(i1 - i0) * hop / SR / 0.45)  # a bell dies away
        m = (tot[:, i0:i1] * w).sum(1) / w.sum()
        m = m / m.max()
        rows.append({NAMES[q]: round(float(m[q] - 0.7 * max(m[(q - 1) % 12], m[(q + 1) % 12])), 2) for q in range(12)})
    return rows


def main():
    stem, sr = sf.read(str(ROOT / B["stem"]), dtype="float64", always_2d=True)
    assert sr == SR
    song, _ = sf.read(str(ROOT / EDL["take"]), dtype="float64", always_2d=True)
    mix = song.copy()
    lvl = lambda z: round(float(10 * np.log10((z ** 2).mean() + 1e-20)), 1)  # noqa: E731
    rep, alone, smp = [], None, None
    for c in EDL["bells"]:
        if c.get("in_take"):  # the take's own bells: nothing added
            continue
        g = 10 ** (c["gain_db"] / 20)
        told = None
        if c.get("notes"):
            smp = smp or samples(stem)
            y, i, told = play(smp, c["notes"], c["beats_s"])
        else:
            y, i = on_beats(stem, c["beats_s"])
        if alone is None:
            alone = y
        y = y[:max(0, len(mix) - i)] * g
        mix[i:i + len(y)] += y
        w = slice(int(c["song_s"] * SR), int((c["song_s"] + 0.5) * SR))
        rep.append({"id": c["id"], "song_s": c["song_s"], "gain_db": c["gain_db"], "beats_s": c["beats_s"],
                    "bell_db_first_0.5s": lvl(y[int(0.03 * SR):][:SR // 2]), "song_db_there": lvl(song[w]),
                    "added_from_s": round(i / SR, 3), "added_dur_s": round(len(y) / SR, 3)})
        if told:
            f_ = fit(c["beats_s"])
            for t_, row in zip(told, f_):
                t_["fit"] = row[t_["note"][:-1]]
                t_["best"] = " ".join(f"{k_}{v_:+.2f}" for k_, v_ in sorted(row.items(), key=lambda kv: -kv[1])[:5])
            rep[-1]["notes"] = told
    sf.write(str(ROOT / "audio/sfx/bell_chime.wav"), alone, SR, subtype="PCM_24")
    peak = float(np.abs(mix).max())
    assert peak < 1.0, peak
    sf.write(str(ROOT / "audio/mix/chapter-one-premix.wav"), mix, SR, subtype="PCM_24")
    out = {"bell": {"dur_s": round(len(alone) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(alone).max())), 1)},
           "placed": rep, "premix_peak_dbfs": round(20 * np.log10(peak), 2)}
    if smp:
        out["sampler"] = [{k_: v_ for k_, v_ in q.items() if k_ != "audio"} | {"dur_s": round(len(q["audio"]) / SR, 2)} for q in smp]
    json.dump(out, open(ROOT / "timing/premix.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
