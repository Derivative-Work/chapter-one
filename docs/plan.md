# Production plan

Milestones from the brief (rev 67), each ending at a human gate. Shot IDs (1–84, 78a–78c) never change. The machine
is shared: GPU and heavy CPU work waits until it is idle (`CLAUDE.md`, memory plan). M2 and M3 can run in parallel once
M1 is approved; the Suno capture can be made at any point.

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | Done 2026-12-08 (production log 1–3) | Brief mirror, planning chat and Suno captures, the take, the post-filtered copy and 12 stems, audio checks, logs, licences | — | No |
| M1 | **Done** 2026-12-08 (production log 4–15; human interventions 5–9) | Transcripts and the lyrics as sung (confirmed); bar lines; the take's bell as the chime, post-filtered with the take; the failure map; the timing map with frame ranges for all 88 shots; the post sounds placed (placeholders) | Check the edit by ear: the questions below | WhisperX (done; under a minute) |
| M2 | **Done** 2026-12-09 (production log 17, 18, 20, 23, 25, 27, 28, 30, 33; human interventions 11, 13, 15, 17, 18, 22): the wrapper, the card with blurbs and heading, and the brushstroke look (strokes follow the painting's lines) approved. Carried to M4: geometry must make sense under the paint (decisions 23) | The Remotion wrapper and every K component on placeholders; one small set at final quality (the lectern with one pop-up) to settle the brushstrokes and the print fade | Approve the look and the card design | Blender |
| M3 | **Done** 2026-12-09 (production log 16, 19, 21, 22, 24, 26, 29; human interventions 12–14, 16–19): the cover is the round tower `concept_cover_v3_s1110`; 26 picks in `config/picks.json`. Carried to M4: the tower-top (v3 1109) needs the stair's arrival built in 3D; the lectern look test used the earlier square library | The concept cover first; then the projection paintings, the card figures and the pop-up illustrations; four takes each, contact sheets, every prompt and seed logged | Approve the concept cover; pick takes | FLUX.2 [dev] |
| M4 | **In progress** (production log 34–44; human interventions 22–26; decisions 23–25). Method approved: built geometry, each shot's key frame repainted and projected back with a clean plate behind foreground objects. Done as trials: the library (wide key frame, push-in) and the stair (shot 7's climb). Since then (production log 45–50; human interventions 27–29; decisions 26–28): the exterior fitted to the cover with its six-sided roof and shots 3–4 rendered in three key frames; shot 6, the tower-top, the vault and the mirror-world refitted to their repaints and rendered as moves (sent for review). Then three faults named by the human fixed (production log 51; human interventions 30, 31; decisions 29): the vault's pillars against its gold, depth behind the mirror-world's mirrors and floor, the roof's far half in shots 3–4. Shot 21's door rendered from the retaken repaints (production log 52). The library and the stair re-rendered with the per-object paint split (production log 53; decisions 30). The figures stand in the sets as flat cards: the Author at the lectern, the march in at the door (shot 21) and up the stair (shot 22) (production log 54; decisions 31); shot 54's push-in on the Founder at the top of the tower (production log 55); shot 24's row of shouting Engineers (production log 56). The roof's far half is in shots 3–4 from the first frame (production log 57; human interventions 32; decisions 32). The marching figures walk in four painted poses, a stride on each pulse, and shots 21 and 22 are re-rendered with them (production log 58; decisions 32). Shot 48's rows of Engineers with candles are rendered from the cleaned cut-out with soft glows (production log 59). The walk is now eight worked-out poses with swinging arms and planted feet, with a climb for the stair; shot 48 is the rows alone, swaying; the slide has its picture (shots 21, 22, 48, 54 re-rendered: production log 60; human interventions 33; decisions 33). The Engineers' fists go up on the shout (shots 24, 26) and the stage Founder stands at the slide (shot 47): production log 61. The rest of the Engineers' library shots (32, 41, 66, 68) are rendered, with the strokes frozen before a move so the render stays under the memory cap (production log 62; decisions 34). The Author's library shots 8, 18 and 34 are rendered and the book close-up set is begun (production log 63). The book close-ups, shots 5, 19, 20, 35, 40, 64, 76 and 77, are rendered (production log 64; decisions 35: the book's two sides are equally thick, open for the human). The pop-ups on the lectern book (shots 10, 12, 14, 16, 39) and the close shots 9, 23, 27, 62 and 70 are rendered; the pieces code makes for the later shots are made, and those shots are tested and queued: 28–30, 36–38, 42, 49–51, 69, 71, 72, 77a (production log 65; decisions 36). Shots 36 and 77a are rendered, and the outside objects in Eevee: the LP bin (1, 2) and the turntable (78, 78a, 79) (production log 66; decisions 37: the etching's track and take, the album's front without lettering, open for the human). The gatefold shots 65, 67, 74 and 75, the vault's 28, 37 and 71 and the mirror hall's 38 are rendered; the prop pictures are picked and cut out, and shots 25, 33, 52, 53 and 73 are built, tested and queued (production log 67; decisions 38: the price on the tags, the props' picks, shot 25 without a shelf, open for the human). Next: the renders still in the queue looked at (29, 30, 42, 69, 72, 50, 49, 51, then 25, 33, 53, 73, 52); then every W and O shot has a render. The world | Blockout, projection, brushstrokes, figures, pop-ups, simulations; the outside objects; the real cover rendered from the world's camera | Approve each set from its orbit render; the Suno capture delivered | Blender |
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
- **The master** is the take with three notes of its own run of bells (A, G and the ringing D) added as the chime at two spots,
  post-filtered without the fallback, kept for all seven failure passages (decisions 11, 13, 15–17). No pitch shift, no added vocal.
- **88 shots:** the brief's 87 and one insert, 77a, for the coda (decisions 10).
- **Movements in the edit:** Opening and Overture 0:00–0:46, Chapter One 0:46–1:28, The Founders' Oath 1:28–2:11,
  Turn the Page 2:11–2:50, Launch 2:50–3:44, The Margins 3:44–4:29, Grand Reprise 4:29–5:14, Outro and the reveal
  5:14–6:02, Closing bookend 6:02–6:32.

## M1 gate: passed 2026-12-08

Human interventions 5–9. Settled: the master (no fallback, all seven passages), the ending, the lyrics, no dead stop,
the chime (A, G and the ringing D from the take's bells, on the pulse, added twice), shot 78c's highlight, no pitch
shift, insert 77a, the take's vocal on The Margins, the licences. The human judges the short shots by eye at the
animatic and will supply better non-musical sounds; the placeholders stand until then.

Done 2026-12-09 (production log 31, 32; human interventions 20, 21): the 17 cuts that followed estimated bar lines sit
on played onsets, the four in the opening on the bass drum's downbeats; approved by ear by the human.
