"""M1 timing: build timing/map.json, the one timing source for the edit, and edit/audio_edl.md.

Two timelines. Song time is the take's (audio/song/chapter-one-suno.wav, 329.96 s; the stems and the post-filtered copy
share it). Edit time is the video's, from the first frame of shot 1; config/edl.json says how the take is laid on it
(8 s of pre-roll, then the whole take, then the run-out groove and the closing bookend). Everything here is in both where it has both, in seconds and in
24 fps frames.

Inputs: timing/words.json (scripts/align_lyrics.py: every sung word), timing/bars.json (scripts/bars.py: the pulse and
the estimated bar lines), config/shots.json (the brief's 87 shots and one insert, each with the anchor where it ends on this take),
config/edl.json (segments and added sounds), timing/sfx.json (lengths of the added sounds).
Cuts are snapped to frames; shots are contiguous. After Sitting On It's and Sugar Push's scripts/timing_map.py (same
author, MIT). CPU, under a second.
Usage: .venv/bin/python -I scripts/timing_map.py
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/timing.json"))
EDL = json.load(open(ROOT / "config/edl.json"))
SHOTS = json.load(open(ROOT / "config/shots.json"))["shots"]
WORDS = json.load(open(ROOT / "timing/words.json"))
BARS = json.load(open(ROOT / "timing/bars.json"))
SFX = json.load(open(ROOT / "timing/sfx.json"))["files"]
FPS = CFG["fps"]
LINES = {l["key"]: l for l in WORDS["lines"]}
BAR_S = np.array([b["s"] for b in BARS["bars"]])
GRID = np.array(sorted({b["s"] for b in BARS["bars"]} | {b["half_s"] for b in BARS["bars"]}))  # bars and half bars


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frame(t):
    return int(round(t * FPS))


def tc(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def song_anchor(a):
    """Song time of an anchor, or None if it isn't a song anchor."""
    if "song_s" in a:
        return float(a["song_s"])
    if "line" in a:
        return LINES[a["line"]]["start"] + a.get("offset_s", 0.0)
    if "word" in a:
        return LINES[a["word"][0]]["words"][a["word"][1]]["start"]
    if "line_end" in a:
        return LINES[a["line_end"]]["end"]
    if "bar_near" in a:
        k = int(np.argmin(np.abs(BAR_S - a["bar_near"])))
        assert abs(BAR_S[k] - a["bar_near"]) < 0.6, a
        return float(BAR_S[k])
    return None


def main():
    master = ROOT / CFG["master"]
    duration = sf.info(str(master)).duration

    # 1. Segments on the edit timeline (the tail's length is known only once the shots are placed).
    segs, t = [], 0.0
    for s in EDL["segments"]:
        r = {"id": s["id"], "type": s["type"], "edit_start": round(t, 4), "why": s["why"]}
        if s["type"] == "song":
            a, b = song_anchor(s["from"]), song_anchor(s["to"])
            r.update({"song_from": round(a, 4), "song_to": round(b, 4), "dur": round(b - a, 4),
                      "fade_in_ms": s.get("fade_in_ms", 0), "fade_out_ms": s.get("fade_out_ms", 0)})
        elif "dur_s" in s:
            r["dur"] = s["dur_s"]
        else:
            r["dur"], r["to_end_of_shot"] = None, s["to_end_of_shot"]
        segs.append(r)
        if r["dur"] is not None:
            t += r["dur"]
            r["edit_end"] = round(t, 4)
    seg = {s["id"]: s for s in segs}

    def to_edit(song_t):
        for s in segs:
            if s["type"] == "song" and s["song_from"] - 1e-6 <= song_t <= s["song_to"] + 1e-6:
                return s["edit_start"] + song_t - s["song_from"]
        raise SystemExit(f"song time {song_t} is not in the edit")

    def to_song(edit_t):
        for s in segs:
            if s["type"] == "song" and s["edit_start"] - 1e-6 <= edit_t <= s["edit_end"] + 1e-6:
                return s["song_from"] + edit_t - s["edit_start"]
        return None

    # 2. Shots: each ends at its cut; cuts snap to frames.
    shots, prev = [], 0
    for sh in SHOTS:
        c = sh["cut"]
        st = song_anchor(c)
        if st is not None:
            end = to_edit(st)
        elif "segment_start" in c:
            end = seg[c["segment_start"]]["edit_start"]
        elif "segment_end" in c:
            end = seg[c["segment_end"]]["edit_end"]
        else:
            end = prev / FPS + c["dur_s"]
        f1 = frame(end)
        assert f1 > prev, (sh["id"], prev, f1)
        a, b = prev / FPS, f1 / FPS
        shots.append({"id": sh["id"], "section": sh["section"], "type": sh["type"], "start_frame": prev,
                      "end_frame": f1, "frames": f1 - prev, "start": round(a, 4), "end": round(b, 4),
                      "dur": round(b - a, 4), "song_start": None if to_song(a) is None else round(to_song(a), 3),
                      "song_end": None if to_song(b) is None else round(to_song(b), 3),
                      "brief_time": sh["brief_time"], "cut_on": sh["cut_on"], "cut": c, "shot": sh["shot"]})
        prev = f1
    by_id = {s["id"]: s for s in shots}
    total = shots[-1]["end"]
    for sh in shots:  # brief_time is empty on inserts
        sh["insert"] = not sh["brief_time"]
    tail = seg["tail"]
    tail["dur"] = round(total - tail["edit_start"], 4)
    tail["edit_end"] = total

    # 3. Added sounds.
    def at(a):
        if "shot" in a:
            return by_id[a["shot"]]["start"] + a.get("offset_s", 0.0)
        if "beat_after_shot" in a:  # the first bar or half-bar line at or after the stamp shot's first frame
            s = by_id[a["beat_after_shot"]]
            g = GRID[GRID >= s["song_start"] - 0.02]
            return to_edit(float(g[0]))
        if a.get("end"):
            return total
        return to_edit(song_anchor(a))

    sounds = []
    for s in EDL["sounds"]:
        t0 = at(s["at"])
        if "until" in s:
            dur = at(s["until"]) - t0
        elif "dur_s" in s:
            dur = s["dur_s"]
        elif "song_s" in s:
            dur = s["song_s"][1] - s["song_s"][0]
        else:
            dur = SFX[s["file"]]["dur_s"]
        shot = next(x["id"] for x in shots if x["start"] - 1e-6 <= t0 < x["end"])
        r = {"id": s["id"], "source": s.get("file") or s["stem"], "edit_start": round(t0, 4), "dur": round(dur, 4),
             "frame": frame(t0), "in_shot": shot, "gain_db": s.get("gain_db", 0)}
        for k in ("song_s", "fade_in_s", "fade_out_s", "fade_out_ms", "why"):
            if k in s:
                r[k] = s[k]
        if to_song(t0) is not None:
            r["song_time"] = round(to_song(t0), 3)
        sounds.append(r)

    # 4. Lyrics, sections and the grid in edit time.
    lines = []
    for l in WORDS["lines"]:
        off, placed = to_edit(l["start"]) - l["start"], "song"
        lines.append({"key": l["key"], "section": l["section"], "text": l["text"], "part": l["part"], "stem": l["stem"],
                      "placed": placed, "song_start": l["start"], "song_end": l["end"],
                      "start": round(l["start"] + off, 3), "end": round(l["end"] + off, 3),
                      "start_frame": frame(l["start"] + off), "end_frame": frame(l["end"] + off),
                      "words": [{"w": w["w"], "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3),
                                 "frame": frame(w["start"] + off), "score": w["score"]} for w in l["words"]]})
    in_edit = lambda s: any(x["type"] == "song" and x["song_from"] <= s <= x["song_to"] for x in segs)  # noqa: E731
    bells = [{"id": c["id"], "song_s": c["song_s"], "s": round(to_edit(c["song_s"]), 3), "frame": frame(to_edit(c["song_s"])),
              "in_shot": c["shot"], "in_take": bool(c.get("in_take")), "gain_db": c["gain_db"], "why": c["why"]}
             for c in EDL["bells"]]
    bars = [{"song_s": b["s"], "s": round(to_edit(b["s"]), 3), "frame": frame(to_edit(b["s"])), "passage": b["passage"]}
            for b in BARS["bars"] if in_edit(b["s"])]
    pulses = json.load(open(ROOT / CFG["beats"]["from"]))["beat_track_rhythm_stems"]["beats_s"]
    sections, names = [], []
    for s in shots:
        if s["section"] not in names:
            names.append(s["section"])
            sections.append({"name": s["section"], "start": s["start"], "start_frame": s["start_frame"],
                             "first_shot": s["id"]})
        sections[-1].update({"end": s["end"], "end_frame": s["end_frame"], "last_shot": s["id"]})

    out = {
        "_doc": "Edit time = the video's timeline (s, and frames at 24 fps) unless a key says song. Made by "
                "scripts/timing_map.py; see its docstring for the inputs. The lyrics are a draft until the human's "
                "listen and the bar lines are estimates (timing/bars.json): the M1 gate checks both.",
        "master": {"path": CFG["master"], "sha256": sha256(master), "duration": round(duration, 3)},
        "fps": FPS, "duration": total, "frames": shots[-1]["end_frame"],
        "segments": segs, "dropped": EDL["dropped"], "sections": sections, "shots": shots, "sounds": sounds,
        "bells": bells, "lines": lines,
        "grid": {"_doc": BARS["_doc"], "pulse_median_s": BARS["pulse_median_s"], "passages": BARS["passages"],
                 "bars": bars, "pulses_edit_s": [round(to_edit(p), 3) for p in pulses if in_edit(p)]},
    }
    (ROOT / "timing/map.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    # 5. The edit list, for reading.
    md = ["# Audio edit list", "",
          "Generated by `scripts/timing_map.py` from `config/edl.json`, `config/shots.json` and the timing files; edit",
          "those, not this. Song time is the take's (329.96 s); edit time is the video's. 24 fps. The master is never",
          f"time-stretched. The edit runs **{tc(total)}** ({shots[-1]['end_frame']} frames); the brief planned 7:45 on a",
          "7:00 song, and the take is 5:30.", "",
          f"Music master: `{EDL['masters'][EDL['default_master']]}` (the take with its bell as the chime, post-filtered).", "",
          "## Segments", "", "| Segment | Edit time | Song time | Length (s) | Fades | Why |", "| --- | --- | --- | --- | --- | --- |"]
    for s in segs:
        st = f"{s['song_from']:.2f}–{s['song_to']:.2f}" if s["type"] == "song" else "—"
        fd = ", ".join(f"{k.split('_')[1]} {s[k]} ms" for k in ("fade_in_ms", "fade_out_ms") if s.get(k)) or "—"
        md.append(f"| `{s['id']}` | {tc(s['edit_start'])}–{tc(s['edit_end'])} | {st} | {s['dur']:.2f} | {fd} | {s['why']} |")
    md += ["", "## The chime", "",
           "The take's own tubular bells: the three notes of the run before \"Chapter One.\" (24.5-28.4 s), from the",
           "percussion stem (A, G and the ringing D), laid onto the take before the post-filter, each note on a pulse (`scripts/premix.py`).", "",
           "| Chime | Song time | Edit time | Frame | In shot | Gain (dB) | Note |", "| --- | --- | --- | --- | --- | --- | --- |"]
    md += [f"| `{b['id']}` | {b['song_s']:.2f} | {tc(b['s'])} | {b['frame']} | {b['in_shot']} | "
           f"{'in the take' if b['in_take'] else b['gain_db']} | {b['why']} |" for b in bells]
    md += ["", "## Added sounds", "",
           "Made in code (`scripts/sfx_synth.py`; the browsing, the stamp and the page turn by `scripts/sfx_broadband.py`, picked by the human: human interventions 59); added after the post-filter.", "",
           "| Sound | Source | Edit time | Frame | Length (s) | In shot | Song time | Note |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in sounds:
        md.append(f"| `{s['id']}` | {s['source']} | {tc(s['edit_start'])} | {s['frame']} | {s['dur']:.2f} | {s['in_shot']} | "
                  f"{s.get('song_time', '—')} | {s.get('why', '')} |")
    md += ["", "## Shots", "", "Each shot ends at its cut. Brief time is the brief's target on the planned 7:00 song.", "",
           "| Shot | Type | Edit time | Frames | Length (s) | Song time | Brief time | Cut on (brief) | Note |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in shots:
        so = "—" if s["song_start"] is None and s["song_end"] is None else \
            f"{'' if s['song_start'] is None else format(s['song_start'], '.2f')}–{'' if s['song_end'] is None else format(s['song_end'], '.2f')}"
        md.append(f"| {s['id']} | {s['type']} | {tc(s['start'])}–{tc(s['end'])} | {s['start_frame']}–{s['end_frame']} | "
                  f"{s['dur']:.2f} | {so} | {s['brief_time']} | {s['cut_on']} | {s['cut'].get('note', '')} |")
    (ROOT / "edit").mkdir(exist_ok=True)
    (ROOT / "edit/audio_edl.md").write_text("\n".join(md) + "\n")

    print(f"edit {tc(total)} ({shots[-1]['end_frame']} frames), {len(shots)} shots, {len(sounds)} sounds, {len(lines)} lines")
    for s in sections:
        print(f"  {s['name']:30s} {tc(s['start'])}-{tc(s['end'])}  shots {s['first_shot']}-{s['last_shot']}")
    short = [(s["id"], s["dur"]) for s in shots if s["dur"] < 2.0]
    print("  shots under 2 s:", short)
    def brief_len(b):
        a, c = [int(x.split(":")[0]) * 60 + int(x.split(":")[1]) for x in b.split("–")]
        return c - a
    print("  under half the brief's length:", [(s["id"], s["dur"], brief_len(s["brief_time"])) for s in shots
                                                if s["brief_time"] and s["dur"] < 0.5 * brief_len(s["brief_time"])])


if __name__ == "__main__":
    main()
