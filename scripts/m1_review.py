"""M1 review: a slate video of the edit -> review/m1_slate_<master>.mp4 (960x540, 24 fps), and SRTs of the lyrics.

Black frames with, for every shot, its number, type, section, edit and song time and the brief's description; the
line being sung at the bottom; a mark when an added sound or a chime starts; and a banner over the passages where
the post-filter fails (timing/failure_map.json). For checking the cuts, the added sounds and the
lyrics as sung against the audio before any picture exists (brief, M1 gate). Colours by type: W world, O outside,
K code, R capture. Also writes edit/captions_draft.srt (the lyrics in edit time) for the same check.
Usage: .venv/bin/python -I scripts/m1_review.py [nofallback|fallback|premix]      (CPU, about a minute)
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = json.load(open(ROOT / "timing/map.json"))
COL = {"W": "&H0050B4FF&", "O": "&H00C8C8C8&", "K": "&H0078E678&", "R": "&H00FF78C8&"}  # ASS is BGR
NAME = {"W": "WORLD (Blender, painted)", "O": "OUTSIDE (Blender, plain)", "K": "CODE (Remotion)", "R": "CAPTURE (Suno page)"}


def ts(t, sep="."):
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    if sep == ".":
        return f"{h}:{m:02d}:{s:05.2f}"
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else json.load(open(ROOT / "config/edl.json"))["default_master"]
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 960", "PlayResY: 540", "WrapStyle: 2", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
           "MarginR, MarginV, Encoding",
           "Style: Head,DejaVu Sans,30,&H00FFFFFF,&H0,&H0,&H0,1,0,0,0,100,100,0,0,1,0,0,7,40,40,30,1",
           "Style: Body,DejaVu Sans,22,&H00DDDDDD,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,7,40,40,110,1",
           "Style: Meta,DejaVu Sans Mono,16,&H00999999,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,9,40,40,34,1",
           "Style: Lyric,DejaVu Sans,28,&H0080FFFF,&H0,&H0,&H0,0,1,0,0,100,100,0,0,1,0,0,2,40,40,70,1",
           "Style: Fx,DejaVu Sans Mono,18,&H006060FF,&H0,&H0,&H0,1,0,0,0,100,100,0,0,1,0,0,1,40,40,24,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for s in MAP["shots"]:
        a, b = ts(s["start"]), ts(s["end"])
        song = "" if s["song_start"] is None else f"  song {s['song_start']:.2f}"
        ass.append(f"Dialogue: 0,{a},{b},Head,,0,0,0,,{{\\c{COL[s['type']]}}}{s['id']}  {{\\fs18}}{NAME[s['type']]} · "
                   f"{s['section']}")
        ass.append(f"Dialogue: 0,{a},{b},Meta,,0,0,0,,{s['start']:.2f}–{s['end']:.2f} ({s['dur']:.2f} s){song}")
        body = "\\N".join(textwrap.wrap(s["shot"], 62)) + "\\N\\N{\\fs16\\c&H00888888&}cut on: " + s["cut_on"]
        ass.append(f"Dialogue: 0,{a},{b},Body,,0,0,0,,{body}")
    srt = []
    for i, l in enumerate(MAP["lines"], 1):
        who = {"author": "", "founder": "FOUNDER: ", "engineers": "ENGINEERS: ", "everyone": "ALL: "}[l["part"]]
        end = max(l["end"], l["start"] + 0.8)
        ass.append(f"Dialogue: 1,{ts(l['start'])},{ts(end)},Lyric,,0,0,0,,{who}{l['text']}")
        srt += [str(i), f"{ts(l['start'], ',')} --> {ts(end, ',')}", who + l["text"], ""]
    for s in MAP["sounds"]:
        ass.append(f"Dialogue: 2,{ts(s['edit_start'])},{ts(s['edit_start'] + min(max(s['dur'], 0.8), 2.0))},Fx,,0,0,0,,"
                   f"♪ {s['id']}")
    for b in MAP["bells"]:
        ass.append(f"Dialogue: 2,{ts(b['s'])},{ts(b['s'] + 2.5)},Fx,,0,0,0,,♪ {b['id']} "
                   f"({'the take\'s own bells' if b['in_take'] else 'the bell, added'})")
    fm = ROOT / "timing/failure_map.json"
    if fm.exists():
        for r in json.load(open(fm))["regions"]:
            ass.append(f"Dialogue: 3,{ts(r['edit_s'][0])},{ts(r['edit_s'][1])},Fx,,0,0,56,,{{\\c&H0030A0FF&}}{r['id']}: "
                       f"post-filter failing here ({r['relative_db']} dB under the music"
                       + ("; passed through in this master)" if name == "fallback" else ")"))
    (ROOT / "review").mkdir(exist_ok=True)
    p = ROOT / "review/m1_slate.ass"
    p.write_text("\n".join(ass) + "\n", encoding="utf-8")
    (ROOT / "edit/captions_draft.srt").write_text("\n".join(srt), encoding="utf-8")
    out = ROOT / f"review/m1_slate_{name}.mp4"
    subprocess.run(["nice", "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"color=c=0x101014:s=960x540:r=24:d={MAP['duration']}", "-i",
                    str(ROOT / f"edit/audio/chapter-one-edit-{name}.wav"), "-vf", "ass=review/m1_slate.ass",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-threads", "4",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", str(out)], check=True, cwd=ROOT)
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
