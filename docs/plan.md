# Production plan

Milestones from the brief (rev 67), each ending at a human gate. Shot IDs (1–84, 78a–78c) never change. The machine
is shared: GPU and heavy CPU work waits until it is idle (`CLAUDE.md`, memory plan). M2 and M3 can run in parallel once
M1 is approved; the Suno capture can be made at any point.

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | Done 2026-12-08 (production log 1–3) | Brief mirror, planning chat and Suno captures, the take, the post-filtered copy and 12 stems, audio checks, logs, licences | — | No |
| M1 | **At the gate, second pass** (production log 4–11; first answers in human interventions 5) | Transcripts and the lyrics as sung (confirmed); bar lines; the take's bell as the chime, post-filtered with the take; the failure map; the timing map with frame ranges for all 88 shots; the post sounds placed (placeholders) | Check the edit by ear: the questions below | WhisperX (done; under a minute) |
| M2 | Look test | The Remotion wrapper and every K component on placeholders; one small set at final quality (the lectern with one pop-up) to settle the brushstrokes and the print fade | Approve the look and the card design | Blender |
| M3 | Paintings | The concept cover first; then the projection paintings, the card figures and the pop-up illustrations; four takes each, contact sheets, every prompt and seed logged | Approve the concept cover; pick takes | FLUX.2 [dev] |
| M4 | The world | Blockout, projection, brushstrokes, figures, pop-ups, simulations; the outside objects; the real cover rendered from the world's camera | Approve each set from its orbit render; the Suno capture delivered | Blender |
| M5 | Animatic | All 87 shots at 540p with low-quality renders, cut to the edited track with sounds | Approve timing: the Overture move, the pop-ups, the stamps, the slam, the reveal | Blender |
| M6 | Finals | 1080p renders, burned-in captions and an SRT, the 60 s vertical cut, the thumbnail; the master at −14 LUFS | Approve the finals | Blender |
| M7 | Checks | Fact check of every stamp and liner-notes claim; the conflict-of-interest audit by another lab's model | Resolve every flag before release | No |

## The take against the brief (M1)

- **5:30, not 7:00.** 329.96 s at one tempo (76 bpm), around G throughout: no odd meters, no key change, no tempo
  changes (AI changes 3). The edit runs **6:32.0** (9,407 frames at 24 fps) against the brief's 7:45.
- **Every movement is sung, in order.** The second chant is missing, "(That's all!)" is merged into the line before
  it, The Margins has no introduction, and the take adds an 18 s coda after "Chapter Two" (AI changes 2). The lyrics
  as sung are confirmed (human interventions 5).
- **The music is the whole take, uncut:** 8 s of pre-roll, the take, then 54 s of run-out groove and closing bookend.
  Edit time is song time + 8 s.
- **The master** is the take with its own bell as the chime (three added strikes), post-filtered without the
  fallback (decisions 9, 11).
- **88 shots:** the brief's 87 and one insert, 77a, for the coda (decisions 10).
- **Movements in the edit:** Opening and Overture 0:00–0:46, Chapter One 0:46–1:28, The Founders' Oath 1:28–2:11,
  Turn the Page 2:11–2:50, Launch 2:50–3:44, The Margins 3:44–4:29, Grand Reprise 4:29–5:14, Outro and the reveal
  5:14–6:02, Closing bookend 6:02–6:32.

## M1 gate, second pass: for the human

Answered on 2026-12-08 (human interventions 5): the master, the ending, the lyrics, the dead stop, the bells as
chimes, the short shots. What that produced is below, with what is still open.

To listen: `review/m1_slate_nofallback.mp4` plays the edit with each shot's card, the line being sung, a mark on
every chime and added sound, and a banner where the post-filter fails; `review/m1_slate_fallback.mp4` is the same
with those passages passed through. `edit/audio/chapter-one-edit-<master>.wav` is the audio alone. The edit list is
`edit/audio_edl.md`.

1. **The bell as the chime** (decisions 9; `audio/sfx/bell_chime.wav`, `audio/check/chime_*_nofallback.wav`): the
   take's lone strike at 16.04 s, added at 2:11.2, 4:27.3 and 5:16.2 at the level the take struck it. Does it read as
   a chime, and is it loud enough at each spot? The first chime is the take's own run of bells before "Chapter One."
2. **The post-filter's failures** (decisions 11; `audio/check/F1…F7_{nofallback,fallback,artifact}.wav`): seven
   passages, 112 s, 22 to 28 dB under the music. They fall on "The warnings come at the end" both times, the chime
   and "But turn the page", the launch and the solo, the monster and the mill, "We called it a roadmap", and the last
   "that's all!" with the held chord. Keep all seven (the draft), or pass some through?
3. **Shot 77a** (decisions 10): the coda plays over Chapter Two's page, drawn but never painted. The agent's
   proposal, for the animatic; say now if the coda should carry something else.
4. **Shot 78c's highlight.** The brief lights up "odd time signatures" in the style prompt on the real Suno page.
   Suno's record has "odd-time passages" there (`log/prompts/m0_suno.md`). Highlight "odd-time passages", or does the
   page show the prompt as typed?
5. **The other post sounds** are still code-made placeholders (decisions 6): stamp thump, book slam, page turn,
   sleeve flicks, needle drop, crackle, tone-arm click, room tone. Approve or replace by ear.
6. **The bar lines are estimates** (production log 5): `audio/check/click_bars.wav`. Cuts on bar lines follow them.
7. **Optional interventions** (brief): your vocal on The Margins; the whole-step pitch shift from "We'll take the
   name". Neither is in the draft; a pitch shift would now come before the post-filter.
8. **Licences:** MIT code and CC BY-NC-SA 4.0 media, as in the series (decisions 2).
9. **Go-ahead for M2 and M3** on the GPU once the machine is free.
