"""M1 timing: force-align lyrics/as_sung.txt, line by line, on the vocal stems -> timing/words.json (song time).

Every line has an alignment window in config/timing.json (read off the WhisperX passes). Each line is aligned alone
(WhisperX wav2vec2) on its stem: the lead stem, or the backing stem for the choir's answers ("e~| "). Word starts in
silence move to the stem's first onset, and ends before a pause to where the voice drops (refine), as in Sugar Push and
Sitting On It (scripts/timing_map.py there; same author, MIT). The lyrics are a draft until the human's listen.
Usage: NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python -I scripts/align_lyrics.py      (GPU, a few seconds)
"""
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
import whisperx

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/timing.json"))
STEMS = {k: str(ROOT / v) for k, v in CFG["stems"].items()}
PARTS = {"a": "author", "f": "founder", "e": "engineers", "x": "everyone"}


def sung_text(line):
    s = line.replace("—", " ").replace("...", " ").replace(":", " ").replace(";", " ")
    return " ".join(s.split())


def parse_lyrics():
    sections = []
    for raw in (ROOT / "lyrics/as_sung.txt").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"\[(.+?)\]$", line)
        if m:
            sections.append({"name": m.group(1), "lines": []})
            continue
        m = re.match(r"([afex])(~?)\| (.+)$", line)
        assert m, line
        sections[-1]["lines"].append({"text": m.group(3), "sung": sung_text(m.group(3)), "part": PARTS[m.group(1)],
                                      "stem": "backing" if m.group(2) else "lead"})
    return sections


def level_db(path, frame_s):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    hop = int(sr * frame_s)
    n = len(x) // hop
    return 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-12)


def refine(lines, stem, frame_s=0.02, below_median_db=10.0, gap_s=0.25):
    db = level_db(STEMS[stem], frame_s)
    thr = np.median(db[db > -50]) - below_median_db
    loud = db >= thr
    words = [w for line in lines if line["stem"] == stem for w in line["words"]]
    f = lambda t: int(round(t / frame_s))  # noqa: E731
    for i, w in enumerate(words):
        a, b = f(w["start"]), f(w["end"])
        if not loud[a:a + 3].all():
            onset = next((k for k in range(a, b) if loud[k:k + 3].all()), None)
            if onset is not None:
                w["start_aligner"], w["start"] = w["start"], round(onset * frame_s, 3)
        nxt = words[i + 1]["start"] if i + 1 < len(words) else len(db) * frame_s
        if nxt - w["end"] >= gap_s or (w["end"] - w["start"] > 1.5 and nxt - w["end"] < 0.05):
            k = f(w["start"] + 0.1)
            while k < f(nxt) and loud[k:k + 5].any():
                k += 1
            w["end_aligner"], w["end"] = w["end"], round(min(k * frame_s, nxt), 3)
    return round(float(thr), 1)


def main():
    sections = parse_lyrics()
    model, meta = whisperx.load_align_model(language_code="en", device="cuda")
    audio = {k: whisperx.load_audio(v) for k, v in STEMS.items()}
    lines = []
    for s in sections:
        wins = CFG["line_windows"][s["name"]]
        assert len(wins) == len(s["lines"]), (s["name"], len(wins), len(s["lines"]))
        for j, (l, win) in enumerate(zip(s["lines"], wins)):
            out = whisperx.align([{"start": win[0], "end": win[1], "text": l["sung"]}], model, meta, audio[l["stem"]],
                                 "cuda", return_char_alignments=False)["segments"]
            flat = [w for seg in out for w in seg["words"]]
            assert [w["word"] for w in flat] == l["sung"].split(), (l["sung"], flat)
            for i, w in enumerate(flat):
                if "start" not in w:  # no alignable characters: the gap after the previous word, or the window's start
                    t = flat[i - 1]["end"] if i else win[0]
                    w["start"], w["end"], w["score"], w["filled"] = t, t + 0.2, 0.0, True
            l.update({"key": f"{s['name']}|{j}", "section": s["name"], "window": win,
                      "words": [{"w": w["word"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3),
                                 "score": round(float(w.get("score", 0.0)), 3),
                                 **({"filled": True} if w.get("filled") else {})} for w in flat]})
            lines.append(l)
    thr = {stem: refine(lines, stem) for stem in STEMS}
    for l in lines:
        l["start"], l["end"] = l["words"][0]["start"], l["words"][-1]["end"]
    out = {"_doc": "Song time (s). Made by scripts/align_lyrics.py from lyrics/as_sung.txt (a draft until the human's "
                   "listen) and config/timing.json. score = the aligner's confidence per word.",
           "level_thresholds_db": thr,
           "lines": [{k: l[k] for k in ("key", "section", "text", "part", "stem", "window", "start", "end", "words")}
                     for l in lines]}
    (ROOT / "timing/words.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for l in lines:
        low = [w["w"] for w in l["words"] if w["score"] < 0.3]
        print(f"{l['key']:24s} {l['part'][:3]} {l['stem'][:4]} {l['start']:7.2f}-{l['end']:7.2f}  {l['text']}"
              + (f"   LOW: {low}" if low else ""))


if __name__ == "__main__":
    main()
