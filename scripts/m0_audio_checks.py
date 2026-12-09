"""M0 audio checks on the imported Chapter One audio (CPU only, light).

1. Formats and lengths of Suno's song and its 12 Suno Studio stems.
2. Where each stem sounds (10 ms RMS spans above -50 dBFS, gaps under 0.4 s merged).
3. Whether the stems are the song: the sample-level sum of the 12 stems against the song (residual level overall and
   per 5 s window).
4. Silences in the song (below -60 dBFS for 0.3 s or more) and the song's first and last sound.
5. Tempo over time: librosa's onset envelope on the song and on the rhythm stems (drums, percussion, bass),
   a tempo estimate per 8 s window (hop 4 s) from the autocorrelation tempogram, and librosa's beat tracker over the
   whole song. The suite was asked to change tempo and meter by movement, so the tempo is measured, not assumed.
6. The post-filtered copy against Suno's export: same length, best lag, and the level of the difference.

From Sitting On It's scripts/m0_audio_checks.py (after Press Create's; same author, MIT), for this song's stems.
Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/m0_audio_checks.py [--out timing/m0_audio_checks.json]
"""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
HOP = 480  # 10 ms
SONG = ROOT / "audio/song/chapter-one-suno.wav"
STEMS = sorted((ROOT / "audio/stems/suno").glob("*.wav"), key=lambda p: int(p.name.split()[0]))


def load(p, mono=True):
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    assert sr == SR, (p, sr)
    return x.mean(1) if mono else x


def rms_db(x):
    n = len(x) // HOP
    return 20 * np.log10(np.sqrt((x[: n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-12)


def spans(mask, min_gap=0.4, min_len=0.0):
    on = np.r_[False, mask, False]
    d = np.diff(on.astype(int))
    starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
    merged = []
    for s, e in zip(starts, ends):
        if merged and (s - merged[-1][1]) * HOP / SR < min_gap:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return [(s, e) for s, e in merged if (e - s) * HOP / SR >= min_len]


def activity(x, thr_db=-50.0):
    r = rms_db(x)
    return [[round(s * HOP / SR, 2), round(e * HOP / SR, 2), round(float(r[s:e].max()), 1)]
            for s, e in spans(r > thr_db)]


def peak_db(x):
    return round(float(20 * np.log10(np.abs(x).max() + 1e-12)), 2)


def tempo_curve(y, sr, win=8.0, hop_s=4.0):
    """Tempo per window from the autocorrelation tempogram of the onset envelope, with librosa's prior off (a flat
    prior), restricted to 60-240 bpm; the strongest lag in each window."""
    hop = 512
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    fps = sr / hop
    out = []
    n_win = int(win * fps)
    for start in np.arange(0, len(env) / fps - win + 1e-6, hop_s):
        seg = env[int(start * fps): int(start * fps) + n_win]
        if seg.std() < 1e-6:
            continue
        ac = librosa.autocorrelate(seg - seg.mean())
        lags = np.arange(len(ac))
        bpm = np.where(lags > 0, 60 * fps / np.maximum(lags, 1), 0)
        ok = (bpm >= 60) & (bpm <= 240)
        k = lags[ok][np.argmax(ac[ok])]
        out.append({"t0": round(float(start), 1), "bpm": round(float(60 * fps / k), 1),
                    "strength": round(float(ac[k] / (ac[0] + 1e-12)), 3)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="timing/m0_audio_checks.json")
    args = ap.parse_args()
    res = {"song": str(SONG.relative_to(ROOT)), "stems": {}}

    song2 = load(SONG, mono=False)
    song = song2.mean(1)
    res["song_len_s"] = round(len(song) / SR, 3)
    res["song_peak_dbfs"] = peak_db(song2)

    # 1-2. stems: length, peak, activity
    total = np.zeros_like(song2)
    for p in STEMS:
        x2 = load(p, mono=False)
        assert x2.shape == song2.shape, (p, x2.shape)
        total += x2
        act = activity(x2.mean(1))
        res["stems"][p.name] = {"len_s": round(len(x2) / SR, 3), "peak_dbfs": peak_db(x2),
                                "active_s": round(sum(e - s for s, e, _ in act), 1), "spans": act}

    # 3. stems against the song
    resid = song2 - total
    def lvl(a):
        return round(float(10 * np.log10((a ** 2).mean() + 1e-20)), 1)
    res["sum_vs_song"] = {"song_db": lvl(song2), "sum_db": lvl(total), "residual_db": lvl(resid),
                          "residual_rel_db": round(lvl(resid) - lvl(song2), 1)}
    w = 5 * SR
    per = []
    for i in range(0, len(song) - w + 1, w):
        a, r = song2[i:i + w], resid[i:i + w]
        if lvl(a) > -60:
            per.append(round(lvl(r) - lvl(a), 1))
    res["sum_vs_song"]["residual_rel_db_per_5s"] = {"min": min(per), "max": max(per), "median": float(np.median(per))}
    # least-squares single gain (does the song = g * sum?)
    g = float((song2 * total).sum() / ((total ** 2).sum() + 1e-20))
    res["sum_vs_song"]["best_gain"] = round(g, 4)
    res["sum_vs_song"]["residual_rel_db_at_best_gain"] = round(lvl(song2 - g * total) - lvl(song2), 1)

    # 4. silences
    r = rms_db(song)
    res["song_silences_below_-60dBFS"] = [[round(s * HOP / SR, 2), round(e * HOP / SR, 2)]
                                          for s, e in spans(r < -60, min_gap=0.05, min_len=0.3)]
    loud = np.where(r > -50)[0]
    res["song_first_sound_s"] = round(loud[0] * HOP / SR, 2)
    res["song_last_sound_s"] = round((loud[-1] + 1) * HOP / SR, 2)

    # 5. tempo
    sr_t = 22050
    y_song = librosa.resample(song, orig_sr=SR, target_sr=sr_t)
    rhythm = sum(load(p) for p in STEMS if p.name.split(" ", 1)[1] in ("Percussion.wav", "Drums.wav", "Bass.wav"))
    y_rh = librosa.resample(rhythm, orig_sr=SR, target_sr=sr_t)
    res["tempo_curve_song"] = tempo_curve(y_song, sr_t)
    res["tempo_curve_rhythm_stems"] = tempo_curve(y_rh, sr_t)
    tempo, beats = librosa.beat.beat_track(y=y_rh, sr=sr_t, hop_length=512, units="time")
    ibi = np.diff(beats)
    res["beat_track_rhythm_stems"] = {"global_bpm": round(float(np.atleast_1d(tempo)[0]), 1), "n_beats": int(len(beats)),
                                      "beats_s": [round(float(b), 3) for b in beats],
                                      "local_bpm_per_8_beats": [[round(float(beats[i]), 1),
                                                                 round(float(60 / np.median(ibi[i:i + 8])), 1)]
                                                                for i in range(0, len(ibi) - 7, 8)]}

    # 6. the post-filtered copy
    pf = ROOT / "audio/song/chapter-one-deslopped-nofallback.wav"
    if pf.exists():
        d2 = load(pf, mono=False)
        d = d2.mean(1)
        seg = slice(60 * SR, 90 * SR)
        from scipy.signal import correlate
        c = correlate(d[seg], song[seg], mode="full", method="fft")
        lag = int(np.argmax(c) - (seg.stop - seg.start - 1))
        n = min(len(d2), len(song2))
        res["postfilter_vs_song"] = {"file": str(pf.relative_to(ROOT)), "len_s": round(len(d2) / SR, 3), "lag_samples": lag,
                                     "peak_dbfs": peak_db(d2), "level_db": lvl(d2), "song_level_db": lvl(song2),
                                     "difference_rel_db": round(lvl(d2[:n] - song2[:n]) - lvl(song2), 1)}

    out = ROOT / args.out
    out.parent.mkdir(exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("stems", "beat_track_rhythm_stems", "tempo_curve_song",
                                                               "tempo_curve_rhythm_stems")}, indent=1))
    for k, v in res["stems"].items():
        print(f"{k:22s} peak {v['peak_dbfs']:6.1f}  active {v['active_s']:6.1f} s  first {v['spans'][0][:2] if v['spans'] else '-'}"
              f"  last {v['spans'][-1][:2] if v['spans'] else '-'}  ({len(v['spans'])} spans)")
    print("tempo (song):", [(c["t0"], c["bpm"]) for c in res["tempo_curve_song"]])
    print("tempo (rhythm):", [(c["t0"], c["bpm"]) for c in res["tempo_curve_rhythm_stems"]])
    print("beat track:", res["beat_track_rhythm_stems"]["global_bpm"], res["beat_track_rhythm_stems"]["local_bpm_per_8_beats"])


if __name__ == "__main__":
    main()
