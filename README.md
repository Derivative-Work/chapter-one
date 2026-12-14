# Chapter One (The Torment Nexus Suite)

**AI-generated satire.** Finished December 14, 2026. A 1970s prog-rock concept album "based on" *Don't Create the
Torment Nexus*, the novel that exists only in [Alex Blechman's 2021 tweet](https://quoteinvestigator.com/?p=447502).
The sleeve lists five chapters and the band only ever plays Chapter One: the founders didn't skip the book, they read
the first chapter, where the wonders are, and stopped. The video is a library's copy of the LP. Its due-date card is
stamped, line by line, with documented cases of companies that named themselves or their products after things in
dystopian fiction, each with its evidence tier (NAMED IT · CITED IT (DISPUTED) · HANDED IT OUT). Inside the gatefold
is a painted world built in 3D that the camera can enter. The record admits where it came from in its run-out
groove: a screen capture of the Suno page that generated it.

**Conflict of interest:** Claude, Anthropic's model, drafted the lyrics and the brief, picked the cases and made the
video through Claude Code, and Anthropic is one of the companies this genre of criticism is about. It is not on the
due-date card; the liner notes say so and give its own case (its CEO's essay is titled after a Brautigan poem read
both as utopian and as ironic). The creator worked at Microsoft from 2014 to 2017; Microsoft named Cortana after
Halo's AI, is a major investor in OpenAI, and its Copilot has offered Suno. The video was read for facts and bias by
ChatGPT (OpenAI), Gemini (Google) and Copilot (Microsoft), whose makers have stakes too; every finding Claude didn't
take up went to the human. That reading is not a certification.

**Watch it on YouTube:** https://www.youtube.com/watch?v=sgghTE6Lx50

This repository is the production record. Claude Code produces the video. A human approves each milestone, made the
Suno generation and the screen capture of its page, picks the takes and the sounds, and ran the audits in the other
labs' apps. Every human action is logged in the human's words in
[`log/human_interventions.md`](log/human_interventions.md) (75 so far).

**The production log and decisions are written by the agent and are a record of the work, not a statement of fact
about any company or person:** where they discuss a fact, the liner notes and their sources
([`docs/sources.md`](docs/sources.md)) are the reference.

## Where it stands (December 14, 2026)

- **Done:**
  - **M1–M5:** timing, the wrapper and the look, the paintings, the sets and every shot's move, and the animatic.
  - **The finals (M6):** every shot at 1920×1080 and the third candidate of the edit, 6:51.0 at 24 fps, with four
    vertical Shorts, the captions and the thumbnail. The human approved it on Dec 14 (human interventions 67) and
    picked the thumbnail (human interventions 69 to 71).
  - **The audit (M7):** three audits, from ChatGPT, Gemini and Copilot, verbatim in [`log/audits/`](log/audits/)
    with Claude's triage against the sources; the human ruled on the open findings and approved the changed words
    (human interventions 62, 63).
- **The release:** v1.0, built by [`scripts/release.sh`](scripts/release.sh), is a draft on GitHub (production log
  127, 128).
- **The upload:** the video is on YouTube, scheduled by the human (human interventions 72).
- **The sources:** the human read every linked source before the video went live, the five cited pages the
  agent's fetcher was refused by among them (listed in [`METADATA.md`](METADATA.md)): "it all checks out" (human
  interventions 74).
- **Open, the human's:** the Shorts, from `METADATA.md`; making this repository public and publishing the release.

## How it was made

| Stage | What | Tools |
| --- | --- | --- |
| Brief and words | The concept, the lyric, the shot list and the liner notes, drafted in a planning chat ([`docs/planning_chat/`](docs/planning_chat/), [`docs/brief.md`](docs/brief.md)) | Claude; a human |
| Song | One Suno take, "The Torment Nexus Suite: Chapter One" ([`docs/suno/`](docs/suno/)), 5:30, whole and never stretched, with its 12 Suno Studio stems for timing. What the generator changed from the prompt is in [`log/ai_changes.md`](log/ai_changes.md) | Suno v6 |
| Master | The take with three of its own tubular bells added as a chime at two spots, then post-filtered (music-deslop, M6f 10k, without the fallback) | scripts; music-deslop |
| Timing | The lyric aligned to the vocal stem, onsets and beats, every shot, word and sound placed on one map ([`timing/map.json`](timing/map.json)): edit time is song time + 8 s | WhisperX, librosa |
| Paintings | The cover, each set's key frames repainted from a render of the built set, the figures and props, every page and sign blank | FLUX.2 [dev] in ComfyUI, on an NVIDIA GeForce RTX 5090 |
| The painted world | Sets built as real shapes, each key frame's painting projected onto them from its camera and brushed with strokes that follow the painting's lines; figures are flat cards ([`blender/`](blender/)) | Blender 5.2, headless; Brushstroke Tools |
| The mill | One ink drawing moved by a video model (shots 61, 63): the only video-model frames in the video | LTX-2.3 image-to-video in ComfyUI |
| Outside objects | The LP bin, the turntable and the gatefold, rendered plainly; the record's grooves are the master itself, cut as a stereo groove at 33⅓ rpm | Blender (Eevee) |
| Sounds | The browsing, the stamp, the page turn, the book slam, the needle and the crackle, made in code; the human picked the takes | scripts |
| The Suno page | The human's screen recording of the page that generated the take, cropped to the page (shots 78b, 78c): the one element that isn't rendered | a human |
| Graphics and edit | Every word on screen: the due-date card and its stamps, the sung lines, the margins, the chant, the liner notes, the back cover; the cut; the Shorts | Remotion 4 |
| Checks | A contact sheet for every render ([`review/`](review/)); every full-size frame held against its approved frame; audits by other labs' models | scripts; a human; other labs' chat apps |
| Human | Milestone approvals, the Suno take, the capture, the takes, the sounds, the audits, every note | a human |

## How it's staged

- **Flat when it's an object, deep when you're inside the story.** The bin, the sleeve and the turntable are plain
  objects; the world inside the gatefold is painted and moves in depth.
- **The due-date card is the evidence.** Each stamp is a company, a year and a tier, with a typed line under it
  saying what the name or the citation was ([`config/stamps.json`](config/stamps.json)). The liner notes at the end
  give each case in a sentence or two, with both sides where it is disputed ([`config/liner.json`](config/liner.json)).
- **No painted text:** every word on screen comes from code; the generated pages, spines, banners and cards are
  blank.
- **An invented cast:** the Author, the Founder and the Engineers are hooded archetypes. No executive is named,
  depicted or voiced; real names appear only as plain text on the card and in the liner notes, never as logos.
- **The Suno page** appears nowhere before the run-out groove, and is a real capture, never a recreated interface.
  Two phrases of the prompt are lit there with a caption: they were asked for and are not in this take.

## Sources

[`docs/sources.md`](docs/sources.md) lists every link the card and the liner notes rely on, with the words each is
relied on for. It is generated by [`scripts/metadata.py`](scripts/metadata.py) from the configs that render the
video. What the three audits found, and what was done about each finding, is in
[`log/audits/2026-12-13_m7_triage.md`](log/audits/2026-12-13_m7_triage.md).

## Where things are

- [`log/production_log.md`](log/production_log.md): every generation, analysis and render, with the command, inputs
  and outputs.
- [`log/human_interventions.md`](log/human_interventions.md): every human action, in the human's words.
- [`log/decisions.md`](log/decisions.md): every deviation from the brief and every open choice, and why.
  [`log/ai_changes.md`](log/ai_changes.md): what the generator changed.
- [`log/prompts/`](log/prompts/): every still and clip prompt with its seed, and the Suno prompt.
  [`log/audits/`](log/audits/): the auditors' answers, verbatim.
- [`docs/brief.md`](docs/brief.md): a plain-text mirror of the brief (concept, style prompt, lyrics, video, shot
  list, liner notes). The video deviates from it where `log/decisions.md` says so; the liner notes as shown are
  `config/liner.json`.
- [`docs/plan.md`](docs/plan.md): the milestones and each gate.
- [`METADATA.md`](METADATA.md): the upload's titles, description, chapters, tags and settings, for the main video
  and the Shorts.
- [`docs/audit_prompt.md`](docs/audit_prompt.md): the prompt for the other labs' audits, built from the configs by
  [`scripts/audit_prompt.py`](scripts/audit_prompt.py).
- [`docs/planning_chat/`](docs/planning_chat/): the planning chat. [`docs/suno/`](docs/suno/): the Suno take's page
  record.
- [`lyrics/`](lyrics/): the lyrics as pasted and as sung. [`subtitles/`](subtitles/): the SRT.
- [`config/`](config/): the stamps, the liner notes, the sleeve's words, the shots, the picks, the look and every
  edit setting. [`timing/`](timing/): the timing map.
- [`blender/`](blender/): the sets. [`remotion/src/`](remotion/src/): the graphics and the edit.
  [`scripts/`](scripts/): one script per step, each documented at the top.
- [`review/`](review/): a contact sheet for every render. [`archive/`](archive/): sheets of what was replaced.
- [`CLAUDE.md`](CLAUDE.md): the agent's standing instructions for this project.

## Reproducing it

Large files (audio, paintings, renders, the edit) are not in git; [`MANIFEST.sha256`](MANIFEST.sha256) lists them
with checksums. The production archive is the v1.0 release, built by [`scripts/release.sh`](scripts/release.sh),
with notes in [`docs/release_notes.md`](docs/release_notes.md). It holds:

- the upload files (the main video and the four Shorts), with the captions and the thumbnail;
- `inputs-suno.tar`: Suno's audio, which can't be regenerated: the take as downloaded and its twelve stems;
- `inputs-mix.tar`: the master, the mixes it was made from, and the code-made sounds as the human picked them;
- `takes.tar`: every generated still, cut-out, pose, clip and code-made piece, used or not;
- `SHA256SUMS`.

The human's screen recording of the Suno page is not in it: its browser bars carry what the video crops away.

The steps, in order, with their exact commands, are in the production log.

- Every random process reads its seed from [`config/seeds.json`](config/seeds.json) (main seed 1108, for the date of
  the tweet). Stills with the same seed, weights and ComfyUI version should match on the same GPU (production uses
  an NVIDIA GeForce RTX 5090, 32 GB); expect small differences elsewhere.
- The song can't be regenerated: Suno doesn't give the same song twice.
- Python steps run on this repository's environment (`uv sync`); captures and the edit need Node (`npm ci`); the
  sets need Blender 5.2 with Brushstroke Tools, and the paintings ComfyUI with FLUX.2 [dev].
- **The finals:** `scripts/m6_renders.sh all` renders every shot at full size (one job a shot, each with the command
  it was last rendered with), `scripts/m6_final.sh <tag>` the edit, `scripts/m6_shorts.sh <tag>` the Shorts,
  `scripts/thumbnail.sh` the thumbnail and `scripts/srt.py` the captions.

## Licences

- **Video and assets:** [CC BY-NC-SA 4.0](LICENSE-media.md). That file lists exactly what it covers and what it
  doesn't (the premise, the models, the Suno page records and capture, the articles and statements cited).
- **Code:** [MIT](LICENSE). Rendering it needs [Remotion](https://www.remotion.dev), which has its own licence: free
  for individuals, small companies and non-profits.

Satire. The band, the album and the novel are fictional, and no company or person named endorses this video.

## Credits

- **The premise:** "Don't Create the Torment Nexus" is Alex Blechman's joke (his tweet of November 8, 2021).
- **Words:** drafted by Claude (Anthropic) in the planning chat.
- **Music:** Suno v6, one take ("The Torment Nexus Suite: Chapter One", 320986f5), made by the human; post-filtered
  with music-deslop (M6f 10k).
- **Brief and video:** Claude Code with Claude Fable 5.2 (Anthropic), with paintings from FLUX.2 [dev] (Black Forest
  Labs), one drawing moved by LTX-2.3 (Lightricks), and sets in Blender with Blender Studio's Brushstroke Tools,
  each used under its own licence.
- **Audits:** ChatGPT (OpenAI), Gemini (Google) and Copilot (Microsoft), December 13, 2026.
- **Pipeline:** the ComfyUI, Remotion and Blender steps reuse the series' scripts (Sitting On It, Sugar Push, Press
  Create, All Systems Operational; same author, MIT).
- **Series:** [Derivative Work](https://www.youtube.com/@DerivativeWork) ·
  [github.com/Derivative-Work](https://github.com/Derivative-Work).
- **Fonts:** Old Standard TT, Uncial Antiqua, Courier Prime and Inter (SIL Open Font License 1.1) and Special Elite
  (Apache 2.0), in [`remotion/public/fonts/`](remotion/public/fonts/) with their licences.
