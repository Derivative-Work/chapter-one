"""M6: the SRT of the lines as sung (confirmed: human interventions 5), on the edit's clock (timing/map.json 'lines':
edit time = song time + 8 s). Every sung line is in it, also where the picture carries its own words (the chant, the
margins) and the burned-in pad is off. A cue runs from the line's first word to the next line's, as the pad's page
does, where the next line follows within config/look.json captions.passage_gap_f; otherwise to the line's end plus
captions.hold_f, and never less than 0.7 s unless the next line cuts it.
Usage: .venv/bin/python -I scripts/srt.py [out]   (default subtitles/chapter-one.en.srt)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = json.load(open(ROOT / "timing/map.json"))
C = json.load(open(ROOT / "config/look.json"))["captions"]
FPS = TM["fps"]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "subtitles/chapter-one.en.srt"
out.parent.mkdir(parents=True, exist_ok=True)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


lines = sorted(TM["lines"], key=lambda l: l["start"])
cues = []
for i, l in enumerate(lines):
    nxt = lines[i + 1] if i + 1 < len(lines) else None
    end = max(l["end"] + C["hold_f"] / FPS, l["start"] + 0.7)
    if nxt and (nxt["start"] - l["end"] <= C["passage_gap_f"] / FPS or nxt["start"] < end):
        end = nxt["start"]
    cues.append((l["start"], end, l["text"]))
out.write_text("".join(f"{k}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n" for k, (a, b, t) in enumerate(cues, 1)))
short = min(b - a for a, b, _ in cues)
print(f"{out.relative_to(ROOT)}: {len(cues)} cues, {stamp(cues[0][0])} to {stamp(cues[-1][1])}; the shortest {short:.2f} s; the edit is {TM['duration']} s")
