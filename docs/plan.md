# Production plan

Milestones from the brief (rev 67), each ending at a human gate. Shot IDs (1–84, 78a–78c) never change. The machine
is shared: GPU and heavy CPU work waits until it is idle (`CLAUDE.md`, memory plan). M2 and M3 can run in parallel once
M1 is approved; the Suno capture can be made at any point.

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | Done 2026-12-08 (production log 1–3) | Brief mirror, planning chat and Suno captures, the take, the post-filtered copy and 12 stems, audio checks, logs, licences | — | No |
| M1 | **At the gate** (production log 4–8) | Transcripts and the lyrics as sung (draft); bar lines; the timing map with frame ranges for all 87 shots; the audio edit list applied; the post sounds placed (placeholders) | Check the edit by ear and confirm the lyrics as sung: the questions below | WhisperX (done; under a minute) |
| M2 | Look test | The Remotion wrapper and every K component on placeholders; one small set at final quality (the lectern with one pop-up) to settle the brushstrokes and the print fade | Approve the look and the card design | Blender |
| M3 | Paintings | The concept cover first; then the projection paintings, the card figures and the pop-up illustrations; four takes each, contact sheets, every prompt and seed logged | Approve the concept cover; pick takes | FLUX.2 [dev] |
| M4 | The world | Blockout, projection, brushstrokes, figures, pop-ups, simulations; the outside objects; the real cover rendered from the world's camera | Approve each set from its orbit render; the Suno capture delivered | Blender |
| M5 | Animatic | All 87 shots at 540p with low-quality renders, cut to the edited track with sounds | Approve timing: the Overture move, the pop-ups, the stamps, the slam, the reveal | Blender |
| M6 | Finals | 1080p renders, burned-in captions and an SRT, the 60 s vertical cut, the thumbnail; the master at −14 LUFS | Approve the finals | Blender |
| M7 | Checks | Fact check of every stamp and liner-notes claim; the conflict-of-interest audit by another lab's model | Resolve every flag before release | No |

## The take against the brief (M1)

- **5:30, not 7:00.** 329.96 s at one tempo (76 bpm), around G throughout: no odd meters, no key change, no tempo
  changes (AI changes 3). The edit runs **6:22.5** (9,181 frames at 24 fps) against the brief's 7:45.
- **Every movement is sung, in order.** The second chant is missing, "(That's all!)" is merged into the line before
  it, The Margins has no introduction, and the take adds an 18 s coda after "Chapter Two" (AI changes 2).
- **Movements in the edit:** Opening and Overture 0:00–0:46, Chapter One 0:46–1:28, The Founders' Oath 1:28–2:11,
  Turn the Page 2:11–2:50, Launch 2:50–3:45, The Margins 3:45–4:31, Grand Reprise 4:31–5:16, Outro and the reveal
  5:16–5:53, Closing bookend 5:53–6:22.5.
- **One cut in the music** (the dead stop before The Margins, with 2 s of silence) and one drop (the coda). Nothing
  is stretched.

## M1 gate: for the human

To listen: `review/m1_slate_suno.mp4` and `review/m1_slate_postfilter.mp4` play the edit with each shot's card, the
line being sung and a mark on every added sound. `edit/audio/chapter-one-edit-<master>.wav` is the audio alone, and
`…-cutcheck.wav` has a tick on every cut. `audio/check/click_bars.wav` is the take with a click on each estimated bar
line. The edit list is `edit/audio_edl.md`.

1. **Which master?** Suno's export or the post-filtered copy (decisions 8). And for the record: the post-filter's
   version and settings, and what "nofallback" names (human interventions 3).
2. **The lyrics by ear** (`lyrics/as_sung.txt`; clips in `audio/check/`): "hand the book" or "a book"
   (`oath_hand_the_book_*`); whether "just" is sung and whether "(That's all!)" is a separate answer
   (`oath_thats_all_*`); "doesn't stay" or "stare" (`turn_doesnt_stay_*`); "We called it a roadmap"
   (`margins_roadmap_*`); the Reprise's "(Chapter one!)" answer (`reprise_answer_*`). Captions follow the take as sung.
3. **The ending** (decisions 7; `ending_song.wav`, `ending_lead.wav`): drop the coda and take the whisper from the
   stem, as drafted; or keep the take's coda, in which the band starts Chapter Two and is cut off.
4. **The dead stop before The Margins** (decisions 4; `solo_end_song.wav`): does the cut at 216.90 s with 2 s of
   silence work, or should the solo run straight into the verse as the take has it?
5. **The first chime** (decisions 5; `overture_chime_gap_song.wav`): after the take's tubular bells, at 27.3 s; or on
   them; or let the take's bells be the first chime.
6. **Shot 78c's highlight.** The brief lights up "odd time signatures" in the style prompt on the real Suno page.
   Suno's record has "odd-time passages" there (`log/prompts/m0_suno.md`). "key change up a step" is in the lyrics
   as pasted. Highlight "odd-time passages", or does the page show the prompt as typed?
7. **The post sounds** are code-made placeholders (decisions 6). Supply or approve a source for the chime (one
   glockenspiel sample, yours or CC0) and say which of the others to replace with recordings.
8. **Short shots.** Shots 12, 14, 20, 35, 40, 66, 69 and 70 are under 2 s on this take, and 6–8, 33, 48, 51, 52, 57
   and 64 are under half the brief's length (decisions 3). Leave them for the animatic, or merge any now?
9. **The bar lines are estimates** (production log 5): the phase is a guess in the Overture's riff and the solo.
   `click_bars.wav` says whether the clicks sit on the downbeats; cuts on bar lines follow them.
10. **Optional interventions** (brief): your vocal on The Margins; the whole-step pitch shift from "We'll take the
    name". Neither is in the draft.
11. **Licences:** MIT code and CC BY-NC-SA 4.0 media, as in the series (decisions 2).
12. **Go-ahead for M2 and M3** on the GPU once the machine is free.
