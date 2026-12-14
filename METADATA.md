# Upload metadata

YouTube metadata for the main video and the four vertical Shorts, ready to paste at upload. Written by
`scripts/metadata.py rc3` from `config/liner.json`, `config/stamps.json`, `config/shorts.json` and `timing/map.json`:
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
- **Make the repository public.** The description links https://github.com/Derivative-Work/chapter-one, which is private.
- **The main video is uploaded and scheduled** (human interventions 72): https://www.youtube.com/watch?v=sgghTE6Lx50. The link is in `README.md`
  ("Watch it on YouTube"), `docs/release_notes.md` ("Watch") and each Short's description below. The release v1.0
  is published once the repository is public (`docs/plan.md`, Release).
- **Intervention count:** 74 when this file was written (`grep -c '^## ' log/human_interventions.md`); run the
  script again before upload.
- **Altered content:** the description's first line, the sleeve's sticker and the Shorts' foot line say
  "AI-generated satire"; set YouTube's altered-content label as below.

---

## Main video (16:9, 1920×1080, 24 fps)

**File:** `renders/final/chapter-one_1080p_rc3.mp4` (6:51.0). Captions: `subtitles/chapter-one.en.srt`.
Thumbnail: `renders/final/chapter-one_thumbnail.jpg` (shot 47 rendered again for the thumbnail:
the slide with the struck title and its line, the Founder beside it; human interventions 71; never a frame of the Suno
page).

### Title

| # | Title | Characters | Why it's true |
| --- | --- | --- | --- |
| 1 (recommended) | `Chapter One (The Torment Nexus Suite)` | 37 | The video's own title. |
| 2 | `Chapter One (The Torment Nexus Suite): the Prog-Rock Album That Never Gets to Chapter Two` | 89 | The sleeve lists five chapters; Side Two reads "not pressed". |
| 3 | `They Read the First Chapter and Stopped: Chapter One (The Torment Nexus Suite)` | 78 | The premise, in the brief's words. |
| 4 | `Chapter One (The Torment Nexus Suite) | AI-Generated Prog-Rock Satire` | 69 | What it is. |

No title names a company, a real book or a real band, and none says a company did harm: the card's tiers are "named
it", "cited it (disputed)" and "handed it out".

### Description

```
AI-generated satire. Not investment advice.

A 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's tweet of November 8, 2021. The sleeve lists five chapters and the band only ever plays Chapter One: the founders didn't skip the book. They read the first chapter, where the wonders are, and stopped.

The video is a library's copy of the LP. Every stamp on its due-date card is a documented date, and the record says where it came from in its run-out groove: Suno generated this track. Two things its prompt asked for, odd time signatures and a key change up a step, are not in this take.

WHO HAS A STAKE
Lyrics drafted by Claude, a model made by Anthropic, which Claude left off the due-date card. Anthropic's CEO titled his 2024 essay "Machines of Loving Grace" after a Brautigan poem read both as utopian and as ironic. The creator worked at Microsoft from 2014 to 2017. Microsoft named Cortana after Halo's AI, and Halo 5 (2015) made her the villain. Microsoft is a major investor in OpenAI, and its Copilot has offered Suno.
Review: read for facts and bias by ChatGPT (OpenAI), Gemini (Google) and Copilot (Microsoft), December 13, 2026. Their makers have stakes too: OpenAI is on the card, Microsoft invests in OpenAI and Google in Anthropic. Not a certification.
The video was made by Claude Code. The creator made the Suno generation, picked the takes, gave notes at every milestone and ran the audits; all 74 interventions are logged, with every prompt:
https://github.com/Derivative-Work/chapter-one

CHAPTERS
0:00 The library's copy; Overture
0:47 Chapter One
1:29 The Founders' Oath
2:12 Turn the Page
2:50 Launch
3:45 The Margins
4:30 Grand Reprise
5:15 Outro: the run-out groove
6:02 Returned, and the liner notes

THE DUE-DATE CARD
• PALANTIR · 2003 · NAMED IT: Palantir (2003), named after Tolkien's seeing stones. Its CEO calls the stones tools for good; a co-founder who no longer speaks for the company says the name was chosen as a warning.
• EREBOR · 2026 · NAMED IT: Erebor, a bank named after the mountain in The Hobbit. It received its national charter in February 2026.
• META · 2021 · NAMED IT: Facebook renamed itself Meta in October 2021 around the "metaverse," a term coined in Snow Crash (1992). Zuckerberg's letter gives the Greek for "beyond"; Stephenson says he had no involvement.
• "HER" · 2024 · CITED IT (DISPUTED): OpenAI's CEO posted "her" on May 13, 2024, the day GPT-4o launched. Johansson says she had declined to voice ChatGPT and that the Sky voice was "eerily similar" to hers; OpenAI says Sky was another actor, cast before any outreach, and withdrew the voice.
• OCULUS · 2016 · HANDED IT OUT: In 2016, new employees of Oculus, then owned by Facebook, were reported to be given Ready Player One, a dystopian novel.
• The record itself: Suno generated this track. Its name means "listen" in Hindi. An artists'-rights blog, The Trichordist, has compared Suno to the versificator, the machine in Nineteen Eighty-Four that writes the proles' songs, and says the comparison has limits.
• Suno's CEO: in January 2025 he said "It's not really enjoyable to make music now." In 2026 he told Billboard: "I really wish I had chosen different words."

THE OTHER SIDE
Noah Smith argues there are few real cases of founders mistaking a warning for a roadmap. Charles Stross argues the trouble lies deeper: in the ideology of the science fiction they grew up on, absorbed without noticing.

SOURCES
The meme: https://quoteinvestigator.com/?p=447502
Every claim above, with its link (20 sources): https://github.com/Derivative-Work/chapter-one/blob/main/docs/sources.md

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
```

The description is 4,356 characters (YouTube's limit is 5,000). If an edit pushes it over, shorten THE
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
| End screen | Over the series' card, the last 5 s (from 6:46.0). |
| Comments | Open. |
| Visibility | Unlisted for a check pass, then public. |

---

## Vertical Shorts (9:16, 1080×1920)

Four, each one unbroken stretch of the edit with its own sound (decisions 55). None shows the Suno page or the etching.
Each carries "AI-generated satire. Not investment advice." in its foot line. Each description links the main video.

### 1. "turn" (Turn the Page: shots 35 to 41, edit 2:16.5 to 2:49.8)

**File:** `renders/final/chapter-one_short_turn_rc3.mp4`. The due-date card's rows lie under the picture, with real names as plain typed text; the marker runs over the story named in a row, not over the company.

Title: `Turn the Page | Chapter One (The Torment Nexus Suite)` (53 characters)

```
AI-generated satire. Not investment advice.

"But turn the page: the stone looks back" From Chapter One (The Torment Nexus Suite), a 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The band only ever plays Chapter One.

Full video, sources and who has a stake: https://www.youtube.com/watch?v=sgghTE6Lx50
Lyrics drafted by Claude (Anthropic); music generated by Suno; made by Claude Code. Every prompt and human intervention is logged: https://github.com/Derivative-Work/chapter-one

#Shorts #AIgenerated #satire
```

### 2. "margins" (The Margins: shots 59 to 63, edit 3:57.8 to 4:27.9)

**File:** `renders/final/chapter-one_short_margins_rc3.mp4`.

Title: `The Margins | Chapter One (The Torment Nexus Suite)` (51 characters)

```
AI-generated satire. Not investment advice.

"The monster in my final chapter" From Chapter One (The Torment Nexus Suite), a 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The band only ever plays Chapter One.

Full video, sources and who has a stake: https://www.youtube.com/watch?v=sgghTE6Lx50
Lyrics drafted by Claude (Anthropic); music generated by Suno; made by Claude Code. Every prompt and human intervention is logged: https://github.com/Derivative-Work/chapter-one

#Shorts #AIgenerated #satire
```

### 3. "reprise" (Chapter One: shots 65 to 73, edit 4:29.4 to 4:54.0)

**File:** `renders/final/chapter-one_short_reprise_rc3.mp4`.

Title: `Chapter One | Chapter One (The Torment Nexus Suite)` (51 characters)

```
AI-generated satire. Not investment advice.

"The wonders all come in chapter one!" From Chapter One (The Torment Nexus Suite), a 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The band only ever plays Chapter One.

Full video, sources and who has a stake: https://www.youtube.com/watch?v=sgghTE6Lx50
Lyrics drafted by Claude (Anthropic); music generated by Suno; made by Claude Code. Every prompt and human intervention is logged: https://github.com/Derivative-Work/chapter-one

#Shorts #AIgenerated #satire
```

### 4. "oath" (The Founders' Oath: shots 27 to 32, edit 1:51.2 to 2:08.0)

**File:** `renders/final/chapter-one_short_oath_rc3.mp4`. The due-date card's rows lie under the picture, with real names as plain typed text.

Title: `The Founders' Oath | Chapter One (The Torment Nexus Suite)` (58 characters)

```
AI-generated satire. Not investment advice.

"We'll take the name, we'll take the stone," From Chapter One (The Torment Nexus Suite), a 1970s prog-rock concept album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The band only ever plays Chapter One.

Full video, sources and who has a stake: https://www.youtube.com/watch?v=sgghTE6Lx50
Lyrics drafted by Claude (Anthropic); music generated by Suno; made by Claude Code. Every prompt and human intervention is logged: https://github.com/Derivative-Work/chapter-one

#Shorts #AIgenerated #satire
```
