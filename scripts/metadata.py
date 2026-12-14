"""METADATA.md: the upload notes (title, description, chapters, tags, settings) for the main video and the four
Shorts, written from the files the video is made from, so the description's words are the liner notes' words
(config/liner.json), its chapters the timing map's sections and its links the liner notes' links. The human uploads.

Usage: .venv/bin/python -I scripts/metadata.py [tag]      (tag: the release candidate the files are named with)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "rc3"
LINER = json.loads((ROOT / "config/liner.json").read_text())
SLEEVE = json.loads((ROOT / "config/sleeve.json").read_text())
STAMPS = json.loads((ROOT / "config/stamps.json").read_text())
SHORTS = json.loads((ROOT / "config/shorts.json").read_text())
MAP = json.loads((ROOT / "timing/map.json").read_text())
ROWS = {r["id"]: r for r in LINER["rows"]}
NOTES = {n["label"]: n for n in LINER["notes"]}
SHOT = {str(s["id"]): s for s in MAP["shots"]}
REPO = "https://github.com/Derivative-Work/chapter-one"
VIDEO = "https://www.youtube.com/watch?v=sgghTE6Lx50"  # the main video on YouTube, from the human (human interventions 72)
N_HUMAN = sum(1 for ln in (ROOT / "log/human_interventions.md").read_text().splitlines() if ln.startswith("## "))


def at(t):
    t = int(t + 0.999)  # a chapter starts on the first whole second inside it
    return f"{t // 60}:{t % 60:02d}"


def dur(t):
    return f"{int(t) // 60}:{t % 60:04.1f}"


CHAPTER_NAMES = {"Opening bookend and Overture": "The library's copy; Overture", "Chapter One": "Chapter One",
                 "The Founders' Oath": "The Founders' Oath", "Turn the Page": "Turn the Page", "Launch": "Launch",
                 "The Margins": "The Margins", "Grand Reprise": "Grand Reprise",
                 "Outro and the Suno reveal": "Outro: the run-out groove", "Closing bookend": "Returned, and the liner notes"}
chapters = ["0:00 " + CHAPTER_NAMES[MAP["sections"][0]["name"]]] + [f"{at(s['start'])} {CHAPTER_NAMES[s['name']]}" for s in MAP["sections"][1:]]

by_stamp = {s["liner"]: s for s in STAMPS["stamps"] if s.get("liner")}
card = []
for k in SLEEVE["card_print"]["82"]["rows"]:
    st = by_stamp.get(k)
    head = STAMPS["separator"].join(st["text"]) if st else ROWS[k]["image"]
    card.append(f"• {head}: {ROWS[k]['case']}")
suno, lyric = ROWS["suno"], ROWS["lyric"]
ceo = NOTES["Suno's CEO (card 2)"]["text"].replace(" Always show the two together.", "")

# every link with the words it is relied on for -> docs/sources.md (20 links are too many for YouTube's 5,000 characters)
src = ["# Sources", "", "Every link the liner notes rely on, in the order the video cites them, with the words each is relied on for",
       f"(`config/liner.json`; written by `scripts/metadata.py`). What was and was not opened at M7: `log/audits/2026-12-13_m7_triage.md`.", ""]
seen, links = set(), []
for head, r in [(ROWS[k]["image"], ROWS[k]) for k in SLEEVE["card_print"]["82"]["rows"] + SLEEVE["card_print"]["83"]["rows"]] + [(n["label"].replace(" (card 2)", ""), n) for n in LINER["notes"]]:
    src += [f"## {head}", "", r.get("case", r.get("text")), ""]
    for s in r["sources"]:
        src.append(f"- {s['text'].strip()}: <{s['url']}>")
        if s["url"] not in seen:
            seen.add(s["url"])
            links.append(s["url"])
    src.append("")
(ROOT / "docs/sources.md").write_text("\n".join(src))
dis = NOTES["Disclosure"]["text"].replace("AI-generated satire. ", "").split(". ", 1)
anthropic = lyric["case"].split(". ", 2)[2].replace("Its CEO", "Anthropic's CEO")

DESCRIPTION = f"""{SHORTS['foot_note']}

A 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's tweet of November 8, 2021. The sleeve lists five chapters and the band only ever plays Chapter One: the founders didn't skip the book. They read the first chapter, where the wonders are, and stopped.

The video is a library's copy of the LP. Every stamp on its due-date card is a documented date, and the record says where it came from in its run-out groove: {suno['case'].split('. ')[0]}. Two things its prompt asked for, odd time signatures and a key change up a step, are not in this take.

WHO HAS A STAKE
{dis[0]}. {anthropic} {dis[1]}
Review: {NOTES['Review']['text']}
The video was made by Claude Code. The creator made the Suno generation, picked the takes, gave notes at every milestone and ran the audits; all {N_HUMAN} interventions are logged, with every prompt:
{REPO}

CHAPTERS
{chr(10).join(chapters)}

THE DUE-DATE CARD
{chr(10).join(card)}
• {suno['image']}: {suno['case']}
• Suno's CEO: {ceo}

THE OTHER SIDE
{NOTES['The other side']['text']}

SOURCES
The meme: {NOTES['The meme']['sources'][0]['url']}
Every claim above, with its link ({len(links)} sources): {REPO}/blob/main/docs/sources.md

CREDITS
Words: Claude (Anthropic), from a planning chat with the creator
Music: Suno v6, one take, uncut; post-filtered with music-deslop (M6f 10k)
Pictures: FLUX.2 [dev] (Black Forest Labs), projected onto sets built in Blender; one margin drawing moves through LTX-2.3 (Lightricks)
Sounds: made in code · the chime is the take's own tubular bells
Edit, graphics and code: Claude Code with Claude Fable 5.2 (Blender, Remotion)
Type: Courier Prime, Old Standard TT, Uncial Antiqua and Inter (SIL OFL), Special Elite (Apache 2.0)

Video and assets: CC BY-NC-SA 4.0 · Code: MIT
Satire. Not affiliated with or endorsed by any company or author named here.

#AIgenerated #musicvideo #satire
"""

shorts = []
for s in SHORTS["shorts"]:
    a, b = SHOT[str(s["from"])]["start"], SHOT[str(s["to"])]["end"]
    lines = [ln["text"] for ln in MAP["lines"] if a - 0.05 <= ln["start"] < b]
    shorts.append((s, a, b, lines))

title = "Chapter One (The Torment Nexus Suite)"
TITLES = [(title, "The video's own title."),
          (f"{title}: the Prog-Rock Album That Never Gets to Chapter Two", "The sleeve lists five chapters; Side Two reads \"not pressed\"."),
          ("They Read the First Chapter and Stopped: Chapter One (The Torment Nexus Suite)", "The premise, in the brief's words."),
          (f"{title} | AI-Generated Prog-Rock Satire", "What it is.")]

out = f"""# Upload metadata

YouTube metadata for the main video and the four vertical Shorts, ready to paste at upload. Written by
`scripts/metadata.py {TAG}` from `config/liner.json`, `config/stamps.json`, `config/shorts.json` and `timing/map.json`:
run it again after any change to them. The human uploads.

**Before uploading:**
- **The M6 gate is passed** (the full-size picture, the thumbnail, the subtitles, the Shorts: human interventions
  67). The upload files are also staged under their release names in `release/` (`scripts/release.sh`):
  `chapter-one_1080p.mp4`, `chapter-one_short_<id>.mp4`, `chapter-one.en.srt`, `chapter-one_thumbnail.jpg`.
- **The linked sources are read by the human** (2026-12-14, human interventions 74: "it all checks out"), the five
  the agent could not open among them: its fetcher was refused by the World Economic Forum page (Palantir, "tools
  for good"), both Axios pages (Stephenson and Meta, 2021; Suno's name, 2023), NPR's own page (read in a
  republication) and Billboard (the CEO's later remark, cited through RouteNote). `config/liner.json` `verify` lists
  them; `log/audits/2026-12-13_m7_triage.md` has what each is relied on for.
- **Make the repository public.** The description links {REPO}, which is private.
- **The main video is uploaded and scheduled** (human interventions 72): {VIDEO}. The link is in `README.md`
  ("Watch it on YouTube"), `docs/release_notes.md` ("Watch") and each Short's description below. The release v1.0
  is published once the repository is public (`docs/plan.md`, Release).
- **Intervention count:** {N_HUMAN} when this file was written (`grep -c '^## ' log/human_interventions.md`); run the
  script again before upload.
- **Altered content:** the description's first line, the sleeve's sticker and the Shorts' foot line say
  "AI-generated satire"; set YouTube's altered-content label as below.

---

## Main video (16:9, 1920×1080, 24 fps)

**File:** `renders/final/chapter-one_1080p_{TAG}.mp4` ({dur(MAP['duration'])}). Captions: `subtitles/chapter-one.en.srt`.
Thumbnail: `renders/final/chapter-one_thumbnail.jpg` (shot 47 rendered again for the thumbnail:
the slide with the struck title and its line, the Founder beside it; human interventions 71; never a frame of the Suno
page).

### Title

| # | Title | Characters | Why it's true |
| --- | --- | --- | --- |
""" + "\n".join(f"| {i + 1}{' (recommended)' if i == 0 else ''} | `{t}` | {len(t)} | {why} |" for i, (t, why) in enumerate(TITLES)) + f"""

No title names a company, a real book or a real band, and none says a company did harm: the card's tiers are "named
it", "cited it (disputed)" and "handed it out".

### Description

```
{DESCRIPTION}```

The description is {len(DESCRIPTION):,} characters (YouTube's limit is 5,000). If an edit pushes it over, shorten THE
DUE-DATE CARD first: every line of it is on the liner cards in the video.

### Tags

```
Chapter One, Torment Nexus, Don't Create the Torment Nexus, prog rock, progressive rock, concept album, rock opera, gatefold, library card, science fiction, tech satire, AI music video, AI generated, Suno, Claude, satire, music video
```

### Settings

| Setting | Value |
|---|---|
| Category | Music |
| Audience | Not made for kids |
| Altered or synthetic content | **Yes.** The music and the voices are AI-generated (Suno); the pictures are generated (FLUX.2 [dev], one drawing through LTX-2.3) and rendered in Blender. No real person is depicted or voiced. The Suno page in the run-out groove is a real screen capture. |
| Language / caption language | English / English |
| Captions | Upload `subtitles/chapter-one.en.srt` as English subtitles (the lyric as sung). |
| License | Standard YouTube License. YouTube's only Creative Commons option is CC BY, which would drop the NC-SA terms; the description states the licence instead. |
| Chapters | From the description (first at 0:00, each 10 s or longer). |
| End screen | Over the series' card, the last 5 s (from {dur(MAP['duration'] - 5)}). |
| Comments | Open. |
| Visibility | Unlisted for a check pass, then public. |

---

## Vertical Shorts (9:16, 1080×1920)

Four, each one unbroken stretch of the edit with its own sound (decisions 55). None shows the Suno page or the etching.
Each carries "{SHORTS['foot_note']}" in its foot line. Each description links the main video.
"""
for i, (s, a, b, lines) in enumerate(shorts):
    names = ""
    if s.get("card"):
        names = " The due-date card's rows lie under the picture, with real names as plain typed text" + (
            "; the marker runs over the story named in a row, not over the company." if s["card"].get("book") else ".")
    d = f"""{SHORTS['foot_note']}

"{lines[0]}" From {title}, a 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The band only ever plays Chapter One.

Full video, sources and who has a stake: {VIDEO}
Lyrics drafted by Claude (Anthropic); music generated by Suno; made by Claude Code. Every prompt and human intervention is logged: {REPO}

#Shorts #AIgenerated #satire
"""
    out += f"""
### {i + 1}. "{s['id']}" ({s['title']}: shots {s['from']} to {s['to']}, edit {dur(a)} to {dur(b)})

**File:** `renders/final/chapter-one_short_{s['id']}_{TAG}.mp4`.{names}

Title: `{s['title']} | {title}` ({len(s['title']) + 3 + len(title)} characters)

```
{d}```
"""
(ROOT / "METADATA.md").write_text(out)
print(f"METADATA.md: description {len(DESCRIPTION)} characters, {len(chapters)} chapters, {len(links)} links, {len(shorts)} Shorts, {N_HUMAN} interventions")
gaps = [MAP["sections"][i + 1]["start"] - MAP["sections"][i]["start"] for i in range(len(MAP["sections"]) - 1)]
assert min(gaps) >= 10, "a chapter is shorter than 10 s"
assert len(DESCRIPTION) <= 5000, "the description is over YouTube's 5,000 characters"
