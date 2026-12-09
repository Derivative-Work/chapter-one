# Production plan

Milestones from the brief (rev 67), each ending at a human gate. Shot IDs (1–84, 78a–78c) never change. The machine
is shared: GPU and heavy CPU work waits until it is idle (`CLAUDE.md`, memory plan). M2 and M3 can run in parallel once
M1 is approved; the Suno capture can be made at any point.

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | Done 2026-12-08 (production log 1–3) | Brief mirror, planning chat and Suno captures, the take, the post-filtered copy and 12 stems, audio checks, logs, licences | — | No |
| M1 | **At the gate, third pass** (production log 4–12; answers so far in human interventions 5, 6) | Transcripts and the lyrics as sung (confirmed); bar lines; the take's bell as the chime, post-filtered with the take; the failure map; the timing map with frame ranges for all 88 shots; the post sounds placed (placeholders) | Check the edit by ear: the questions below | WhisperX (done; under a minute) |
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

## M1 gate, third pass: for the human

Answered on 2026-12-08 (human interventions 5 and 6): the master, the ending, the lyrics, the dead stop, the short
shots, the chime's source (the run of bells at 24-28 s), shot 78c's highlight (the brief's words), and the placeholder
sounds (fine for now; the human will supply better ones).

To listen (`review/listen/`, sent to the human in the conversation): `bell_chime_alone.wav`;
`chimes_in_context_1_take_2_3_4_added.wav` (the take's own run, then the three added chimes, each from 4 s before);
`F1…F7_A_nofallback_then_B_fallback.wav` (8 s of each failure passage, the master first, then the same span passed
through); `chapter-one-edit-nofallback.flac` (the whole edit). The slates are `review/m1_slate_{nofallback,fallback}.mp4`.

1. **The chime** (decisions 13): the last three notes of the take's bells (F sharp, E, D), added at 2:11.2, 4:27.3
   and 5:16.2 at +9 dB. Does it read as the chime, and is the level right at each spot? The alternatives are one note
   or the whole 4 s run.
2. **The post-filter's failures** (decisions 11, 13): the same seven passages as the bare take, 110 s, 23 to 28 dB
   under the music; none is caused by a chime now. Keep all seven (the draft), or pass some through?
3. **Shot 77a** (decisions 10): the coda over Chapter Two's page, drawn but never painted. For the animatic; say now
   if the coda should carry something else.
4. **The bar lines are estimates** (production log 5): `audio/check/click_bars.wav`. Cuts on bar lines follow them.
5. **Optional interventions** (brief): your vocal on The Margins; the whole-step pitch shift from "We'll take the
   name". Neither is in the draft; a pitch shift would come before the post-filter.
6. **Licences:** MIT code and CC BY-NC-SA 4.0 media, as in the series (decisions 2).
7. **Go-ahead for M2 and M3** on the GPU once the machine is free.
