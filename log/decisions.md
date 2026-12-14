# Decisions

Append-only. Deviations from the brief and choices it leaves open, each with why and who decided.

## 1. 2026-12-08 — Folder layout, pins and scripts (agent)

- The brief's layout (`audio/ timing/ assets/capture/ assets/gen/ blender/ remotion/ renders/ review/ edit/ log/`)
  with the series' additions (`docs/ lyrics/ config/ scripts/ archive/`). The brief puts `stamps.json`, `liner.json`
  and `seeds.json` at the top level; they are in `config/`, where every other project in the series keeps its data and
  where the Remotion and Blender code will look.
- Sitting On It's environment pins (`package.json` and lock; `pyproject.toml` without its two speech packages, so
  `uv.lock` is resolved afresh with the same torch and WhisperX pins) and its capture, manifest, audio-check and
  mirror scripts, adapted. Same author and MIT, so they are copied, not linked; the siblings stay untouched.

## 2. 2026-12-08 — Licences: the series default (agent; for the human to confirm)

- MIT for code (`LICENSE`) and CC BY-NC-SA 4.0 for the video and assets (`LICENSE-media.md`), as in the rest of the
  series. Suno's record gives the take's ownership reason as "subscribed".

## 3. 2026-12-08 — The shot list keeps its cues and moves its times (agent, as the brief says)

- The brief's times assume a 7:00 song; the take is 5:30. The brief: "if a section of your track runs long or short,
  keep the lyric cues and move the times." Every shot in `config/shots.json` keeps the brief's text and gets an anchor
  on the take: a word, a line, a bar line or a measured landmark. All 87 shots are placed; none is dropped. The edit
  runs 6:22.5 against the brief's 7:45.
- Where the take has no such cue, the anchor is the nearest thing it has, noted per shot (`edit/audio_edl.md`, Note
  column): the riff shots 6–8 are a bar each; shot 33's tail is one bar, not 15 s; shot 47 ends at the solo's first
  note because the chant doesn't return; shot 48 (the monks) sits on the solo's first bar; shots 56 and 57 split the
  Margins' first two lines because there is no flute introduction; shot 31's stamp lands on the sung "that's all".
- Eight shots come out under 2 s (12, 14, 20, 35, 40, 66, 69, 70). They stand as the brief's cues place them; whether
  to merge or re-cue any is a question for the animatic (M5), raised at this gate.

## 4. 2026-12-08 — The audio edit list against this take (agent; for the human's ear)

`config/edl.json`. The brief's edits were written before the take was measured; what each becomes:

| Brief's edit | On this take |
| --- | --- |
| Pre-roll, 8 s | As written: 8 s of room tone and sleeve flicks before song 0.0 |
| Overture riff trimmed to about 22 s | Nothing to trim: the riff is 13.7 s |
| Oath tail, up to 15 s | The take's tail is 11.5 s (117.0–128.5), kept whole; shots 32–34 share it |
| Hard stop after "(No spoilers!)" | Not cut: the take already breaks there (drums and keyboard out for 1.5 s) and Launch's first downbeat (161.75 s) follows the choir's shout directly, so there is no tail to remove |
| Launch solo about 40 s, dead stop, 2 s silence | The solo is 32.5 s, kept whole. Cut dead at 216.90 s (60 ms fade), just before the Author's first word; 2 s of silence inserted |
| The Margins: the human's vocal (optional) | Not done; the human's choice |
| Key change by pitch shift (optional) | Not done; the human's choice |
| Final chord decays fully, 2 s silence, last chime | The decay is faded to silence over its last 1.5 s (to 310.55 s), then 2 s of silence |
| Run-out groove, about 17 s of crackle | As written, from the needle drop to the tone-arm click (18.25 s) |

- Nothing is time-stretched; the one cut in the music (216.90 s) is 0.9 s after an estimated bar line, at the point
  where the solo's ring-out is dying (the drums about 15 dB down and falling). It is not on a bar line: the brief's "dead stop" is where
  the take's sound ends, and the voice follows 0.12 s later.

## 5. 2026-12-08 — The first chime sits after the take's bells (agent; for the human's ear)

- The brief cuts shot 4 to 5 on the chime, then "Chapter One." The take plays tubular bells at about 24–28 s, in the
  gap where the chime would go. The chime is placed at 27.3 s, in the quiet half second before "Chapter One." (28.32
  s), and the cut on the bar line before it (25.8 s), so the book opens on the bells and the chime stays distinct.

## 6. 2026-12-08 — The added sounds are placeholders made in code (agent; for the human to replace or approve)

- The brief wants each post sound "from a logged source" and the chime from "one glockenspiel sample, yours or CC0".
  The agent has no recordings and didn't pick sound-library files on its own, so `scripts/sfx_synth.py` synthesises
  all nine (chime, stamp thump, book slam, page turn, sleeve flick, needle drop, crackle loop, tone-arm click, room
  tone) from `config/seeds.json` `sfx`. They put every cue on the timeline for the listen. The chime is D7 (2349 Hz):
  D is in the harmony at all three in-song chime spots (production log 6).
- The brief lists the chime 4 times (shots 5, 34, 64, 76) and the stamp thump 6 times (11, 13, 15, 17, 31, 81): all
  placed. In-song thumps land on the first bar or half-bar line in the stamp shot.

## 7. 2026-12-08 — The coda is dropped and the whisper comes from the stem (agent; for the human to decide)

- The brief's ending is: chord, silence, chime, the whispered "Chapter Two...", the run-out groove. The take whispers
  "Chapter Two" over the chord's tail and brings the band back in under the second word for an 18 s coda. To get the
  brief's order, the song stops at 310.55 s and the whisper (310.6–312.1 s) is taken from the lead-vocal stem, where
  the band isn't, and placed after the last chime.
- This is the one place the edit uses a stem's sound and not the song's. The stems are separations (production log 3),
  so the whisper may carry artefacts: `audio/check/ending_lead.wav` is the stem, `ending_song.wav` the song.
- The other reading, offered at the gate: keep the coda. The take does start Chapter Two and is cut off after 18 s,
  which is the song's own joke told by the generator.

## 8. 2026-12-08 — Both masters are edited; the choice is the human's (agent)

- The brief says "The Suno master is locked, so the edit is built from it". The human also made a post-filtered copy
  (human interventions 3), as on the last project, where the post-filtered take was the release audio. The two share a
  timeline (lag 0 samples; the difference is 27 dB below the song), so one edit list serves both, and the draft edit
  is rendered from each. Timing is measured on Suno's export and its stems.

## 9. 2026-12-08 — The chime is the take's lone bell at 16.04 s (agent, on the human's instruction; for the human's ear)

- The human asked for "some part of the bells" from the stems as the chime throughout (human interventions 5). The
  take has two bell passages: one strike alone at 16.04 s, just before the narration, and a run of strikes from 24.49
  to 27.9 s before "Chapter One." The lone strike is the clean one: the percussion stem is at −80 dB before it and
  carries the strike and its ring; the "other" stem carries more of the ring. The chime is those two stems summed,
  15.98–21.5 s (5.5 s, peak −3.1 dBFS; a low D with bright partials), one clip every time (`audio/sfx/bell_chime.wav`).
- **Where it sounds:** chime 1 is not added: the take's own run of bells already rings before "Chapter One.", and shot
  4 now cuts to 5 on its first strike (24.49 s), which replaces decisions 5. Chimes 2, 3 and 4 are the clip at 123.23,
  259.25 and 308.15 s, at the level the take struck it (0 dB gain; 3 to 9 dB under the music's level at those spots
  over its first half second). At +6 dB the mix clipped.
- **Order of work:** the clip is laid onto Suno's export first (`scripts/premix.py`), then the whole premix is
  post-filtered (`scripts/postfilter.sh`), so every bell is post-filtered where it sounds. The non-musical placeholder
  sounds (stamps, slam, page, needle, crackle, room tone) are added after the post-filter: it is trained to repair
  generated music, not foley.
- The synthesised chime of decisions 6 is unused and kept (`audio/sfx/chime.wav`).

## 10. 2026-12-08 — With the ending kept, the coda gets a shot: insert 77a (agent; for the human's eye)

- The human keeps the take's ending (human interventions 5): the chord decays, the Author whispers "Chapter Two..."
  (310.82 s), the band comes back in under "Two" and plays 18 s, fading in the file's last second. This replaces
  decisions 7: nothing is dropped, and the whisper is the song's, not the stem's.
- The brief has no picture for those 18 s, so there is one insert, **77a** (W, 14.8 s, `config/shots.json`): the page
  turns, and Chapter Two is there but unpainted: pencil underdrawing on bare ground, the valley and the tower in
  outline, no colour, no brushstrokes. The camera drifts in while the band plays, and the record runs out on it; the
  needle (78) cuts it off. It follows from the back cover, where Side Two is "not pressed", and from the rule that
  the wonders have depth: this chapter was never painted. It is the agent's proposal, not the brief's; the human
  judges it at the animatic.
- Around it: shot 75 ends on the last chime (308.15 s, in the chord's decay: the brief's 2 s of silence isn't in the
  take); 76 is the chime and the hand on the page (2.7 s); 77 is the whisper and the page lifting through the band's
  first bar (4.3 s). The run-out groove, the reveal and the closing bookend follow as in the brief.
- The edit is now 88 shots and 6:32.0 (9,407 frames): 8 s of pre-roll, the whole take, then 54 s of added sound.

## 11. 2026-12-08 — The master is the no-fallback post-filter run; where it fails is mapped (agent; for the human to judge)

- The human's copy is the no-fallback output of music-deslop M6f 10k (its name says so, and the agent's own
  no-fallback run of the bare take matches it to 75 dB below the music). So the master is the no-fallback run of the
  premix, and the with-fallback run is kept beside it. The human's "It does use the fallback in some places" is read
  as: the default chain would fall back in places on this song, and the no-fallback master carries the model's
  failures there.
- The fallback would step in at seven passages, 112 s of the 330 (`timing/failure_map.json`, production log 10). The
  agent can't hear them; by where they fall:

  | Region | Song time | What is happening | Under the music |
  | --- | --- | --- | --- |
  | F1 | 74.9–83.1 | "The warnings come at the end." and the bars into the Oath | −27.9 dB |
  | F2 | 120.5–131.3 | The Oath's tail, the chime, "But turn the page: the stone looks back" | −22.2 dB |
  | F3 | 172.5–192.1 | "Scala!", "Available today. Inspired by a classic.", the solo's first bars | −23.4 dB |
  | F4 | 195.1–215.2 | The solo | −24.9 dB |
  | F5 | 229.4–248.5 | "The monster in my final chapter…" to "till the world was ground away." | −27.5 dB |
  | F6 | 257.8–270.5 | "We called it a roadmap.", the chime, the Reprise's wonders and warnings, "No spoilers!" | −24.1 dB |
  | F7 | 281.4–303.0 | "just chapter one, that's all!" and the held chord | −24.7 dB |

- **Where it stays clean:** the Overture and narration, the whole verse of wonders (42–75 s), the Oath (83–120 s),
  Turn the Page from its second line through "No spoilers!" and the chant's first three words (131–172 s), the
  Margins' first four lines and "I called it the end of the world", the Reprise's "We'll take the name…" hook, the
  last decay, "Chapter Two..." and the coda.
- **The agent's reading, for the human's ear:** the pattern is close to the song's own line. The wonders are clean and
  the model breaks on the warnings: on "The warnings come at the end" both times it is sung, on the monster and the
  mill, on "roadmap", and on the launch. It isn't exact: most of Turn the Page, which is all warnings, is clean, and
  the Oath is clean too. The artifacts are 22 to 28 dB under the music, louder than on Folks Like Us (27 to 59 dB),
  where the human heard all three. The draft keeps all seven. Per-region mixing is possible (the two runs are
  identical outside the regions) if some don't suit.
- With the bells added, F6 starts 2 s earlier (257.8 s, not 259.8 s) and so takes in "We called it a roadmap" and the
  chime; the other six are the same with or without the bells.

## 12. 2026-12-08 — No cut in the music (human; shots re-anchored by the agent)

- "The dead stop is distracting, let the solo run into the verse" (human interventions 5): the cut at 216.90 s and the
  2 s of silence are gone, which replaces that row of decisions 4. Shot 54 ends on the solo's last bar line
  (216.04 s) and shot 55 (black, then the page's edge) is the 1 s ring-out before the Author's first word.
- The music is now the whole take, uncut: edit time is song time + 8 s throughout.

## 13. 2026-12-08 — The chime is the last three notes of the take's run of bells (agent, on the human's instruction; for the human's ear)

- The human rejected the lone strike at 16.04 s ("No, not at all") and pointed to "the bells at roughly 23-27
  seconds" (human interventions 6). This replaces decisions 9's choice of clip; its order of work stands (the bell
  goes on before the post-filter). The rejected clip and everything built on it are in `archive/m1_bell_16s/`.
- That run is a melody on the percussion stem, where it sits alone (the stem is below −90 dB before it): two pickup
  strikes at 23.9 and 24.1 s, then about one note a pulse from 24.49 s, coming down through A, G, F sharp and E to D
  at 27.42 s, ringing out by 28.4 s (production log 12). The stem carries it at −34 dB; the keyboard and synth stems
  play along at about the same level.
- **The clip:** the last three notes, F sharp, E, D (26.60, 27.02 and 27.42 s; 26.575–28.45 s, 1.9 s, with a 15 ms
  fade in over the ring of the note before). Why these: a page-turn chime has to be short (chime 3 has 2.2 s before the
  Reprise's downbeat and chime 4 2.7 s before the whisper, and the whole run is 4 s); they end the phrase on the
  tonic; and the take sits around G and D at all three spots. One clip every time, at +9 dB (first half second at −24
  dB; the music is at −20, −24 and −18 dB there). The agent can't hear whether three notes read as one chime: a single
  note or the whole run are the alternatives.
- **Chime 1** is still the take's own run, not added: the clip is its ending, so the first chime the viewer hears is
  the full phrase and the later ones are its last three notes.
- **The chimes and the fallback** (the human's point 2): the bare take, with no chime added, has seven fallback
  passages (production log 9). With the lone strike at 259.25 s, the sixth started 2 s early (4:17.8, not 4:19.8) and
  took in the chime and "We called it a roadmap"; that was the strike's doing. With the new chime the seven passages
  are exactly the bare take's. So no passage is caused by a chime now. Two chimes sit inside or beside passages the
  take fails on by itself: chime 2 (2:03.2) is inside F2 (2:00.5–2:11.3), and chime 3 (4:19.25) ends as F6 begins
  (4:19.8). Decisions 11's table stands with F6 at 259.8–270.5 s ("roadmap" is now clean) and F2 at −23.7 dB.

## 14. 2026-12-08 — Shot 78c lights up the brief's words (human)

- "Go with the styles from the brief. Suno changes them during generation before saving them in the metadata" (human
  interventions 6). The style prompt typed into Suno was the brief's paste-ready one; `metadata.tags` in Suno's record
  is Suno's rewording of it. Shot 78c highlights "odd time signatures" in the style prompt and "key change up a step"
  in the final chorus tag, as the brief has it. What the real Suno page shows of the typed prompt is seen when the
  human makes the capture (M4); if it shows only the reworded one, the highlight is raised again then.

## 15. 2026-12-08 — The added chimes sit on the pulse, note by note; the last chime is the take's own (human; method by the agent)

- **Off the beat:** the run of bells was played slower than the song runs later: its last three notes are 0.430 and
  0.416 s apart, and the pulse where the chime is added is 0.40 s. Laid on as one clip with its first note on the bar
  line, the notes fell 28, 55 and 76 ms behind the drums at 2:03 and 71, 88 and 114 ms behind at 4:19 (production
  log 13).
- **The fix:** each note is set on a pulse, measured from the drum stem's onsets there with the same detector as the
  notes: 123.205, 123.608 and 124.003 s, and 259.184, 259.597 and 259.987 s (the last is the pickup into the
  Reprise). The notes are moved, not stretched: each is cut 15 ms before the next one's strike and crossfaded over
  10 ms, so the first two ring 27 and 21 ms shorter (17 and 26 ms at 4:19). So "one clip every time" (decisions 13)
  becomes the same three notes every time, with spacing that follows the music. Checked on the premix minus the
  take: the notes' onsets land within 12 ms of the drums.
- **The last chime** (was 308.15 s) is not added (human interventions 7). The take's percussion stem has bells
  there: four strikes on the pulse from 306.88 to 308.11 s, then 308.98 and 309.89 s, in the held chord's decay.
  Shots 75, 76 and 77 keep their cuts: 76 still starts on the bar line at 308.15 s, which is the fourth strike.
- **So the chimes are:** 1, the take's run before "Chapter One."; 2 and 3, its last three notes, added; 4, the take's
  own bells before "Chapter Two...". The seven fallback passages are still exactly the bare take's.
- **Settled with this:** the no-fallback master for all seven passages; no pitch shift (the brief's optional
  intervention), so the take's missing key change stays missing.

## 16. 2026-12-08 — The chime is the run's first three notes, which fit the chord; the bar lines wait (human; choice of notes by the agent)

- **The chord:** where the chime is added, the take is on G: a G pedal in the bass with G, D, A, C and F above it at
  2:03, and a bare G and D at 4:19 (chroma of the take and the bass stem's pitch, pulse by pulse; production log 14).
  The run's last three notes, F sharp, E, D, were played over D in the take; over G the F sharp sits a semitone
  under the root. That is the mismatch the human heard (human interventions 8).
- **The run, note by note** (percussion stem): pickups B and C (23.9, 24.1 s); then A (24.52), G (24.93), E with the G
  still ringing (25.35); then over the D chord a strike with A, B flat and D in it (25.76), A twice (26.0, 26.2),
  F sharp, E, D. Its first part was played over C and G.
- **The clip:** "the other section": A, G, E (24.495–25.741 s), all in the G chord or a step from its root, each note
  on a pulse as in decisions 15, +9 dB. Its weakness: the run's next strike comes 0.4 s after the E, so the last note
  is faded over 0.35 s and doesn't ring out. The earlier clip is in `archive/m1_chime_fsharp_e_d/`.
- **An alternative, as a preview only** (`review/listen/chime_option_B_…`, not post-filtered): A, G, then the run's
  last D, which rings for a second; D is the G chord's fifth. Option A in the same unfiltered form sits beside it.
- The seven fallback passages are still the bare take's.
- **The bar lines:** the human hears the clicks drift in the opening. Nothing in M2 (look test) or M3 (paintings)
  reads the bar lines. At the animatic (M4) they place 17 of the 88 cuts; four are in the Overture (shots 5–8,
  29.1–38.1 s), where production log 5 already called the bar phase a guess. The other 71 cuts follow sung words,
  set times or fixed lengths. A cut a pulse off is 0.4 s, 9 or 10 frames, which shows on a riff. So the fix belongs
  before M4, not now: re-anchor those cuts on drum-stem onsets, as the chime's notes were, and have the human check
  the clicks again then.
- **Also settled:** insert 77a; the take's vocal on The Margins; the licences (decisions 2).

## 17. 2026-12-08 — The chime is A, G and the run's ringing D (human)

- The human chose option B (human interventions 9): the run's first two notes after the pickups (A, G) and its last
  (D, ringing for a second), each on a pulse, +9 dB, at 123.2 and 259.2 s. `scripts/premix.py` now builds the chime
  from pieces of the percussion stem (`config/edl.json` `bell.notes`). The A, G, E build is in `archive/m1_chime_a_g_e/`.
- The seven fallback passages are still the bare take's. M1 is closed with this master.

## 18. 2026-12-09 — M2, the code half: the look wrapper and the K components (agent; for the human at the M2 gate)

Built by a second agent session on the CPU while the paintings and the Blender set ran (production log 17). Its
choices, for the human to approve or change:

1. **The print finish is drawn over the frame**, not made from it: four fixed halftone screens, the red and blue
   plates offset 1.6 px, a seeded still paper tooth, and a floor so black never goes below ink on paper. Full strength
   at depth 0, 20% at depth 1 (`config/look.json`, one entry per shot for all 88; shaped so the timing map can take it
   in). It is not a true halftone of the picture.
2. **Sleeve wear is also drawn over the frame** (ring wear, scuffed corners, a blank sticker, a drifting glare). That
   holds for head-on sleeve shots; where the sleeve moves (shots 1, 2) the wear belongs in Blender at M4.
3. **Grades are named:** object, card, world, gold, outro, notes. Gold is the only one above full saturation. Shot 3
   fades the depth in, 74 fades it out with the wear coming on, 75 darkens to the outro, 69–74 are gold.
4. **The due-date card** is a portrait card in a pocket with one stamp per ruled row, each in a different ink. A stamp
   lands on its thump's frame from the timing map and stays for every later shot.
5. **The chant** is the sung word from the map in capitals, with a gilded initial and the rest in Uncial Antiqua (OFL),
   over a starry sky standing in for the world's. The agent flags the typeface: uncial lettering is the brief's
   illuminated manuscript, but it is also the kind of lettering fantasy film titles use, and the guardrail says
   nothing like the films. A blackletter or a plain roman with a gilded initial are the alternatives.
6. **Marginalia** are SVG paths drawn on by dash offset; 63 undraws the mill as the roadmap draws; 61's wheels turn and
   dust falls. The drawings are crude placeholders, and the page's text block is blank rules.
7. **Liner cards:** card 82 prints the five image rows; the Suno row is on card 83 as the music credit beside the CEO
   note, with his quote and walk-back in one paragraph.
8. **Captions** hold 6 frames past a line's end unless the next starts, and are off from 78a to 84. They are on during
   43–46, so the chant word shows twice there.
9. **Words not in the stamps or liner configs** (band, album, library stamp, back cover, the 78a etching and its
   caption, the slide in 47) are in a new `config/sleeve.json`, taken from the brief.

Open, for the human: no call number for the sticker and no heading for the due-date card are in the brief (both
blank); the back cover prints the brief's "Chapter One 7:00" and the take is 5:30; the review line reads "[model,
date]" until M7; the 78c boxes sit at placeholder positions until the real capture; shot 84 gives 4 s to 15 links.

## 19. 2026-12-09 — M2, the Blender half: the lectern set, and a ComfyUI batch beside another project's light render (agent)

- **The lectern set** (`blender/m2_lectern.py`) is a closed drum of a room with the provisional library painting
  projected from one camera position, a lectern and book built from boxes, and one pop-up (a paper fan and the crystal
  cutout on hinges) that unfolds over frames 20–96 while the camera pushes in. Every surface carries Brushstroke Tools
  strokes (surface fill; the walls take their colour from the projected painting).
- **The projection is computed by hand** (UVs from the projector camera's position and lens), because the UV Project
  modifier framed the painting wrongly on the drum.
- **The room and its strokes cast no shadow and take no part in diffuse light**, so the world's fill reaches inside a
  closed room; without that the set was dark and muddy.
- **Known weak points, shown to the human as they are:** the wall strokes are large enough to wash the painting's
  detail into bands of gold; the crystal is a clean cutout with no strokes and a pale fringe; the fan is a flat indigo
  half disc standing in for the pop-up illustration (M3).
- **ComfyUI beside another render.** `scripts/comfy_batch.sh` refuses to start while any Blender runs. Another
  project ran short Blender jobs back to back all night, so the cover batch never started. Those jobs were checked by
  hand (one core, about 1 GB of RAM, no VRAM) and the batch was started with the new `LIGHT_RENDER_OK=1`, which skips
  only that check; the RAM and VRAM checks still apply. The memory plan's rule is against two heavy jobs at once.

## 20. 2026-12-09 — The due-date card's blurbs and heading; the sources card's pace (human; wording by the agent)

- **Blurbs** (human interventions 11): one typed line on each stamp's row, there from the start of the stamp's shot so
  there is time to read it (two of the stamps land about a second before the cut). The agent's wording, cut down from
  the liner notes, in `config/stamps.json`: "named for the seeing stones in The Lord of the Rings"; "a bank named for
  the mountain in The Hobbit"; "renamed for the metaverse of Snow Crash (1992)"; "posted by OpenAI's CEO the day
  GPT-4o launched"; "new hires were given Ready Player One". RETURNED has none. Two of them print Tolkien's book
  titles: the card is the one place the brief allows real names as plain text, and the liner notes already name them.
  For the human to approve; M7 fact-checks them with the stamps.
- **Heading.** The card now has a typed author, title, series line and call number (`config/sleeve.json`
  `card_heading`). Provisional, until the human picks:
  - Titles suggested: *The Glass, the Gold and the Mirror* (the wonders of Chapter One; set in place); *The Seeing
    Glass*; *The Lantern Before the Dark*; *A Hall Beneath the Hill*; *The Wonders and the Cost*; *What the Glass
    Was For*; *The Unheeded Book*.
  - Authors suggested: D. R. Vative Worke (set in place, filed as "Worke, D. R. Vative"); Deri V. Tivework; Derry
    Vatiff-Worke; D. Riva Tiveworke; A. Derivative; Dame Riva T. Worke.
  - Call number: `F / W892g / v.1`: F for fiction, a Cutter-style author mark (W for Worke, a number, g for the
    title's first word after the article), and v.1 for the first volume of five. Invented; it follows no real
    library's table.
- **Sources card (shot 84)** runs 20.5 s instead of 4 s: ten groups (a stamp or a note with its links), 1.5 s for a
  group's first link and 0.8 s for each further one, then 1.5 s with everything in full ink. The group being read is
  in full ink and the ones already read stay, paler. The edit grows from 6:32.0 to 6:48.5; the music is untouched.
- **Chant lettering** stays Uncial Antiqua (decisions 18, item 5): the human wants it to evoke fantasy and finds it
  not identifiably from the films.

## 21. 2026-12-09 — M3: the agent's proposed picks, and the stair again (agent; for the human to veto)

Asked for by the human (human interventions 13). In `config/picks_proposed.json`; nothing is a pick until approved.

- **Sets:** valley 1109 (the rise is low and flat-topped, room for the tower; the others are pointed hills); sky 1109
  (long clouds and stars, an even gradient); burning valley 1110 (the river runs up the middle, fire on both banks);
  library 1110 (a clear back wall with the window and the lamp, shelves on both sides, an empty floor); vault 1109
  (the door centred, coin drifts on both sides, a lantern); mirror-world 1108 (the coolest of the four; all carry some
  amber at the sides); tower-top 1109 (the widest, flattest screen for the slide); tower 1109 (an amber dusk sky like
  the cover's); synthesizer 1110 (square on, no cast shadow).
- **Pop-ups:** crystal 1109 (square on, stepped base); gold hall 1108 (square on, clear paper layers); mirror 1108;
  glass 1108 (one clean wave, nothing else in the pane).
- **Figures:** Author 1109, bust 1110 (a strict profile, the face a dark shape), hand v2 1109 (palm down, five
  digits); Founder 1109, arms 1109, bust v2 1108 (the light comes up from under the chin), hand v2 1110 (v2 1111 has
  three fingers and 1108 is doubtful); Engineer 1109, shout v2 1110, salute 1108 (the hood is empty), candle 1109;
  hire 1111 (no features).
- **The stair:** the four v1 takes are flights and landings round a square well, not the brief's spiral, because the
  agent's prompt asked for that. v2 asks for a helix round a central column, seen from the steps.
- **Stair, proposed after v2:** 1109, the one take that looks up the helix (the camera climbs it in shot 7 and the
  Founder's party marches up it in 22); the other three look down the steps.

## 22. 2026-12-09 — Strokes follow the painting's lines; memory is capped by a watchdog (agent, after human interventions 15)

- **Flow from the painting.** `blender/brush_flow.py` takes the projected painting, finds the direction along its
  edges at every pixel (a structure tensor), traces short streamlines along them from a grid of seeds, and the set
  casts those lines from the projector onto the room and gives them to Brushstroke Tools as flow curves (the add-on's
  own mechanism: a painter's guide lines). Strokes then run along a shelf edge, down a spine, along a window bar, and
  each keeps one colour, so the lines stay drawn. Flat areas get no line and keep the add-on's default flow. Tested on
  one wall panel with and without (`scratch/bs/`): without, edges are a fringe of bristles; with, they are lines.
- **Flow on built objects** is straight lines along the form: wood grain along each board and up the post, along the
  page, out from the hinge on the pop-up's fan.
- **Smaller strokes, only where seen.** Wall strokes are 11 cm by 2.4 cm at density 70 on a finer copy of only the
  faces the shot's camera can see (`room_seen`); the rest of the room shows the bare painting, out of shot. Memory
  grows with about the square of the density times the area: the whole room at density 110 reached 36 GB.
- **The memory cap is a watchdog.** `systemd-run -p MemoryMax` was not enforced here: a run under a 22 GB cap reached
  37 GB. `scripts/capped.sh <GB> <command>` now watches the job's process tree and kills it past the limit or when
  the machine has under 3 GB available. Every heavy Blender run goes through it.
- **Two out-of-memory stops this session.** The second was the agent's own doing: Blender tests started while a
  ComfyUI batch was still generating, against the memory plan's one heavy job at a time. Nothing was lost (takes are
  resumable). The first, a restart at about 09:59, came after its batch had finished; cause unknown.

## 23. 2026-12-09 — M4: surfaces are painted flat-on and mapped to built geometry (agent, after human interventions 22)

- **The problem with one projected painting per set:** it is right from one viewpoint only. Anything the painting
  shows in perspective (a bookcase, the line where wall meets floor) lands on whatever geometry is behind it, and
  bends or slides as the camera moves.
- **The method for M4:** each set is built as real shapes (a round wall, a floor disc, bookcases with depth, a window
  in a recess, a stair of actual steps), and each surface gets its own flat-on painting: a stone wall seen straight
  on, a bookcase bay seen straight on, floorboards from above. These are generated with the cover and the set's
  picked painting as references, so the colour and brushwork match what the human approved, and mapped onto the
  geometry they belong to. Strokes follow each surface's own lines (`blender/brush_flow.py`), as approved in M2.
- **The picked set paintings** stay the design for each set (layout, light, palette) and the reference for its
  surface paintings; they are projected only where the camera never moves off their viewpoint (far backdrops: the
  valley, the sky).
- **Takes for surface paintings:** two each; the agent picks and shows the result in the set's orbit render, which is
  what the human approves at M4's gate. Any the human dislikes are made again.

## 24. 2026-12-09 — Repaint each shot's render and project it back onto its own geometry (agent; approved by the human, human interventions 25, 26)

- **Why the built sets read as CG** (human interventions 23, 24): the light is computed (smooth falloff, correct
  shadows, clipped whites) where an illustrator designs it in patches with coloured shadows; every stroke is the same
  size in the world, so strokes shrink with distance where a brush is one size on the board; detail is even
  everywhere; the bookcases are one painting eleven times and the wall one painting mirrored four times; every edge
  and curve is exact; the surface studies were prompted flat and evenly lit, so nothing in them is composed.
- **Why M2's look passed:** its paint was one composed painting with the light in it. Decisions 23 traded that for
  sound geometry.
- **The proposal, keeping both:** build the set as geometry (decisions 23, unchanged), render the shot's key frame
  plainly, have the image model repaint that render in the approved style with the layout kept (the render and the
  set's picked painting as references), then project the repaint from the shot's own camera onto the same geometry
  and stroke it along its lines as in M2. The paint is composed and lit by hand, and the geometry under it is the
  geometry it was painted from. Lighting in Blender is then nearly flat: the paint carries the light.
- **Test:** `repaint_library_test` (production log 40): take 1108 keeps the layout nearly line for line; take 1109
  moves the lectern. Takes must be checked against the render before use.
- **Limits:** a projection is right from its own camera and stretches as the camera leaves it; a move that reveals
  what the key frame did not see needs a second repaint from the move's end, blended. Repaints of neighbouring shots
  in one set can differ in colour (the two takes here do): each set needs one master repaint as a reference for the
  rest.

## 25. 2026-12-09 — M4's review files: key frames and a move per set, not orbits (agent; confirmed, human interventions 27)

- **Why:** with paint projected from a key camera (decisions 24) a set cannot be orbited: away from the key frame
  there is no paint. The orbit renders of the library and stair (production log 36–38) showed the geometry, which the
  human approved (human interventions 23).
- **Instead:** each set is reviewed from its repainted key frames (`review/m4/<set>_repaints.jpg`), the plain render
  each came from, and one move per key frame (`review/m4/<set>_repaint_move.mp4`). CLAUDE.md's orbit rule is reworded.
- **Rules that came out of the first two sets:** the key frame is the shot's first and widest view and the camera
  moves into it (behind or beside it nothing is painted: the stair's first climb started 26° before its key frame and
  smeared); the key frame is rendered on a wider lens than the shot (13 mm for a 22 mm shot on the stair); the clean
  plate is checked for the object really being gone (stair clean take 1109 kept the column).

## 26. 2026-12-09 — The exterior: the cover is the key frame, the land is a relief, a long move is re-keyed (agent)

- **The cover is not repainted.** The approved cover is the first key frame of shots 3–4, so the set is built to the
  cover's camera instead (`scripts/fit_cover.py`: a 35 mm lens on a square frame, the tower 45.9 m away and the camera
  10.3 m above its foot, the lectern's board and the orb's block from their painted corners) and the cover itself is
  projected. A clean plate (`ext_cover_clean`) gives the land and sky behind the tower, the lectern and the orb.
  The cover "rendered from the world's camera" (brief) is then frame 1 of that set through a square 35 mm camera.
- **The land is one height field** (the camera's hilltop with a brow, a dip full of trees, the tower's lawn, upland to
  the right, the river 8 m below the lawn), and each key camera gets a **relief** of the part of it that camera sees
  (`world_common.relief`): every vertex is one the key camera saw, so the projection has no unpainted ground. It is cut
  into bands by distance and each band's strokes are sized to the same few pixels of the key frame, so strokes grow
  with distance. Past 300 m everything sits on a sphere (far land and sky): no parallax is lost over a 25 m move.
- **What the key camera did not see** (ground behind a ridge) comes into view as the camera rises and moves in. A
  stretch of the ridge's paint over it reads as a fault, so the relief carries the far land on under each near edge
  and hangs a curtain there, edge-on to the key camera, that shows the far paint mirrored about the edge. A shallow
  valley hides less than a deep one: the river was raised from 30 m to 8 m under the lawn for that reason.
- **A long move is re-keyed.** The cover's 1440 pixels do not hold the tower close up, and the curtains grow. So the
  move is cut into phases, each with its own key frame: the earlier phase's projection is rendered bare from a camera
  on the path (square, 35 mm), the image model repaints that render with the layout kept and the detail sharpened
  (`repaint_ext_b` at frame 150, `repaint_ext_c` at frame 370), the repaint is given its source's broad colour
  (`scripts/match_plate.py`) and projected from that camera onto a fresh relief. Each phase starts on its key frame
  and moves into it (decisions 25); the phases are dissolved over 30 frames where they overlap. The clean plate
  behind the tower for a later key frame is the earlier phase rendered there without the tower: no image-model take.
- **Drift to watch:** each repaint is checked against its source by overlaying the source's edges. A repaint may add
  what its source did not have (the tower's shadow on the lawn at B, two bells in the belfry at C): these fade in
  over a dissolve. Accepted here; to be judged in the move.

## 27. 2026-12-09 — Projected paint is split by object, and its fit to the built outlines is measured (agent; human interventions 28)

- **Problem:** a repaint keeps the layout but never follows the built outline to the pixel. Projected from the key
  camera, paint within a few pixels of an outline lands on the wrong side of it: sky on the roof where the built roof
  is wider than the painted one, roof on the sky where it is narrower. Growing the clean plate's hole by a fixed five
  pixels only covered the second case, and only up to five pixels.
- **Decision:** `world_common.layers` replaces `room_plate`. From the key camera it ray-casts the outline of the
  objects in front, and within 28 pixels of it compares every pixel of the paint with the object's colours (carried
  out from well inside it) and with the background's (the clean plate; without one, the paint carried in from well
  outside). It returns two pictures: **front**, in which the object's own colours cover background-coloured pixels
  inside the outline and carry on past it, and **plate**, in which the clean plate also replaces object-coloured
  pixels outside the outline; without a clean plate the hole is filled from its rim instead of keeping the object's
  ghost. Objects in front are projected with the front picture, everything behind with the plate.
- **The check:** every run prints the share of the object that carried background paint and of the background that
  carried the object's, and writes `<plate>_fit.png` (magenta: background paint that was on the object; cyan: the
  reverse; white: the built outline). The fit picture is looked at for every key frame before its move is rendered,
  and a misfit wider than the band means the geometry or the take is wrong, not the paint.
- **Limits:** the filled bands are smooth colour until strokes cover them; edges inside one object (the eaves over
  the belfry, a near pilaster against a far wall in a set projected as one piece) are not checked.
- **The roof, refitted (same day):** the fit pictures of all three key frames showed the same band on the roof's
  right slope and a wedge under the eaves, so the misfit was in the set, not in the takes. `scripts/fit_roof.py` fits
  the roof's rings to the roof as painted on the cover (its outline taken from the cover against its clean plate):
  the roof turned 6° and moved a quarter of a metre left of the shaft's axis, the upper break drawn in; the pixels
  where the built and painted roofs disagree fell from 9,568 to 4,504 of 74,826. The finial was rebuilt to the
  painted one's height.
- **The roof's far half is not built for shots 3 and 4.** A camera below the eaves would see the underside of the
  far half of a round roof to either side of the belfry; the cover shows sky there. Rather than give that underside
  colours the cover does not have, the faces that face away from the whole move are left out, and the near eaves get
  boards underneath (the dark band with brackets the cover has above the belfry). The other exterior key frames
  (shots 6, 21) are repaints of their own renders and keep the whole roof.
- **A fault in the check, fixed before use:** the clean plate was first compared after its seamless match to the
  paint, which copies the paint itself outside the hole, so nothing painted past an outline could differ from it (the
  brackets' ends stayed in the sky as ghosts). The comparison now uses the clean plate matched in overall and broad
  tones only. `key_mask` no longer counts parts of an object that the land hides (a tower's buried foot).
- **Six sides, not eight (human interventions 29):** the refit above still assumed the eight sides of the cover's
  prompt. The picked cover has six. `scripts/fit_roof.py` now fits a six-sided roof to the outline and to the two
  painted hips either side of the middle face (read off the cover where they meet the upper break and the eaves).
  A regular hexagon cannot put both its hips and its eave tips on the painted ones from the cover's camera (the roof
  is painted with almost no perspective): the middle face is left free to be narrower than the faces beside it
  (it spans 50° instead of 60°). Result: 4,415 of 74,826 pixels disagree, the hips 4 px rms from the painted ones
  (a regular hexagon: 5,390 and 7 px, eaves short of the painted tips; the eight-sided roof: 4,504, with a hip where
  the cover has the middle of a face, so no built hip lay on a painted one). **Rule kept from this:** geometry is fitted to the picked picture
  and checked by overlay on its lines (hips, courses, edges), never taken from the words of the prompt that made it.


## 28. 2026-12-09 — A set is refitted to its picked repaint; what to put behind an object without a clean plate (agent; human interventions 29)

- **Problem:** decisions 24 assumed a repaint keeps its render's layout. Repaints of plain renders do not: the
  vault's pillars and lantern moved, the tower-top's arches came out unequal and its slide larger, the mirror-world's
  window larger. Projected on the first build, each put paint on the wrong object.
- **Decision:** after a take is picked, the build is overlaid on it and refitted before anything is projected:
  by a fit script where the shapes can be measured (`scripts/fit_roof.py`, `scripts/fit_arcade.py`, their results in
  `config/`), by hand from the overlay otherwise (the vault). A take the set cannot be refitted to without breaking
  another shot (shot 21's door: the tower itself painted wider) is rejected and retaken.
- **Clean plates:** a clean plate is used only if it paints the background as the repaint does. The vault's painted
  lower heaps, so heap geometry in front of a pillar's foot took wall colour; it is left out, and `layers` fills
  the gap from its rim. Objects that stand in front of the object in front (the heaps over the pillars' feet) are
  passed as hiders, so their paint is not treated as a hole.
- **A backdrop seen through openings** (the tower-top's night sky): a rim fill, one colour per row, or each
  opening's mean left a visible patch behind every column as the camera moved, because each opening's sky is shaded
  on its own, pale at its own sill. `world_common.rows_fill` keeps the sky where the picture is night-blue and the
  built wall leaves it open, and fills the rest opening by opening: beside an opening its own rows mirrored about
  its edge, above it its own head mirrored, below it the haze of its lowest full row.
- **Gaps in a relief:** `world_common.backdrop` puts the key picture on a sphere round the key camera, so a gap
  between the relief's bands shows the picture's own colour, not the white world.
- **The `layers` spill rule** now counts paint outside the outline as the object's only if it is nearer the
  object's colours than the clean plate's (`d_ob < d_bg`), so a clean plate that differs from the repaint cannot
  flag the background wholesale.
- **Clouds** are whole soft cards without strokes: strokes on cut-out cards broke them into flecks.

## 29. 2026-12-09 — Behind an object each surface carries on with its own paint; a mirror shows what lies behind it; the roof gets its back (agent; human interventions 30, 31)

- **The vault's pillars and its gold (human interventions 30).** Two causes, both the agent's. (1) The heaps were
  fitted to the repaint's gold line against the walls only; against the pillars they stood about half a metre higher
  than painted, so the paint of each pillar's foot landed on the heap in front of it and moved with the gold as a
  stone-coloured mound. `scripts/fit_heap.py` reads, down the two faces of each pillar the key camera sees, where
  painted stone gives way to painted gold, and adds a plane to the heap round each pillar
  (`config/vault_fit.json`; 1.5 to 2 cm rms left). The far pair of pillars was also measured again on its painted
  edges: slimmer (0.38 m) and 11 to 14 px to the right of the first fit. (2) Behind each pillar the plate was one
  fill from the gap's rim, a blur of wall and gold that read as the pillar melting into the heap.
  `world_common.own_plate` now gives the room and the gold each their own picture in those gaps: what the key
  camera saw of that surface beside the gap, carried on sideways into it (mirrored about the edge of what was seen;
  from above or below where that is three times nearer, as under a lintel). The gaps are where the pillars stood
  and wherever `layers` took pillar-coloured paint off the plate. Outside the gaps the plate is unchanged, so the
  coins spread over the floor still run unbroken across the heaps' edges (a first try that split the whole plate by
  colour cut a straight line along the meshes' edge).
- **The mirror-world (human interventions 30).** The repaint paints, in each recess, a chrome-framed mirror of two
  panes showing the white hall opposite and a burning land. As paint on the glass plane it all moved as one flat
  picture. Now: the land is found by its colours (warm and saturated, near black, or deep blue, against white and
  grey frames) and cut out of the glass plane, which keeps the frames, the mullions and the reflected white wall;
  the land is projected on a plane 0.7 m behind the glass, each pane's picture carried on past its edges
  (`rows_fill`), so it slides behind the frames as the camera walks. The floor is removed and the hall, its mirrors
  and the valley behind the window are built again upside down beneath it (`world_common.mirrored`): the key camera
  sees that copy exactly where the repaint paints the floor's reflection (by the agent's sum, the painted reflection of the window lies within
  about 20 px of 864 of the mirrored window), and the reflection then moves as one does.
- **Limits of the mirrors:** a true reflection of the far wall would lie 6.4 m behind the glass and slide by more
  than half a pane over this move, which the picture cannot supply; at 0.7 m about a sixth of what a near
  mirror shows is carried-on picture by the last frame (by the agent's sum, not measured), and it shows as a mirror
  image along the mirror's near edge. The wall
  mirrors as seen in the floor stay flat on their (mirrored) glass. The tile joints of the floor now lie on the
  mirrored hall, not on the floor.
- **The roof's far half (human interventions 31).** Decisions 27 left it out because the cover shows sky where its
  underside would be. Once the camera is below the eaves that reads as a roof with its back missing. The far half
  of the roof and of the boards under the eaves is now built as its own object, kept out of the paint split (no key
  picture shows it), and takes the near half's paint turned half way round the roof's axis (the six sides pair off
  across it). Phase A, keyed on the cover, is rendered without it (`far=0`), so the shot still opens on the cover
  as painted; it comes in with the first dissolve (frames 150 to 180), as the camera drops under the eaves.

## 30. 2026-12-10 — The paint split leaves a many-coloured, well-fitted object whole (agent; refines decisions 27)

- **What went wrong:** `world_common.layers` judges a pixel just inside an object's built outline by comparing it
  with the object's colours carried out from its middle. The library's lectern (white pages, brown board, a dark
  blue front edge) and lamp (brass shade, a thin chain) are of several colours, so their edges did not look like
  their middles; the split took them for background paint and carried the middle's colours over them: the lectern
  lost its front corners, the lamp its cap and chain.
- **Decided:** `layers(..., inside=False)` for such objects, once the fit picture shows the build on the painted
  outline: nothing inside the outline is taken off the object. Paint of the object found outside its outline is
  still taken off the plate. The default stays as it was for objects of one colour set against another (a tower
  against the sky, a column against a wall), where it was made for.
- **The check stays the same:** look at each key frame's `_fit.png` and at its `_front.png` close up, not only at
  the printed shares: the shares said 15 % here, and the fault was the split's, not the build's.

## 31. 2026-12-10 — Figures: bare cut-out cards, marching on the pulse (agent; open for the human)

- **A figure is its cut-out painting on a flat card** (brief: theatre flats, no rigs, no lip sync), shown as it was
  painted: emission through its own alpha, no brushstroke layer (the cut-out is already a gouache painting; strokes
  would smear hands and hoods at this size), no cast shadow (the walking takes carry a soft painted one at the feet).
- **Marching** is the card sliding along its path, one stride to each pulse of the bar grid in `timing/map.json`,
  rising a few centimetres between pulses and landing on them: the lockstep is the music's. All cards of a file are
  parallel where the camera holds still (shot 21), and turn to the camera where they pass close by it (shot 22).
- **Shot 22's framing** is the agent's choice: the stair is 2.2 m across, so a camera on it cannot hold a file of
  whole figures. The file climbs past the camera on a wider lens (15 mm, inside shot 7's 13 mm key frame): hoods,
  backs and boots going by in step, the Founder ahead and out of sight early.
- **Open:** whether single-pose cards are enough for the marches, or a second walking pose per figure should be
  generated and swapped on each pulse (two poses, still no rig).

## 32. 2026-12-10 — A walk in four painted poses; the roof's back from the first frame (human; method by the agent)

- **Decided by the human** (human interventions 32): the roof's far half is there from the first frame of shots 3–4,
  and a marching figure gets "3 or 4" walking frames, not one and not two.
- **The roof:** phase A, keyed on the cover, is now rendered with the far half too (`far=0` no longer passed in
  `scripts/m4_ext34.sh`). The world's first frame therefore differs from the cover painting under the eaves, to
  either side of the belfry, where the cover's painter left sky. This replaces the last point of decisions 29.
- **The walk is four poses over two steps:** 1 a stride (the figure's picked take), 2 passing (standing on one
  straight leg, the other shin trailing), 3 the stride with the legs changed over, 4 passing with the knee coming
  through. A stride is shown on each pulse of the bar grid and a passing pose between pulses, so each pose is held
  for about five frames. Still flat cards and no rig (brief): each pose is its own card, and one is shown at a time
  (`world_common.walker`, `step`).
- **How the poses are painted.** Asked for the picked take in another pose, in words (v1) or with a mannequin drawn
  by code as a second reference (v2), the image model repainted the take's own stride, or followed the mannequin and
  changed the figure's size, arms and cape with it. So the pose is built into the picture the model repaints, as the
  sets' key frames are (decisions 24): `scripts/walk_collage.py` keeps the take's own body above the hem where it is,
  paints its legs out and draws plain flat legs from the hip in the pose wanted; the model repaints that with the
  layout kept; the take's own body is then laid back over the repaint. Nothing above the hem changes from pose to
  pose, so only the legs move; the hip and leg lengths are fitted to the picked take (`check`), not assumed.
- **Pose 1 is repainted too:** the take's own legs are longer behind than in front and nearly black, so beside
  three repainted poses they jumped. All four pairs of legs now come from one drawn leg and one repaint; the take's
  own legs are kept for the figure standing as a single card.
- **Limits:** the arms do not swing (they are above the hem, and the near arm lies over the body); the four poses
  stand equally tall, so the card keeps the small rise between pulses it had as a single card (decisions 31); the
  cards still slide at an even speed, so a planted foot slips a little under a held pose.

## 33. 2026-12-10 — The walk worked out as eight poses with planted feet; the arms swing; a climb for the stair (human; method by the agent)

- **Decided by the human** (human interventions 33): the arms swing, and the faults the agent had listed are fixed:
  a held pose slid over the ground, the stair was climbed in the level-ground poses, the fourth pose differed
  between the two figures, shots 48 and 54 shared the Founder's raised arms.
- **Eight poses, not four** (the agent's choice; the human had said "3 or 4"): a foot stays planted under a held
  pose only if the card stops with it, and a card that moves on in four jumps to two steps (once in five frames)
  jerks. With eight poses each is held two or three frames and the card moves on by a quarter of a step at each
  change, by exactly as much as the hip goes forward in the drawing, so the standing foot stays where it is on the
  ground and the figure still moves evenly. The poses "boil" a little, as painted animation does.
- **The poses are worked out, not drawn by eye** (`scripts/walk_collage.py`): one walk cycle in numbers. A foot on
  the ground stays put while the hip goes forward at an even pace; the standing leg stays straight and the hip
  vaults over it; the heel comes up when the leg is at full stretch; the other foot swings through; the knee comes
  from the two lengths of the leg. Both figures get the same cycle, so no pose differs between them any more, and
  the same stride (0.48 m to a footfall), so a file stays in step.
- **The climb** is a second gait drawn for this stair: one step of `blender/set_stair.py` (0.172 m up, 0.367 m
  along at the figures' radius) to each footfall, the front knee lifted to the next step, the body raised early in
  the step. A card on the stair goes on and up with each change of pose and its standing sole stays on its tread.
- **The arms are the take's own,** not repainted (a repainted hand is a risk: malformed hands are a reject): each
  arm is cut out along a line fitted to the picked take by eye (`armcheck`), turned about its shoulder, and laid
  back, the far arm behind the body, the near arm in front of it and under the Founder's cape; the cloth under the
  near arm is filled in from the cloth beside it, mirrored. The near arm swings back as the near foot lands and
  forward as the far foot does, 16 degrees either side of straight down; the far arm shows only at the forward end
  of its swing.
- **Legs as before** (decisions 32): plain legs drawn in each pose under the take's own body, repainted by the
  image model with the layout kept, and the take's own body laid back over the repaint.
- **The paper rim** the Engineer's take is painted with is taken off the walking cards (`walk_cycle.py rim=1`) and
  off the salute, the hire and the shout (`scripts/derim.py`, now with a rule for a grey rim).
- **Shot 48 is the rows alone,** as the brief has it; the raised arms are shot 54's. The candle cards rock a little
  from side to side as they chant.
- **Limits:** a swung arm is the same painted arm turned, so its elbow does not bend and its light does not
  change; the cloth filled in under the arm is a guess; the stair's poses are drawn for one radius of the spiral.

## 34. 2026-12-10 — Strokes frozen before a move is rendered; the shout as a paper puppet; the Founder's and the Author's new views (agent; open for the human)

- **Strokes are frozen into meshes before an animation is rendered** (`world_common.render`, `bake=1`). The stroke
  layers are live modifiers, worked out again on every frame; in the library that made the render's memory swing
  between 18 and 22.5 GB on each frame, at the 22 GB cap, so a run passed or was killed by chance (shot 26 twice,
  shot 66 once: production log 61, 62). Frozen once at frame 1, the same render peaks at 17.0 GB and its frames are
  the same to within one level in 255 (frames 1, 17 and 33 of shot 66 compared). Rendering without keeping the
  scene between frames (`persist=0`) also holds the peak down (17.9 GB) but takes 12 s a frame instead of 4.
  The option is off unless asked for, so the earlier sets render as they did; use it for the library, and for any
  set whose render comes near the cap.
- **The shouting Engineers' fists go up on the shout** (`scripts/pump.py`): a paper puppet of the picked take, the
  raised arm in two stiff pieces, three poses. All five Engineers move as one, on the frames of the shouted words
  in `timing/map.json`: they are identical, and the joke is that they are. The alternative, three repaints of the
  figure with the arm lower, would boil and might not keep the figure.
- **Shot 26's "closer"** is the key frame's own view through a longer lens (30 mm) from a little nearer, over the
  lectern: the camera cannot pass the lectern without leaving what the key frame saw.
- **Shot 47's Founder stands beside the slide**, at the pool's edge, with his hand out to it, so every word of the
  slide reads; in the pool's middle he hides the words (as he does in shot 54, where his back is to the camera and
  the camera pushes in on his arms).
- **Shot 68, "the Founder and the Engineers"**, is the library's row with the stage Founder beside the lectern,
  his hand out over the book.
- **Picks, all the agent's and open to the human** (`config/picks.json`): the stage Founder
  `fig_founder_stage_s1110`, the Author in profile `fig_author_profile_s1108` and from the back
  `fig_author_back_s1108`.

## 35. 2026-12-10 — The book close-ups: the page's words clear of the strokes; cameras on the key frame's own lines of sight; both sides of the book equally thick (agent; open for the human)

- **Deviation from the brief (shot 19, "the thick, unread back half"):** in the picked painting of the book
  (`repaint_book_s1109`) both sides are equally thick, though its plain key frame had a thin read side and a thick
  unread side. A second batch asking for that in words (`repaint_book_thin`, 3 takes) gave loose curling leaves and a
  tilted lectern, and was not used. The build is fitted to the picked painting (decisions 28), so the book is open in
  its middle to the eye, at chapter one by its heading. Shot 19 still tilts down the unread side's stacked edges to
  the ribbon. **Open for the human:** accept, or have the key frame painted again until the read side is thin.
- **The open pages carry no brushstrokes.** Strokes on the page blotted its heading out (as they did the slide's
  small title), and lifting the heading 6 mm did not clear them. The stacks of pages have no top face; their tops are
  the page sheets, in bare paint, and the heading is ink over the sheet. The stacks' edges, the boards, the lectern
  and the floor are stroked as everywhere.
- **A close-up's camera stands on the key camera's own line of sight to what it looks at** (`along()` in
  `blender/set_book.py`), and its frame keeps the book's lines level. A camera moved sideways or lower saw past the
  lectern's edge and under its lip, where the paint is the lectern's own thrown on through (the floor showed a
  second lectern edge). Kept level with the floor instead, a camera that looks steeply down turns the page in the
  frame whenever it looks aside.
- **Behind the book** (decisions 29) the floor carries on with its own boards (`wc.own_plate`), and the lectern's top
  with its own wood, each row run from the wood at one side of the book to the wood at the other (`wood_fill`): rows
  mirrored from the narrow strips of lectern beside the book made stripes. This shows when the book is shut (shot 40).
- **The ribbon's tail** over the lectern and its lip is not built: it stays in the lectern's paint. Built 2 mm above
  the wood, it lay under the wood's strokes.
- **Paper theatre for what moves:** a page is a stiff sheet turning about the gutter (three turn in shot 5; the top
  one lifts under the Author's hand in shots 35, 64 and 77, with a soft shade on the page under it); the hands are
  flat cards lying on the page (the Author's rides the page as it lifts); the Founder's shadow (shot 20) is his
  hooded profile as a dark sheet that slides in along its own length; the slam (shot 40) is the read side swung over
  onto the unread side, landing on "spoilers!" (frame 11), the Founder's hand coming down flat with it. The shut
  cover is plain dark red.
- **The page's heading** is "CHAPTER ONE" alone (`config/sleeve.json` `page_5`), in the slide's uncial.

## 36. 2026-12-10 — What code makes and what the paint model makes in the later shots; moving things in bare paint; three shots share a key frame; the authors' names on the four books (agent; open for the human)

- **Made by code, not by the paint model** (production log 65): what has to be exact, in step with the music, or
  lettered. The crystal's windows (shot 36) light one by one in a fixed order; the constellations (shot 42) draw line
  by line; the number (shot 51) climbs frame by frame; the four books (shot 29), the page (shot 30) and the book's
  own cover (shot 72) carry words, and every word on screen comes from code. The loose coins (shots 28, 71) are cut
  from the vault's own repaint, so they are its paint; the coils' scales (shot 37) and the page under the turned
  one (shot 77a) are drawn by code in the painting's colours. Each has a check sheet in `review/m4/`.
- **The authors' names** are added to `config/sleeve.json` `books_29` beside the titles the brief gives: a real book's
  cover carries its author, and a title alone on a cover read as a mock-up. Plain type on covers of the agent's own
  design, no publisher's mark, no cover art (the guardrail for shots 29 and 30). The first of the four is a folded
  sheet, not a bound book. Open for the human: the names can come off again by emptying `author`.
- **The number of shot 51** has no label and no unit: the brief asks for "a number climbing on a banner" and names
  no words, and none is invented. It runs from 12 to 1,000,000,000 (`counter_51`), multiplying evenly, with a
  brushed line climbing under it, on the tower-top's cloth where the slide was.
- **Things that move are bare paint** among stroked surfaces: the pop-up cards, the books in the air, the vault's
  door leaf, its pour of coins and the coils, the rain of books. A stroke layer is worked out on a surface at rest
  (decisions 34), so a surface that bends, pours or tumbles would leave its strokes behind. They read as cut paper
  in a painted room, which the brief's paper theatre allows.
- **The vault's door opens on a passage that is built** (decisions 29: what is seen through an opening is built
  behind it), and the gold pours out of it as one surface rebuilt on every frame, coins riding it.
- **The dragon is two arches of scaled coil** that rise through the right-hand heap and sink again while the gold
  swells over them: no head, no eye, no claw (guardrail).
- **The hires are one cut-out** (`fig_hire_bare`), as the Engineers are: the eight in the row of shot 29, the one
  who catches the book in shot 30, the six who stand in the mirror hall in shot 38, the queue of shot 50.
- **Shot 29's row stands in the library**, along the key frame's own view of the room (`close=1 lens=24
  aim_z=1.72`): a first view down the row at an angle looked past what the key frame saw and smeared.
- **Shots 42, 69 and 72 are staged on shot 6's key frame** (the tower from below): the constellations on a sheet
  100 m behind the tower, the rain of books as tumbling boxes before and behind it, the gold light as a sheet of
  gold glass and a glow at the lens (a glow standing in the scene lit only what lay behind it). **Shot 50** is a
  slower pass through a stretch of shots 3 and 4's move (`sub=100,170,153`), the queue on the upland to the
  tower's right, where the cover shows open grass. **Shots 49 and 51** are in the tower-top room of shots 47 and 54.
- **Shot 16's glass rises through the page** and shot 39's voice rises out of the glass: both are cards that slide
  up, as a pull-tab pop-up does.

## 37. 2026-12-10 — The outside objects: Eevee, sleeves by code, the record's label and etching, the dead wax read slowly (agent; open for the human)

- **Plain renders in Eevee** for the six outside shots (production log 66): no projected paint, no strokes, a room
  with a table, two soft lamps. The brief asks for them plain so that leaving the story reads as leaving it.
- **The other sleeves in the bin are made by code** (decisions 36: no painted text, and nothing that could pass for a
  real album): plain shapes in a period palette, no word, no band. Eight painted fronts are added from the image
  model if they pass the checks. **The album's own front is the approved cover without lettering**, with only the
  library's call-number sticker (the call number the due-date card carries): a title set on the front would be a
  design of its own that nobody has approved. Open for the human: a lettered front, if wanted, comes from
  `config/sleeve.json`.
- **The label** carries the band, the album, its subtitle, "SIDE ONE" and "Chapter One 5:30", all from
  `config/sleeve.json`; no catalogue number, no speed, no rights line (none is in the config and none is invented).
- **The etching** reads the word the brief gives, then the track's name and the take, which are added to
  `config/sleeve.json` `etching_78a`: `THE TORMENT NEXUS SUITE: CHAPTER ONE` and `320986F5`, the first eight characters of the
  take's id on Suno (`docs/suno/clip.json`). A run-out etching is where a pressing's matrix number sits, and the
  take's id is this record's. Open for the human: either can come off by emptying the field.
- **The record turns slowly in the macro** (0.3° a frame while the word is read, then 1.3°): at 33⅓ turns a minute
  the etching would pass in a ninth of a second. Shot 78 before it and shot 79 after it turn at true speed; the cut
  to the macro is a cut to a different kind of looking. The view is at the record's front left, clear of the
  cartridge, which at the run-out covers the dead wax at the front.
- **The turntable has no marks**: a walnut plinth, a black deck, a plain platter and arm, a red cartridge body with
  nothing on it.

## 38. 2026-12-10 — The gatefold and its pop-up; shot 74 from frames already rendered; the props' picks; the price; two bells; what the prop shots leave out (agent; open for the human)

- **The gatefold opens like a lid** (production log 67): its gutter lies across the view, the near panel carries the
  library's pocket and card, the far panel the world as print. **The pop-up stands on the panel it is printed on**,
  so the card stays in view in front of it and the Author can stand "small at the edge of the gatefold" (shot 67)
  beside the card. A first build stood the world on the near panel, over the card.
- **The pop-up is the cover cut into sheets** (`scripts/gatefold_art.py`): nothing new is painted. The tower, the
  lectern and the crystal are cut where the cover differs from its clean plate; the land is the clean plate cut
  along three ridges. Shots 65 and 67 are typed W in the timing map and are rendered plainly in Eevee with the
  other objects: the pop-up is paper on a table, the world seen from outside. Open for the human: the look layer
  still treats them as world shots (`config/look.json` depth 1), to be settled at M5.
- **The lifted page of shot 64 is not blown back in shot 65**: the lectern in the pop-up is one flat sheet with its
  book open. Open for the human.
- **Shot 74 is put together from frames already rendered** (`scripts/pullback.py`): the Overture's move run
  backwards, from the belfry where shot 73 hangs to the cover, is the pull-back out of the world; its last frame is
  the cover, which is also the print inside the sleeve, so the world "flattens into the printed gatefold" in a
  dissolve between two pictures of the same thing. Nothing is stretched or re-timed in the music; the clouds and
  the land simply run backwards.
- **Shot 75's light goes down to a quarter** in the render; the edit's own grade (`config/look.json`, `outro`)
  takes it the rest of the way.
- **The props are the agent's picks** (`config/picks.json`), as the walk poses are. The crane the image model gave
  is a treadwheel crane, which suits the painted world better than a steel one; two stand by the tower and are
  laid from the foot up.
- **The price on the tags is `$9.99`**, the same on all four boxes (`config/sleeve.json` `tag_25`). The brief asks
  for price tags and gives no price; a tag without one read as a luggage label. It is the one thing on screen whose
  wording is the agent's. Open for the human.
- **Shot 25 has no shelf**: the four boxes stand in a row on the open book, the library's bookcases behind them,
  and close up into a row. A shelf of the bookcase would have had to be emptied of its painted books.
- **Shot 73 has two bells**, because the key picture has two, each in its arch. They are painted out of the
  picture (`scripts/unbell.py`) and hung as cards in the two openings, swinging against each other, one way in two
  pulses. The bell cards hang lower than the painted arches' heads: the built openings end where the lintel begins.
- **Shot 33 is one view** (the brief: "cut every 4 bars, or drop this shot if the Oath ends sooner"; it is 76
  frames in the take): the tower from below, three cloths let down one after another, the Founder a small card in
  the belfry's arch.
- **Two painted sleeves rejected** on the guardrails (production log 67), both the agent's reading: a scrawl that
  looks like a signature, and a lone peak.

## 39. 2026-12-10 — What an object leaves behind when the camera passes it; things added in front of a projected set; a reveal follows the object (agent)

- **An object the camera leaves behind, or that a shot hides, gets a wider hole in the paint of what stands behind
  it** (production log 68): 16 px past its built outline, not 5. A repaint never follows the build exactly, and what
  the painting has past the build (the lectern's corner, the book's pale edge) is right from the key camera and wrong
  from anywhere else: it lies on the land behind. Round the tower the hole stays at 5 px: the clean plate's clouds are
  not the cover's, and a wide ring of them round the tower would show in the first frame.
- **The curtain behind a ridge takes its paint from right at the ridge** (0.6 % of the picture's width, not 4 %) on
  the cover's key frame: the height field has a bank where the painting has open water, and paint mirrored from
  4 % away put sunlit water in a line across the dark water.
- **Anything added to a projected set hangs nearer than everything the key camera did not see through.** A set
  fitted to one picture has backs and far sides that carry the wrong paint without showing it (a hill's back carries
  sky); a card hung behind one of them is hidden by something that looks like nothing. Shot 42's stars hang at 36 m,
  just behind the tower.
- **A reveal follows the object, not the picture's rows** (`scripts/grow_order.py`): a thing that is built comes in
  along itself from its foot, so what hangs comes after what it hangs from.
- **The hires' cut-out is cleaned once more** (`fig_hire_tight`) and the two shots made with it are rendered
  again; shot 38 (the mirror hall) keeps `fig_hire_bare`: against the hall's white the rim does not show.

## 40. 2026-12-10 — A stroked frame before a stroked move (agent)

- **A change to a stroked set is tried on one stroked frame before the move is rendered** (production log 69). The
  bare tests (`strokes=0`, a minute each beside the queue) show geometry, paint and timing; they cannot show what a
  change does to the strokes' light. The plane under the land passed three bare tests and cost a quarter of an hour
  of wrongly lit frames.
- **The Overture's first 180 frames are replaced** though the human had seen and liked the move: the stain and the
  dashed line were faults the human had not been shown close up, and the rest of the picture is stroked as it was
  (same seeds). The frames as the human saw them are kept in `archive/m4/ext_s34a_stain/`. Open for the human.

## 41. 2026-12-10 — How the notes on the labelled stringout were read (agent; human interventions 35)

- **Note "36" is taken as shot 40.** Shot 36 is the crystal with its windows and has no hand or book; the book is
  shut in shot 40, where the hand only landed on the cover after it had closed. Open for the human: say if another
  shot was meant.
- **The right hand from underneath** (note 35) is given to every shot where the Author's hand turns or holds the
  page (35, 64, 77, 77a). In 76 the hand rests on the page, as the brief has it, and is the same right hand.
- **The bells are in the world from the first frame** (note 4). The first frame of shot 3 therefore differs from
  the printed sleeve by two small bells in the belfry (about 20 px tall at 960×540). The other way round, no bells
  until shot 73, would have left them appearing there and gone again in the pull-back. Open for the human.
- **More angles on the march** (note 22) are cuts inside the one key frame, on the pulse, not new paintings: wide,
  low on the boots, from above.
- **Pamphlets** (note 72): a thin cover with a few leaves, seen open as they fall; the cover is still the album's
  book's (`book_album.png`).
- **The level of detail** is taken to be worst where a close shot enlarges a wide painting behind sharp cards, and
  is answered there with a second key painting from the close camera, as the note suggests, not by softening the
  cards. The sets' wide shots are left as they are.
- **A split must not take openwork for background** (`wc.layers(sure=)`), nor a pale top for a pale floor
  (`inside=False`): two more cases of decisions 27 and 30. Check the `_front.png` of every object with holes in it.
- **A card seen from a metre away keeps its picture's own soft edge** (`wc.CARD_COVER`).
- **Another project's jobs were running** when the second batch of stills was due. The batch script's check was
  left in force and the batch waits for the machine (`scripts/wait_idle.sh`).

## 42. 2026-12-10 — The close key paintings: what was chosen (agent; human interventions 35)

- **Which shots get one:** the library's close shots on the lectern (10, 12, 14, 16, 23, 25, 27, 36, 39: one key
  from 1.85 m at 32 mm), the close pan of shot 29 (its own key along the row), shot 30 (the shelves) and shot 62
  (the Author's bust). The wide shots keep the wide painting. Other sets were looked at and left: their close shots
  enlarge the painting less than twice.
- **Takes are picked for the wide painting's stone, not for sharpness**, and then given its broad colour
  (`scripts/match_plate.py`): a sharper take with a cooler wall would trade a jump in detail for a jump in colour
  at every cut.
- **Stroke size follows the painting's scale as far as memory allows:** half-size strokes on the close key need
  four times as many and passed the 22 GB cap; `sl=0.7` is used there. The other keys take the finest of a short
  ladder that renders under the cap (`scratch/notes_tests3.sh`).
- **Shot 62 is a zoom, not a push** (production log 80): the image model would not paint the book out of that key,
  and a camera that stays where the key camera stood uncovers nothing.
- **The stair's treads** take a repaint with worn stone (note 7 said "texture on the center": read as the column,
  which has its own painting now, and the treads in the middle of the frame, in case those were meant). Shots 7
  and 22 share it.
- **Shot 40's shut book** shows the album's book's back board, code-made, in place of a flat slab.

## 43. 2026-12-11 — How the second set of notes was read (agent; human interventions 37)

- **22, "more angles of the people":** the cuts between three camera angles are taken out again (one view, as before
  the first notes) and the climb is drawn in sixteen poses instead of eight (gait `climbx`: the eight picked poses and
  an in-between after each), so a pose holds for about one frame in place of two or three. Read from the first
  notes' "add walking frames … so it's not as jarring". Open for the human: say if views of the figures from other
  sides were meant (front, back), which would be new paintings of each.
- **35, 64, 76, 77, 77a, "face the hand the other way":** the right hand palm up: its fingers under the page's outer
  edge, its thumb over it, as a page is lifted to be turned. Before, the back of the hand was up with the fingers
  under the page, which no hand does.
- **48, 49, 54, "cross out the 'don't'":** struck out on the slide in those three shots only; shot 47, where the
  Founder first shows the cover, keeps it whole (the note did not list it). Shots 51 and 52 show the counter and
  the belt, not the cover. **"Check for painting depth"** was first read as a check that the strike, the cover and
  the cloth lie in one plane; the human then said what was meant (human interventions 38): the things placed in the
  scene are finer than the painting behind them, the synthesizer most of all. Answered as in the library
  (decisions 41, 42): the tower top gets a key painting at the shots' own size (the shots are taken at 18 mm from
  where the 14 mm key camera stood, so the middle of the picked painting is repainted at 2048×1152 and thrown from
  there, with strokes as much finer), every tower-top shot is rendered on it so that no cut changes the paint,
  and the synthesizer is painted again in the room's own hand and, standing still, is brushed as the room is.
- **10–17 and 31, "pushed to the left, the card on top to the right":** made as a trial beside the cut as it is
  (`review/m4/split_trial_a.mp4`, `_b.mp4`), not put into the stringout: the due-date card stays at the right from
  the first stamp of a run to the shot after its last, the pictures cut beside it, and each picture is held on its
  last frame, drifting slowly, while its stamp falls (the stamp shots had no picture of their own). "And similar" is
  read as every stamp cut inside the world (11, 13, 15, 17, 31); the later stamp runs are to follow the same way
  if the trial is liked.
- **29, 30, 72, pamphlets:** built as the few sheets they are (`wc.booklet`), not as cards or boards: a tinted paper
  cover stapled round two leaves, limp, held turned so its edge shows. "CHAPTER ONE" is printed under each title:
  it is what the hires were handed, and it tells a pamphlet from the book at a glance. Shot 72 is rendered in three
  looks for the human to choose from (thin paperback, stapled sheets, spiral-bound); the stringout carries the
  paperback until one is chosen.
- **28, 71, "the gold … looks CG":** the pour is painted with soft dabs in the painted heap's own colours, darker
  toward the floor, with a ragged rim, and fewer, smaller loose coins that sink into it; no outlined coin anywhere
  on its surface.
- **50, "the queue looks robotic":** nothing in the queue is even any more: gaps, heights, builds, shades, the
  moment each one steps, who misses a turn, how each sways. The figures are still one cut-out.
- **52:** the box is built (four walls, a bottom, flaps) from the picked box painting's own faces, and the crystals
  fall into it and pile up; before, it was one card with a second card for its front wall.
- **73:** the arcade round the two bell arches is built as a wall in front of the bells, cut open where the
  painting has its openings; **73–74:** shot 73 opens its lens out to the Overture's own last framing and its bells
  come to rest, and shot 74 starts from that frame; **8–9:** shot 9 starts where shot 8 ends and carries the move on.
- **A slip of mine:** the first sixteen-pose collages hid a knee lifted above the tunic's hem (the code tested for
  the gait's name, `climb`, exactly). Found before any take was used; the collages were made again and the eight
  takes made from the faulty ones are in `archive/m4/notes4_climbx_v1/` (production log 86).

## 44. 2026-12-11 — The second notes in Blender: what the tests decided (agent; human interventions 37, 38)

- **The tower top's close key is set into the wide one.** Decisions 43 planned to throw the close painting from an
  18 mm key camera. Tried bare, a moving shot looks past its edge and the paint smears there. The close painting is
  therefore laid over the middle of the wide painting enlarged to its scale (`scripts/key_inset.py`) and thrown
  from the wide key camera as before: the detail is where the shots look, and a move finds the wide painting's own
  paint in the margin. All six tower-top shots are rendered on it.
- **The arcade is fitted again, and its capitals for the first time** (production log 87). The faults were there in
  the renders the human saw; finer strokes would have shown them. Changing the fit changes every tower-top shot,
  and all six are being rendered again anyway.
- **The synthesizer** is the repainted one, brushed at 0.3 of the room's stroke size. Bare it is cleaner and keeps
  its keys; brushed it has the room's edge. Open for the human: say if the bare one is wanted
  (`renders/m4/towertop/k49b_f0154.png` beside `k49a_f0154.png`).
- **The Engineers and the Founder keep their cards.** On the finer room they no longer stand out as the synth did;
  where shot 47 pushes in to twice the size, the room's strokes are still broader than the Founder's own paint.
  Not repainted: every pose would be a new painting, and the note named the synth.
- **The pour (28, 71)** stays a code-made surface with the heaps' own stipple, now at their size, lumpy and shaded
  as a heap is. A painted pour would be one picture per frame; the image model does not hold a shape from one
  frame to the next.
- **Pamphlets in hand (29)** are turned with their fore-edge toward the camera, 28 degrees, so the leaves show
  behind the cover; the title is still read. In shot 30 the one pamphlet is seen nearly face on, as its cover must
  open toward the camera.
- **Shot 52** is framed wider and further right, so the built box is whole in the picture: the note asked to watch
  the box, and half of it was out of frame.
- **Shot 76's hand** waits under the page's edge, palm up, where the earlier hand lay on the page: it is the same
  hand as in 77, which lifts from there.

## 45. 2026-12-11 — How the third set of notes was read (agent; human interventions 39, 40)

- **22, "more angles of the people themselves":** the camera stays one view (human interventions 38), and the
  figures are what turns. On the winding stair the camera sees each climber from every side in turn, and each
  was one profile card. Each climber now has three sets of cards, all in the same sixteen poses of the one climb:
  from behind, from three-quarters behind, and the profile there was. The set works out, frame by frame, from
  which side the camera sees each figure and shows the nearest of the three (behind up to 22.5 degrees off,
  three-quarters up to 67.5, the profile beyond), mirrored when the figure heads off to the left. A figure coming
  toward the camera still shows its profile: no front view is made, as the note is about figures walking away,
  and a front view would need a face inside the hood. **Open for the human.**
  - *From behind* the poses are made by code from one take: a climb seen from straight behind is the two lower
    legs going up and down under the hem, so each of the take's own legs is slid up by what the climb's own
    numbers say. Sixteen paintings by the image model would each differ a little and flicker.
  - *From three-quarters behind* the legs also cross the picture, and code cannot paint that: the legs are drawn
    as flat shapes and repainted with the layout kept, pose by pose, as the profile climb was (decisions 33).
  - The arms hang still in the two new views; in profile they swing. Seen from behind a swing is small.
- **26, "put the 'chapter one' page on the book":** the heading that shots 8 and 9 show in close-up lies on the
  lectern book's right-hand page in shot 26, where the Engineers shout it. It reads the right way up to the
  camera, which looks at the book from its foot: the lectern slopes toward the camera in this set. The book's
  two page tops are bare sheets in this shot, as words from code never lie on a stroked surface. The library's
  other shots keep their blank book: the note named 26, and in each of them something else lies or stands on the
  book (pop-ups, the hand). **Open for the human** whether the heading should be on the book throughout.
- **29, "split this into two cuts":** the shot keeps its ID and its 89 frames and has a hard cut inside it, on
  the pulse at frame 26: 25 frames wide while the pamphlets fall into the hands, then 64 frames close on the
  titles, passing slowly along the row of four. Before, the zoom took 58 frames and the titles had 31.
- **35, "the page is cutting into the hand":** it was the brushstrokes of the page stack's fore-edge, which stand
  5 to 18 mm proud of their surface and came up through the hand lying level with the stack's top; the page
  itself was clear. The page now stands 3 degrees off the stack from the shot's start, and the hand, which rides
  on the page's hinge, goes in above those strokes. The same in 64, 76 and 77, which show the same page and
  hand; 77a starts at 34 degrees and is unchanged.
- **47, "animate crossing out the 'don't'":** the two passes of the strike are drawn on one after the other, six
  frames each, on the two pulses after the sung line ends ("Inspired by a classic."): the line is the excuse, and
  the hand that strikes the word comes after it. 48 opens on the slide already struck, as before.
- **50, "this needs shadows":** read as the queue of figures on the lawn, which stood on the grass without any.
  Each has a shadow of its own shape lying away from the low sun, with a soft patch at the feet. The shadows are
  sheets that darken the paint behind them, seen by the camera only: the set has no lamp, as the paint carries
  the light (decisions 24).
- **52, "the box is clipping into the tower":** the built box's far corner and flaps stood inside the parapet.
  Belt and box are smaller (1.1 m from 1.3) and stand nearer the middle of the floor; the set refuses to render
  if the box comes within 0.18 m of the wall.
- **"split trial is good, go with that":** the stamp shots (10 to 17 and 31) take the split layout: the picture
  in the left half, the due-date card in the right, each stamp landing in its turn (`remotion/src/SplitTrial.tsx`
  is the trial; M5's animatic builds it in). The M4 stringout keeps its slates for these shots, as it shows the
  world's renders and the trial showed the layout.
- Nothing was said of shot 72's three looks or of the synth: the paperback and the brushed synth stay in the
  cut, and both stay **open for the human**.

## 46. 2026-12-11 — Shot 50's shadows follow the sun the cover shows (agent; human interventions 41)

- Decisions 45 laid the queue's shadows to the camera's right by eye, after the shade the cover paints at the
  tower's foot. The human asked that they be "consistent with where the sun is shown to be". The cover shows no
  sun, only its glow: the sky is palest at the horizon just left of the tower. The sun is taken to have set
  there, and every shadow runs straight away from that bearing: toward the camera and a little to the right,
  three figure-heights long and fading, as a sun at the horizon throws them.
- The same bearing serves every exterior shot, as the world has one sun; only shot 50 has figures on the lawn so
  far.
- **What the painting itself does not follow, left as it is and open for the human:** the cover lights the tower
  from the front and paints a short shade at its foot on the right, as painted towers are; with the sun behind
  it the tower would be dark toward the camera and throw a long shadow down the lawn. The figures' shadows
  follow the sun; the cover is the approved picture and is not repainted.
- Shot 52's camera goes in less (`push=0.07` from 0.12): with the belt nearer the middle the box's foot stood on
  the picture's lower edge at the end of the move.

## 47. 2026-12-11 — The fourth notes: the hand under the page; M4 passed; how the animatic is put together (agent; human interventions 42)

- **"35/64: page is still cutting through the hand."** The third notes' fix (decisions 45) took the fault to be the
  brushstrokes of the page stack coming up through the hand, and they were; but the picture still read as a page
  passing through a hand, because the hand went in up to the web of its thumb: the page's straight edge ran across
  the palm with the thumb lying on top of the page. Now the fingers alone go under, short of their roots
  (`hand_anchor=0.205,0.68`): the palm and the thumb stay beside the book and nothing of the hand lies on both sides
  of the page. The page shades the fingers at its edge (`hand_shade`, a sheet the hand's own shape that darkens it
  for 6 cm from the edge, read in the page's own frame so it stays at the edge while the hand slides in), and it
  starts to lift on the frame the fingertips come under it rather than after the hand has come to rest.
- **76, 77 and 77a share the hand** and are rendered again with it, so the page turn reads the same wherever it is
  seen, though the note named 35 and 64 only (the agent's choice; the old frames are in
  `archive/m4/notes4_before/`). The thumb no longer lies on the page (decisions 43 put it there); its card stays, as
  it keeps the thumb over the book's edge.
- **M4's gate:** "everything else is fine (as far as I can tell at this quality) for you to keep going" is read as
  M4 approved with this fix, and M5 begun without another gate for it. The open choices of decisions 37 to 46 were
  not objected to and stand as they are in the cut (shot 72 as the paperback, the brushed synth, no front view of
  the climbers, the cover's own lighting); they can still be changed at M5's gate or M6's.
- **The animatic (M5)** is `remotion/src/Edit.tsx`, rendered at 960×540:
  - W and O shots are M4's moves as they are (`scripts/m5_stage.py`; they were rendered at 960×540, the animatic's
    size, so M5 needs no Blender of its own beyond fixes).
  - **The stamp shots** (11, 13, 15, 17, 31) take the split layout as tried (`config/split.json`): the picture
    before each is pushed left and holds its last frame with a slow drift while its stamp lands on the card at the
    right; the card comes in with a run's first stamp and leaves as the shot after the run begins. The pop-ups have
    come to rest by then, so a held frame loses no action; a camera that keeps moving through the stamp is left for
    the finals (M6), where every shot is rendered again in any case. Open for the human at M5's gate. The last
    stamp (81) is the card alone, full frame, as in M2. The sung line's caption moves under the picture while the
    card is in.
  - **Dissolves** where the brief names them (78a into 78b, 82 into 83): twelve frames, from the cut on.
  - **78a's gloss** ("Hindi and Urdu: listen.", `config/sleeve.json`) is a caption in the captions' type, italic,
    on while the etching's first word is in the picture (frames 22 to 58 of the shot).
  - **The capture (78b, and under 78c's highlight) is still a labelled grey stand-in:** the Suno page must be the
    human's real capture and is not recreated. The highlight boxes of 78c sit where `config/look.json` puts them
    and are fitted to the capture when it arrives.
  - The non-musical sounds are still the code-made placeholders of decisions 6.

## 48. 2026-12-12 — How the animatic's notes were read (agent; human interventions 43, 44, 46, 47)

- **"Not a huge fan of character shaking seemingly to indicate singing -- keep them still."** A figure moves only
  when the story moves it. The rocking is off wherever it stood for singing: the Author in 9 and 18 (`fig_sway`
  dropped), the Engineers with their candles in 48 (`sway=0`), the queue in 50 (`queue_sway`, now off unless asked
  for). Walking, climbing, the pumping fist, the page-turning hand and the raised arms stay: they are the story.
- **"Burned captions are hard to read … on a page that's turned for the next line"; "make the paper … bend."** The
  sung line lies on a pad of paper at the foot of the frame, in the book's type, dark on cream; each next line is
  the page under the one that turns away. The turning page is cut into strips that each turn a little further, so
  it bends from its bound edge as a leaf does. The pad leaves in the gaps between passages. Where a shot carries
  its own words the pad is off.
- **1–2, the sleeve's grade before there is a sleeve.** Shots 1 and 2 (the bin, the hand finding the record) are
  shown plain: no ring wear, no print finish. The printed look begins where the cover fills the frame.
- **3 and 50, the sun.** The human: "it looks like the sun is implied to be off-camera to the left", and of
  decisions 46's bearing (straight behind the tower), "I got the shadow direction wrong, you had it right before".
  So decisions 46 is withdrawn and decisions 45's reading stands, now stated as a bearing: the cover lights its
  tower from the left and shades its foot to the right, so the sun stands off the picture's left edge, 50 degrees
  left of the cover camera's line of sight; shadows fall to the right and a little toward the viewer, about one
  and a half figure-heights long. One world, one sun: any shadow added to the tower's scene in any shot runs from
  that bearing (`set_exterior.py shadow=`), and the set prints where the sun lies across the picture. **Only shot
  50 has added shadows**; shot 3 is the cover itself and has none added, so nothing in it changed.
- **22, feet in the steps.** A climber is a flat card; where a trailing foot hangs lower than the tread the card
  stands on, the step in front cut it off. The card now hangs 0.3 m nearer the camera and is made smaller by the
  same measure about the camera (`near=0.3`), so the picture of it is unchanged but nothing of the stair stands in
  front of its feet. One camera view, as before (human interventions 40).
- **30, "books in bookcase are torn, likely repainting geometry error".** It was: the close key's reference was
  the wide painting seen from the close camera, and on the left bookcase's two low shelves the wide camera had
  looked down on the books' tops, so each top stood half a book to the left of its spine; the repaint kept the
  step. The two rows are set straight in the picked repaint itself (`scripts/straighten_books.py`: each scanline
  slid along the shelf until its colours lie over the spines), rather than asking the image model again: the
  books stay the ones that were approved, and the fix is exact.
- **43–45, "put these atop the painted sky instead".** The words lie on shot 42's last frame, held: the same sky,
  the same constellations, so the three shots read as 42 carrying on. The lettering itself (gilt uncials from
  code) is unchanged; the note was read as being about the sky ("the code-written one doesn't match visually").
  Open for the human if the letters were meant too.
- **46, "see about putting this on the actual staircase instead".** Shot 46 is now a rendered shot of the stair
  (type W; 59 W shots, 22 K): the five letters of the sung word stand one to a step, each rising out of its step
  in turn while the camera climbs behind them, the initial in its bordered square nearest. The letters are cards
  made by code (`scripts/chant_letters.py`), bare, on the stroked stair.
- **47 and the other tower-top shots, "the stairwell is bleeding onto the floor around it".** Two things were
  found. (1) Geometry: the repaint's kerb is 0.30 m wide and was built 0.16 m wide, so the outer half of the
  painted kerb lay on the floor and slid over it in every move; the kerb is refitted (`KERB_W`, measured by laying
  the key camera's rings over the painting). (2) Paint: on the well's side of the room the repaint carried the
  well's violet stone over the parapet and left the floor beside the kerb a dark smear without boards. The room is
  round, so each such point of the parapet and floor takes the paint of the point that mirrors it across the
  room's middle, read through the key camera (`scripts/room_even.py`): each surface carries on with its own paint
  (decisions 29), without a new repaint. The well's own wall, the kerb and the steps keep their paint.
- **52, "keep the graph on here".** The cloth keeps the last picture of 51's climbing line and number while the
  crystals go into the box.
- **72, "make the pages flap".** Each falling copy opens and closes in its own time, the cover widest, each leaf a
  little behind the one before; the copies fall where they fell.
- **77a, "early Photoshop drawing filter".** The drawing on the last page is now a pencil drawing made by the
  image model from the picked cover (the tower, the hills), with its paper removed and laid on the page by code.
- **78, "record player is gray box -- add detail"; "use the track's actual audio".** The deck is built as one: a
  walnut plinth on feet, a brushed plate, a platter with strobe dots and a lamp, speed buttons, a start switch, an
  arm with its bearing, weight, anti-skate dial, cue lever and rest. The record's surface is the master itself,
  wound as a groove (production log 96): its relief and its sheen both come from that map. The needle rides the
  run-out groove that the etching shows.
- **79, the arm.** It lifts off the record first (the cue lever), then swings out and is lowered onto its rest.
- **The margins.** The human's four notes are taken together: the lines are the book's text (so no caption pad
  there), the drawings are generated pictures drawn on in pen order (the picture itself, uncovered in the order
  a pen would take its strokes, keeps the hand of the drawing; paths redrawn by code from it would not), 59 is the probe of the series, 61's hopper holds the cover's tower and hills.
- **The capture (human interventions 47).** The page alone is shown: the recording is cropped to the page, so the
  browser's bars and the player's bar (an account's name, a profile initial, another tab's title) are not in the
  picture and nothing needs blurring. 78b is the recording at its own speed; 78c holds one frame of it, in which
  both phrases stand, and lights them with a marker's stroke. The other songs listed on the page are the creator's
  own, published ("Effective Immediately is already published, so there's no issues revealing it again here").
  The page is seen without print finish: it is a screen, the one thing in the video that is not printed matter.

## 49. 2026-12-12 — How the second animatic's notes were read (agent; human interventions 48 to 50)

- **46, "put the 'SCALA' on the wall instead so it actually reads left to right … on the inner wall so it's also
  going up … make it so that the outer wall is only visible from the inside or remove it entirely for this shot
  only".** The stair rises counter-clockwise. Seen from inside, on the outer wall, a word that reads left to right
  goes down the stair; on the column's near side, seen from outside the well, left to right is up. So the shot is
  now taken from outside, with the near side of the outer wall left out for this shot only (the human's
  suggestion), and the word stands on the column (the "inner wall"), one letter over each of five steps, each a
  riser higher than the last. That needed a key frame of its own (the old paint only covers what the inside camera
  saw): plate, repaint, projection, as for any set. **A limit that comes with it:** at the column the stair climbs
  a riser (17 cm) for every 16 cm round the stone, so the word runs up at about 45 degrees and it is its height
  that fills the frame; the letters are as large as that slope lets five of them be (about a ninth of the frame's
  height each). The letters carry a soft shade under them because gold on honey-coloured stone read weakly. The
  earlier shot (letters on the steps, from inside) is archived, not deleted.
- **49, 54, "still seeing part of the staircase drawn onto the floor"; "also behind the stairwell (by the
  projection screen)".** Read as: in every tower-top shot, no floor board or parapet stone may carry paint that
  belongs to the kerb, the newel or the well. The cause was not the repaint this time but the projection: paint
  goes through an object onto what it hides. The floor and the parapet now have a plate of their own in which
  every hidden point takes its paint from its mirror point across the room's middle (the room is round and its
  painting near enough symmetric), which is decisions 29's rule (each surface carries on with its own paint behind
  an object) applied to the room's own floor. All six tower-top shots were rendered again, not only the two named.
- **50, "the tower needs the shadow too".** The tower throws a shadow by the same sun and the same rule as the
  queue's figures (decisions 48: one world, one sun): its own outline, laid along the ground to the right and
  toward the viewer, 1.4 times its height long, so most of it runs out of the picture. Shot 3 (the cover itself)
  is unchanged: the cover's painter already shaded the foot.
- **56–57, "smooth the transition".** Read as the camera: 57 began again at the page's resting view while 56 had
  ended closer in. 57 now carries on from 56's last view. If the human meant the drawings' change instead, that is
  still open.
- **61, "see about animating the gears (might need to use the video model?)", then "if you run the whole thing
  through the video model it might be able to visibly grind the world too".** The whole drawing goes through the
  video model (LTX-2.3, image to video, the drawing as its first frame); the pen still draws it on in pen order
  first, and still takes it away in 63, where the clip carries on. **This is the one place in the edit where a
  video model's frames are shown.** It stays inside the brief's rules: it is a drawing in the book's margin, not
  the painted world; nothing in it is lettered; takes were rejected for changing the mill or the view; what the
  model added by itself is written down (production log 101). The code-made dust is dropped: the clip pours its own.
- **73, "the bells' mounting bars should not be moving with the bells".** The bell's cut-out is split by code into
  the beam with its straps (still) and the bell with its crown (swinging about a pivot just under the beam), not
  asked of the image model again (decisions 36, 48: an exact mend is made in the picture by code).
- **79, "the tone arm is still clipping into the record".** The last report said the arm now lifted off the
  record; it did not: it dipped into it. The cause was the arm's rotation order, not the amount of lift, and it
  also tilted the arm in shot 78, so both were rendered again.
- **"Cut 84 entirely; that's more for the video description."** Shot 84 is retired (its ID is not used again); its
  sources stay in `config/liner.json` for the description, which M7 writes. The brief's shot list still shows it:
  the brief is the human's document and is not edited for this; `config/shots.json` records the retirement.
- **"Add the 'Derivative Work' screen at the end with socials like the others in the series."** A new last shot,
  **85** (not a reuse of 84), 5 s: the series' name and the two addresses the sibling projects' end cards show (the
  channel and the code), read from `config/sleeve.json`. It is set in this record's own back-cover design, as each
  sibling sets its end card in its own look. It is plain type from code, not a logo. The edit is now 392.96 s
  (song time + 8 s still holds up to the run-out; the tail after the music is 15.5 s shorter).

## 50. 2026-12-12 — How the third animatic's notes were read (agent; human interventions 52)

- **The sticker's words** are three lines, "AI-generated satire / directed by / Derivative Work", in the sleeve's
  typewriter face, on both stickers: the one printed on the album's front (shots 2, 65) and the one the look lays
  over the picture (3, 74, 75, 80 to 85). The call number that the album's sticker carried stays on the due-date
  card. Both stickers are larger for it.
- **"Subpixel layout throughout"** is done by how the layer is drawn, not by rounding: see production log 103.
  Every slow move and zoom of a layer with type or a picture goes through `smooth()`.
- **63 "can eat into 64 a bit":** 16 frames, two thirds of a second. 64 keeps a second and a half, enough for the
  hand to come under the page and lift it; the cut used to fall on the chime and now the chime rings over the
  finished roadmap.
- **"Page turn audio" is read as the chime** that is added at the two page turns (shots 34 and 64); the paper's
  own sound is in the list of sounds for the human to record. The notes: C, A, G at the first (with the band's
  own line there), D, B, G at the second (the G chord coming down to its root). Both end on G, the note the bass
  holds at both places, and both go up a sixth and come down, so they are heard as one figure. The take's own
  bells before "Chapter One." and at the end are not touched. The human chose A, G, D by ear at M1 from three
  pieces of the stem (human interventions 9); a sampler can play what the chords ask for, which is what this
  note asks. For the human's ear: `review/m5/chimes.mp3`.

## 51. 2026-12-12 — The record's groove as a stereo cut, and the arm's cradle (agent; human interventions 53, 54)

- **What was wrong:** the groove was one line that swung sideways with the sum of the channels, its width following
  their difference: from close by, a waveform drawn on the record. A record's groove is a V whose two walls are
  cut at 45 degrees by two coils at right angles: the wall on the spindle's side carries the left channel, the
  wall on the edge's side the right.
- **Now** (`scripts/record_grooves.py`): each wall's top edge is moved by its own channel. Where the channels agree
  the groove swings sideways as before; where they differ it widens and deepens or narrows, and its two edges are
  no longer parallel. What moves the walls is each channel as a lathe is fed it (even to 500 Hz, falling above,
  nothing over 1.5 kHz: finer notes are finer than the map). The maps are four times as fine (16,384 × 8,192: a row
  is 10.5 micrometres) so that a wall is some seven rows wide. The groove is cut wide and loud, a third of the way
  from turn to turn where the track is silent (0.04 to 0.33 mm across, median 0.15 mm, the turns 0.23 to 0.58 mm
  apart, never less than 0.12 mm of land between two turns: the script checks). That is wider than a long-playing
  side's groove and about what a twelve-inch single's is; the track is five and a half minutes on a twelve-inch
  side, so there is room, and the walls can be told apart in the macro.
- **The reflection:** a third map (`grooves_walls.png`) says for every spot which wall it is and how that wall
  turns to the light along the groove, which is its own channel's slope there. In `blender/set_objects.py` the
  wall that faces the light is bright and warm and the other takes the window's blue, at 0.42 of it; a wall faces
  away from its own side of the groove, so the two change places from the half of the record toward the light to
  the far half. The land between is black from close by. From across the room a groove is finer than a pixel, and
  the walls run together into the grey bands of the loud passages (the small gloss map, as before), faded in with
  the camera's distance between 0.22 and 0.6 m.
- **Not done:** which wall is which cannot be read off the picture; nothing is lettered there. The relief is a
  bump in the shading, not moved geometry (a groove is 0.15 mm).
- **The cradle:** its two prongs were both 11 mm tall, and the arm, which swings in 10 mm over the seat, went
  through the one on the record's side. That prong is now a lip of 3.5 mm, which the lifted arm clears by 1.5 mm
  before it is lowered behind it; the far one is the stop, as tall as it was. The script prints the clearance and
  refuses to render without it.

## 52. 2026-12-12 — The book's pages as they are drawn, and a page that bends as it turns (agent; human interventions 55)

- **The note:** "5, and all of the others that use the book like this: see about making the page turn more
  naturally, and also make the geometry of the page follow what is drawn (rather than just assuming it starts out
  as a flat rectangle). Goal here is to make it look like it's turning the pages, and not a printout of a book at
  an angle". Read as: the six shots in which a page of the lectern book turns or lifts (5, 35, 64, 76, 77, 77a).
  The other three shots on the same build (19, 20, 40) are rendered again with them, so that the book is one book.
- **What was wrong:** each top page was a flat rectangle on which the painting was projected. The painter drew
  neither page as a rectangle: head and foot are waves, the fore-edge a curve. So a leaf that turned took a
  rectangle of the picture with it, straight across the painted waves, and it turned as a stiff board about the
  gutter. (Both were listed as faults left in production log 64.)
- **The page as drawn** (`scripts/fit_page.py` → `config/book_fit.json`, sheet `review/m4/page_fit.jpg`): the cream
  of each top page is traced in the picked repaint as far as the pencil lines round it, on the gutter's side as far
  as the ribbon. In `blender/set_book.py` each page is a sheet of 48 × 32 whose outline, from the key camera, is
  that outline. Its height is the agent's reading: the wave the painter gave the foot and the head is taken as
  the page's cross-section (up out of the gutter, over a hump, down to the stack, and on the right up again to a
  fore-edge that stands off the stack), at the scale the painter drew the stack's own thickness (52 px of the
  picture to its 40 mm): a hump of 9 to 16 mm. The key camera looks almost straight down on the page, so the
  waves it sees cannot all be height (that would be a hump of 12 cm): what is left over is the outline's own
  shape. The stacks end along the same lines. `relief=0` gives the outline alone, flat.
- **A page that turns** (`bent()`): each row of the sheet is a chain of short pieces, each with a length and an
  angle. At rest they are the right page's as drawn; landed they are the left page's as drawn, so a leaf that
  has turned lies as the painter drew that side (the page changes its outline by some millimetres on the way; the
  left page is drawn a tenth narrower than the right, and the stiff leaf used to overhang it). Between, the angles
  go from the one to the other with the turn, and a bend is added: while the page is lifted its fore-edge leads
  and its belly hangs behind, past upright it falls and its fore-edge trails (up to 35 degrees either way,
  `curl=`), never more than the page has turned, so that it cannot pass through the page it left or the one it
  lands on; the foot goes a little ahead of the head (`twist=0.05`). The frames and the angles of each shot's lift
  are as they were: the turn keeps its place in the music.
- **Light:** the paint carries the light, so a bent page would not look bent. Where a page stands off the light
  its paint is multiplied toward the room's violet shade (`page_shade=0.70,0.64,0.74` at upright), and it throws
  a soft shade on the page it leaves and now on the page it comes down on. That shade lies under the page and dies
  away over a hand's breadth past its fore-edge (`shade_soft=0.3`), as under a wide lamp: one even shade over the
  whole page beneath, as it was, read as a grey board when the leaf stood near the gutter.
- **The hand** lies under the fore-edge and goes where that edge goes, at a tilt under which the page is nowhere
  below the hand's plane within the fingers' reach (`tip()`; the set prints the least distance and refuses to
  render if the page would cross the hand: human interventions 37, 39, 42).
- **Found on the way:** with the stacks ending along the drawn waves, the middles of the outer faces of each cover
  board lay under a stack; the stroked copy keeps a face whose middle a camera sees, so the boards' rims lost their
  strokes and the lectern's orange strokes lay over them. The boards are now cut 20 × 20 (`SEEN_DEBUG=1` lists what
  a stroked copy keeps). The Founder's shadow in 20 hangs 24 mm over the stack, clear of the humps.
- **Not done:** a page has no thickness and does not show the next page's words through it; the leaves of shot 5
  turn by themselves, as they did (no hand is in that shot); the cover's half in 40 still swings as a stiff
  board, which a board is.

## 53. 2026-12-12 — M6: how the full-size renders are made, and the first cut of the vertical short (agent; human interventions 56)

- **What "This is good … do a full resolution render in the meantime" was taken to mean:** M5's gate is passed for
  the picture; M6 starts with the sounds still placeholders. What depends on the final sound (the master at
  −14 LUFS, the short's sound) is made again when the recordings arrive.
- **The same shots, larger; nothing re-designed.** Each W and O shot is rendered again with the command its
  approved frames were made with, at 1920×1080. Those commands lay in scratch scripts of six rounds of notes; they
  are now in `scripts/m6_renders.sh`, one job a shot. Before the long run each job rendered one frame at the
  animatic's size and samples (`CHECK=1`), held against the approved frame of the same number
  (`scripts/m6_check.py`): Cycles and Eevee give the same picture to the pixel for the same command, so any
  difference says the command is wrong. One was (67 had been lit with `key=70`, logged only as "the same" as 65).
- **Frames apart:** `renders/m6/<set>/s<shot>_NNNN.png` (`blender/world_common.py render(dest=)`); `renders/m4`
  stays the animatic's. The staged shots in `remotion/public/gen/shots/` are one or the other
  (`scripts/m5_stage.py`, `scripts/m6_stage.py`).
- **Samples 64** for the painted sets (the animatic had 16 or 24): at full size a frame takes about 5 s either way
  (4.6 s at 24, 4.9 s at 64), and the pictures differ by less than a grey level on average.
- **Tiles of 512** (`tile=`): the frame's buffers at full size took shot 19 past the 22 GB cap (killed at 23.5 GB);
  in tiles it peaks at 21,974 MB. The cap stays at 22 GB (`CLAUDE.md`).
- **Staged from the frames** (`scripts/m6_stage.py`), not from a review move: one encode fewer; 4:4:4, BT.709.
- **The vertical cut, a first draft for the gate** (`config/short.json`, `remotion/src/Short.tsx`, 1080×1920): the
  brief asks for "the Chapter One verse, 'No spoilers!' and the tone arm lifting, with no Suno screen". Taken as
  shots 9 to 20 (41.7 s), 39 to 41 (11.75 s: "the voice inside the glass outgrows you / and doesn't stay… / No
  spoilers!") and 79 (3 s), then the arm's last frame held 3.5 s under the title: 59.9 s. 78a is left out as well
  as 78b and 78c, since its etching names Suno. The picture is the edit as it is, with the due-date card beside it
  where the stamps land; the sung line is on the same pad, larger, under the picture; above it the sleeve's own
  words. **Open, for the human:** the words on the end card ("the whole record plays for five and a half minutes")
  are not in the brief; the stamps on the card are small at this width (a layout with the card under the picture
  would show them larger); the three stretches are joined by a four-frame fade, not on a musical join.

## 54. 2026-12-13 — M6: the thumbnail is the slam, not the card; full-size files are BT.709 (agent)

- **The thumbnail** (brief: "the due-date card mid-stamp or the book slam in 40, so no real title is on it"). Since
  the brief was written each stamp has gained a line under it that names its source, real books among them
  ("named for the seeing stones in The Lord of the Rings"), so the card mid-stamp would put real titles on the
  thumbnail. The slam has none: shot 40, its frame 13 (frame 3988 of the edit), the Founder's hand just down on
  the shut book, whose cover is bare; the edit's look, without the sung line's pad (`config/thumbnail.json`,
  `scripts/thumbnail.sh`). **For the human:** another frame of 40 (the arm coming over the open book, frame 4) is
  a one-line change.
- **Colour.** Remotion's own default writes the video as BT.601 and does not say so in the file. At 960×540 (the
  animatics) players take an untagged file for BT.601 and show it right; at 1920×1080 they take it for BT.709 and
  show it redder (measured on three frames: red up by 3 to 5 of 255, blue down by 2 to 3). The full-size files are
  rendered with `--color-space=bt709`, which converts by BT.709 and tags the file. The first full-size render,
  made without it, is `archive/m6/rc1_bt601/`.
- **The hand under the page's corner** (production log 112) changes five approved shots by a few pixels (35, 64,
  76, 77, 77a): told to the human with the first candidate.

## 55. 2026-12-13 — M6: four Shorts in place of the 60-second cut; the sounds stay code-made (agent; human interventions 57 to 59)

- **A deviation from the brief, asked for by the human.** The brief's vertical cut is one 60-second piece ("the
  Chapter One verse, 'No spoilers!' and the tone arm lifting"). The human asked for other options ("the others have
  performed better when their scope is limited and they get to the point right away") and took four of five offered
  (human interventions 58): each is one unbroken stretch of the edit with its sound from the first frame, and there
  is no end card. `config/shorts.json`, `remotion/src/Shorts.tsx`, compositions `Short-<id>`:
  **turn** (shots 35–41, 33.7 s with its tail), **margins** (59–63, 30.1 s), **reprise** (65–73, 24.6 s),
  **oath** (27–32, 16.9 s). The first draft (decisions 53): `archive/m6/short_v1/`. The fifth option (the keynote
  slide, 46–47) was not taken up. The brief's deliverable "a 60-second vertical cut" is replaced by these four; the
  tone arm is in none of them.
- **Layout** (all inside y 140 to 1400, clear of the platforms' buttons): a one-line title; the picture enlarged to
  fill a box (1080×552 above a card, 1080×1000 otherwise: up to 1.8 times the old strip's size on screen), the part
  shown set per shot (`views`); the sung line on the edit's pad; a foot line with the track's title and the
  sticker's "AI-generated satire". The edit's split layout is off in the Shorts (`Edit split={false}`): where
  stamps matter the card lies under the picture.
- **"The card on the same screen, along with some sort of indicator which company is being discussed"** (the human,
  on the first Short): four rows of the due-date card lie under the picture with their typed lines
  (`DueDateCard.tsx CardRows`), and while a shot is on screen the row of the company its line answers to is run over
  with a yellow marker (the reveal's own way of pointing at words, 78c) while the other rows stand back:
  36 PALANTIR, 37 EREBOR, 38 META, 39 "HER"; none in 35, 40 and 41. The pairing is the song's own (each wonder of
  the Chapter One verse, where its stamp landed, comes back in this verse in the same order). **Open, and put to
  the auditor** (`docs/audit_prompt.md`, check 6): the full video lands no stamp in this verse; marking a company's
  row beside "wakes the dragon" or "while the real world burns away" may read as a statement about that company
  and not about the book it took a name from. The typed line under each stamp says what the company did; nothing
  else is added.
- **The oath** has the same card: PALANTIR on "we'll take the stone", EREBOR on "we'll take the golden hall", then
  the card moves up a row and the empty fifth row is marked from "and hand the book to every hire" until OCULUS
  lands on "that's all." as in the edit. The real book titles of shots 29 and 30 are in it (the human: "I'm okay
  with the real book titles appearing on the shorts").
- **The margins** show the drawing large and leave the page's own type out (`Marginalia.tsx BareMargins`); the lines
  are on the pad (`Captions margins`), which the edit does not use in those shots. A page laid out tall, type over
  drawing, was weighed and not built: shot 60 moves over the whole spread.
- **Titles:** the brief's names of the movements ("Turn the Page", "The Margins", "The Founders' Oath") and the
  track's ("Chapter One") for the reprise; the foot line is the track's title. Not in the brief as Short titles:
  for the human's eye.
- **Sound:** a 2-frame rise (each Short starts on a sung line), 14 frames down at the end (24 in the reprise, which
  ends inside the held chord); **turn** holds its last picture 12 frames while the sound goes down, so "No
  spoilers!" is not cut short.
- **The sounds are not recorded after all.** The human had meant to record the non-musical sounds (human
  interventions 55, 56); after hearing the edit ("in context most of them sound okay") they asked only for the
  browsing, the page turn and the stamp to be made broadband, and picked a take of each (human interventions 59).
  All added sounds are therefore code-made (decisions 6 stands, without "placeholder"), and the master at −14 LUFS
  is the edit's sound as it now is (production log 116).
- **Each Short sent for notes names its shots** under the safe zone (`ids`; human interventions 34); the full-size
  files do not.

## 56. 2026-12-13 — M7: what the first audit changed; the cut-outs' edges; the slam (agent; human interventions 61 to 65)

- **The audit's changes are the human's rulings** (human interventions 62, on `log/audits/2026-12-13_m7_triage.md`),
  and their words were approved before any render (human interventions 63). In the video:
  - **The due-date card:** OCULUS's year is 2016 (the report's year; 2015 was the year of an earlier remark, now a
    source in the liner row and not on the card); the typed lines of EREBOR, META and "HER" say what was named or
    posted and no more. META keeps NAMED IT (the human, against one auditor's must-fix). The gatefold's printed card
    (shots 74, 75) is made again from the same rows.
  - **The liner notes are three cards** (82, 83 and the new 83a; 14, 12 and 14 s: 18 s more, after the music): the
    table of five cases; its last two rows, "The record itself" and the new "The lyric itself" (Anthropic: a row
    without a stamp, tier "Cited it"), with the note on Suno's CEO, whose two remarks are never apart; then the meme,
    the other side, the disclosure and the review. The review line names the three models, the date and their makers'
    stakes, and says "Not a certification."
  - **78c's caption** "Asked for. Not in this take." stands under the two lit phrases, so the lighting reads as a
    fact about this take. The take was measured for it (`scripts/key_meter.py`, production log 120): no step up, no
    odd metre found; it does change key between movements, so "one key", which the audit prompt had said, is gone.
  - **The "turn" Short** marks the story named in a row's typed line, not the company's row, under the head "Next,
    in the stories the names came from:"; no row is dimmed. Every Short's foot line is the series' "AI-generated
    satire. Not investment advice."
- **The brief's "Liner notes" section is now behind `config/liner.json`.** The brief is the human's document and
  the agent does not edit it (decisions 49, on shot 84); the rows and notes as approved are in
  `config/liner.json`, and `docs/audit_prompt.md` section D prints them with their links.
- **Not done by the agent:** the Axios page of 2021 that replaces the dead link under "Stephenson says he had no
  involvement" could not be opened by the agent's fetcher (nor could the WEF, Billboard and NPR pages; NPR's text
  was read in a republication). The human is asked to open them before release.
- **The cut-outs' edges** (human interventions 64: "a white part from the background under them, and even worse,
  the cutout is pixelated"). Checked at full size, every shot with a card (`scripts/cutout_edges.py`; crops in
  `scratch/n9/`). Two faults, each with its own cause:
  - **Steps:** a card's mesh was cut cell by cell at the picture's outline (180 cells across a figure, 60 in some
    calls), and a figure that fills a third of a 1920-pixel frame shows the cells. `wc.CARD_COVER` (decisions 41),
    until now on in the stair, the book and three library shots, is on in every job with a card that is seen large
    (`cover=1`: the library's 8, 9, 18, 34, 68, 70, 27; the tower top's 47, 48, 52, 54; the door, 21; the bells, 73;
    the mirror, 38): the mesh covers the picture and the picture's own soft alpha is the edge. `set_library.py` set
    it after the lectern's figure was made, so `fig=` never had it: moved up. **Not for the lamp:** the room's paint
    is split by what each object's mesh covers, and a mesh wider than the lamp carries a rim of the ceiling's paint round with it;
    the lamp's card is cut a cell to a pixel of its picture instead (`lamp_n=735`), which shows no steps.
  - **A pale rim:** five figure pictures and the lamp still had two to four pixels of the old ground round them
    (`fig_author` about ten). `scripts/derim.py`, which follows the rim's colour inwards, bit into the Founder's
    fingers (pale skin is of the rim's colour): rejected (`archive/m6/cutout_edges/trials/`). `scripts/trim_rim.py`
    (new) takes the same few pixels off all round, takes out the old ground shut in between fingers and chain
    links, and keeps the canvas, so no card moves: `fig_author_profile_bare` (4 px), `fig_founder_stage_bare` (3),
    `fig_founder_reach_bare` (4, and the white between the fingers), `fig_founder_bare` (3), `surf_lamp_bare` (2).
    `fig_author_bare` is derim's (its rim is wide and its hand was not touched), set back on the old canvas.
  - **Left as it is:** the white ellipse under the figures on the tower top is the spotlight's pool (the painted floor's own, where the spotlight falls: decisions 34),
    not a cut-out's ground. The queue (50) and the Founder on the balcony (33) are under 50 pixels tall and show
    neither fault. A faint pale line beside the lamp, clearest in shot 70, is not the card's edge: the picked painting of the
    room has it (the image model drew a pale line a little off the lamp's right side), and it lies on the lamp's
    card where the card is wider than the painted lamp. A wider hole in the ceiling's paint behind the lamp
    (`layers(wide=)`, tried: `archive/m6/cutout_edges/trials/repaint_library_room_plate_lw*.png`) does not touch
    it. It was there in every candidate; mending it means fitting the lamp's card to the painted lamp, which is
    not done in this round and is put to the human.
- **Flecks in the Author's cleaned picture** (found at true size in the first full-size frames of shots 9 and 18,
  not on the half-size check frames): shut-in patches of the old paper at the cuff and two pin-holes derim had cut
  in the hand. Mended in the picture by code (`scripts/trim_rim.py`: `seat=` fills the holes from the cut-out,
  `white=4` takes the patches out) and the three shots rendered again (production log 125). Rule kept from it: a
  cleaned picture is looked at on a dark ground at its full size before a render.
- **The Author's turn in shot 8** (human interventions 66: "needs more frames to smooth out the rotation a bit"):
  three cards become six: a three-quarter view from behind and one from the front between them, and a second
  take of the front view, hands together, before the hand goes out (stage `notes11`, the image model, from the
  same two references as the profile and the back view; the takes picked by the agent, open to the human).
- **The first liner card's layout** (production log 125): the approved rows are longer than the rows the card was
  laid out for, and the table ran off the frame. The words are the human's (human interventions 63) and were not
  cut to fit: the margins, the columns and the type were (the case column 34 to 32 px on both table cards, so the
  two cards match).

## 57. 2026-12-14 — The release: what it holds and what it leaves out (agent; human interventions 67)

- **The form is the series'**: the upload files under plain names, the audio and the takes git doesn't hold in
  tars under GitHub's 2 GiB limit, checksums, notes; built by a script that checks itself against the manifest.
- **Left out: the human's screen recording of the Suno page.** `.gitignore` already keeps it out of git "checked
  for the account name, email and payment details before anything is published"; its browser bars and the
  player's bar are exactly what `config/capture.json` crops away. What the video shows of it is in the video.
- **In, though it regenerates: the code-made sounds** (`audio/sfx`, 19 files, 7.7 MB, without the trial takes).
  They are the takes the human picked by ear, and the tar is then everything the edit's sound is made from.
- **Left out: every shot's frames** (26 GB at full size), the edit's sound, the earlier candidates and the
  rejects: each has its command in the production log and its checksum in the manifest.
- **The Shorts have no caption files:** the sung line is in the picture, on the pad.
- **"Prepare" is read as local work only.** Pushing 28 commits, creating the draft release (an upload of 3.7 GB to
  GitHub) and the repository's visibility are outward steps the human did not name; `CLAUDE.md` and the session's
  rule are to push only when asked. The order of what is left is in `docs/plan.md`, Release.
- **Open, the human's: five cited pages** the agent's fetcher was refused by. M7's gate reads "Resolve every flag
  before release"; the audits' flags are resolved by the human's rulings, and these five are the one check the
  agent could not make itself. The release is staged with that said in the README, the plan and `METADATA.md`.


## 58. 2026-12-14 — The thumbnail options: what they may say and show

- **Words:** every line is a lyric or what the video shows. "No spoilers!" is sung at the slam (40) and at the
  shout (68). "They stopped here" and "1 of 5": the sleeve lists five chapters and the band plays one. "They
  crossed out one word": the slide in 47 strikes "Don't" from the book's title. "How does it end?" is the
  question the lyric refuses. No option names a company, a real book or a person, and none says anyone did harm.
- **Pictures:** never 78a, 78b or 78c (the script refuses them); no frame with the due-date card (its blurbs
  name real books) and none with the handed-out books (29, 30, 72: real titles), so the tumbling books over the
  tower were left out though they would have made a loud picture.
- **Type:** the loud options take the series' thumbnail hand (heavy sans, white with one yellow word, a red ring
  or arrow) in Inter Black, which the project already carries; the stamps are the video's own (Special Elite, the
  due-date card's red), on a slip of the card's paper. Set by code from `config/thumbnails.json`; the wear's seed
  is in `config/seeds.json`.
- **The reshoot is a thumbnail's alone:** shot 47 in the edit is unchanged. In the shot the strike is drawn as the
  camera pushes in, so the frames with the strike have lost the Founder's legs and the frames with the whole
  Founder have no strike; the still has the last slide from the start. On the CPU its noise is not the card's,
  which no one can see in a still.
- **Amended the same day (human interventions 70):** on shot 47 the slide's own words carry the thumbnail, so
  no word is added there (H and J fall away). "As close as they go without crowding" is read as both the frame
  and the three things in it: the Founder steps nearer the slide (a card moved along the floor, as the story
  could have placed it; nothing of the slide or the cover is changed) and the crop closes on the cover, the line
  and the Founder's hood and hand. Four steps are shown, G1 to G4; the agent's pick is G3 (0.20 m), where the
  hand lies under the line and the hood stands clear of it.
- **Open, the human's:** which one. Until a pick, `config/thumbnail.json` (A), the release's files and
  `METADATA.md` stay as they are; a pick replaces the staged thumbnail and, as the draft release holds A, means
  the draft's two thumbnail files are uploaded again (asked for when it comes to it).

## 59. 2026-12-14 — The thumbnail is not one of the brief's two frames (human interventions 71)

- **The brief** names two: "the due-date card mid-stamp or the book slam in 40, so no real title is on it". A was
  the slam. The human's pick, G3, is shot 47's slide.
- **Its reason holds:** the title on the cover and the slide is the fictional novel's; the picture has no real
  book, company, person or logo, no due-date card, and nothing of 78a to 78c. The slide's line is the video's own
  (shot 47), and the strike is what the shot does to the title.
- **It is not a frame of the video:** the still has the strike from the start and the Founder 0.40 m nearer the
  slide than the shot has them (decisions 58). The thumbnail shows what the shot shows, in one picture; shot 47 is
  unchanged.
- **A is kept** as an option (`renders/thumbnails/chapter-one_thumbnail_A_slam.png`, `.jpg`;
  `scripts/thumbnail.sh bare` renders it again). `config/thumbnail.json` `pick` says which is in use, and
  `scripts/thumbnail.sh` copies it to `renders/final/`, from where the release is staged.
- **The brief is not edited** (it is the human's document).
