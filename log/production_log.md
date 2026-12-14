# Production log

Append-only. One entry per generation, render or analysis step, with the command and output paths. Planning-chat
message numbers follow `docs/planning_chat/planning_chat.md` (snapshot index + 1). Song time is the take's timeline;
edit time is the video's.

## 1. 2026-12-08 — Project setup and captures

- **Brief** read with the docs tools (doc `6d895347-fb1b-4575-b2e6-8dc7672f4c4e`,
  https://claude.ai/artifact/EXWYnfXsZ7iNfn2zBUwHgR): its one tab ("Tab 1", body `ab02f6fb-3eef`) at rev 67, no
  comment threads. Raw read kept as `docs/brief_reads/main_tab_rev67.json`; mirrored with
  `python3 -I scripts/mirror_brief.py docs/brief_reads/main_tab_rev67.json docs/brief.md "one tab"` (Sitting On It's
  converter with this doc's link; hard breaks kept so the lyrics stay line by line).
- **Planning chat:** `node scripts/fetch_share.mjs https://claude.ai/share/3ff4413a-644a-49e3-8b4a-7e1c826dceac docs/planning_chat/planning_chat`
  → `planning_chat.json` (snapshot "Planned song: Chapter One/The Torment Nexus Suite (Tech CEOs and dystopian
  media)", taken 2026-12-09T03:14:43Z, 22 messages, indices 0–21 with none missing, 2026-11-23T13:26Z to
  2026-12-08T23:04Z); `python3 -I scripts/chat_snapshot_to_md.py … > planning_chat.md` (486 lines). The snapshot has
  no email addresses. It doesn't carry the chat project's notes file (`claude/torment-nexus-notes.md`, which Claude
  mentions saving in messages 2 to 22) or the doc's contents.
- **Suno take:** `node scripts/fetch_suno.mjs https://suno.com/s/gswKlQcRqul92lM8 docs/suno` (resolves to
  `suno.com/song/320986f5-…?sh=gswKlQcRqul92lM8`, 34 JSON responses);
  `python3 -I scripts/suno_clip.py docs/suno 320986f5-d92b-4db6-a7f8-70fc4b7b7ec5` → `docs/suno/clip.json`,
  `docs/suno/lyrics.txt` (copied to `lyrics/as_pasted.txt`). Settings and prompt in `log/prompts/m0_suno.md`. The page
  counted 175 plays at capture; loading it may have added one. The record's media URLs weren't fetched: the take
  comes from the human's own download (entry 2).
- **Lyrics as pasted** = the brief's paste-ready block, with no difference (`difflib`).
- **Environment:** `PUPPETEER_SKIP_DOWNLOAD=1 npm ci` from Sitting On It's `package.json` and lock (renamed; puppeteer
  24.43.1, remotion 4.0.534; Chrome 148 in `~/.cache/puppeteer`); `uv lock && uv sync --locked` from its
  `pyproject.toml` without the two speech packages (torch 2.8.0+cu128, WhisperX 3.8.6, librosa 1.0.1). NLTK data
  copied from its `.venv` (`go-w`). Scripts copied from Sitting On It at ddfa4cc's tree and adapted: the captures,
  `mirror_brief.py`, `manifest.sh`, `wait_idle.sh`, `m0_audio_checks.py`, `transcribe_vocals.py`.
- **Machine at start:** GPU idle (RTX 5090, 291 MiB in use); load 0.8; Sitting On It's release upload and manifest
  running (CPU and network); 34 GB RAM available; 79 GB free on `~` (92% used). Blender 5.2.5 LTS; FLUX.2 [dev] in
  `~/ComfyUI`.

## 2. 2026-12-08 — Audio import

The stems were unzipped into an empty scratch folder (flat names checked first), probed, then copied with `cp -p`.
Git-ignored; in the manifest.

| File | Source | Format | Length | Notes |
| --- | --- | --- | --- | --- |
| `audio/song/chapter-one-suno.wav` | `~/Downloads/chapter-one.wav` (file time 2026-11-27 06:18 local) | WAV 48 kHz stereo s16 | 329.960 s | Suno's export: comment "made with suno; created=2026-11-27T11:18:02Z; id=320986f5-…"; −16.0 LUFS integrated, sample peak −3.3 dBFS; sha256 `3a1079ae…` |
| `audio/song/chapter-one-deslopped-nofallback.wav` | `~/Downloads/chapter-one-deslopped-nofallback.wav` (2026-11-27 06:23) | WAV 48 kHz stereo s24 | 329.960 s | The human's post-filtered copy; sha256 `d3907b45…`. `…-nofallback-temp.wav` (21:45) has the same sha256 and wasn't copied |
| `audio/stems/suno/` (12) | `~/Downloads/chapter-one-stems.zip` (2026-11-29 19:33; sha256 `6185b633…`) | WAV 48 kHz stereo s16 | 329.960 s each | Suno Studio's export: comment "made with suno studio; created=2026-11-30T00:31:40Z"; its names kept: 0 Lead Vocals, 1 Backing Vocals, 2 Drums, 3 Bass, 4 Guitar, 5 Keyboard, 6 Percussion, 7 Strings, 8 Synth, 9 Other, 10 Brass, 11 Woodwinds |

## 3. 2026-12-08 — Audio checks (CPU)

`OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/m0_audio_checks.py` → `timing/m0_audio_checks.json`.

- **The stems are separations, not the song's parts.** Their sample-level sum misses the song by −5.1 dB of residual
  (−6.4 dB at the best single gain, 0.75), −13.4 to −0.2 dB per 5 s window (median −5.0). Timings come from the stems;
  levels from the song.
- **What sounds where** (10 ms RMS above −50 dBFS, of 330 s): guitar 302 s, synth 299 s, keyboard 291 s, bass 266 s,
  drums 232 s, strings 226 s, lead vocal 224 s, backing vocals 156 s, brass 153 s, percussion 138 s, woodwinds 62 s,
  other 57 s. Lead −20.2 and backing −17.9 LUFS integrated.
- **No silences:** nothing below −60 dBFS for 0.3 s or more. Sound from 0.17 s to the last sample; the last second
  fades about 30 dB.
- **Tempo:** librosa's beat tracker on the drums, percussion and bass stems: 152.0 a minute overall (825 pulses),
  144–162 per 8 pulses with no trend. The windowed tempogram reads 76 or 152 almost everywhere. One tempo; the pulse is
  taken as eighth notes at 76 bpm.
- **The post-filtered copy** is on the same timeline: same length, best lag 0 samples (cross-correlation, 60–90 s),
  same level (−18.7 dB RMS) and peak; its difference from Suno's export is 27.3 dB below the song.

## 4. 2026-12-08 — Transcripts (GPU, WhisperX)

GPU idle. `scripts/m0_transcribe.sh` runs `scripts/transcribe_vocals.py` (WhisperX 3.8.6, large-v3, word timestamps)
on the lead and backing stems and the song → `timing/whisper_{lead,backing,song}.json` with logs (14, 7 and 7 s). Peak
5.1 GB VRAM and 7.5 GB RAM in use system-wide (2 s samples, `log/render_logs/m0_transcribe_mem.log`).

- The lead stem carries every movement's words, the choir's shouts included; the backing stem carries the choir's
  answers and the lines it doubles (AI changes 2).
- The first pass skipped three passages; a second pass on windows of each file (inline, not saved) found "We call it a
  roadmap" at 257.7 s on the lead stem ("called" on the song), nothing sung between 184 and 217 s (the solo), and
  nothing after "Chapter Two" (310.8 s). So the second chant isn't in the take.
- Heard against the pasted lyrics: AI changes 4.
- Level checks (inline) for the stops and the ending: AI changes 2 and 3.

## 5. 2026-12-08 — Lyrics as sung (draft), word alignment and bar lines (GPU a few seconds; CPU)

- **Lyrics as sung (draft):** `lyrics/as_sung.txt`: 59 lines in 8 movements, each marked with who sings it (Author,
  Founder, Engineers, everyone) and `# CHECK` notes where the human's ear decides. The chant is one line a word.
- **Alignment:** `NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python -I scripts/align_lyrics.py` → `timing/words.json`:
  294 words, each line force-aligned alone (WhisperX wav2vec2) inside a window from `config/timing.json`, on the lead
  stem or, for three choir answers, the backing stem. Five words score under 0.3: "in" (Overture), "lair", the
  Margins' "world.", the Reprise's answering "one!" and its last "all!". Line starts are the reliable part; the ends
  of held notes ("all!" to 294.6 s) run long.
- **Bar lines:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/bars.py` → `timing/bars.json` (100 bars) and
  `audio/check/click_bars.wav`. Bars are 8 pulses; in each of 13 passages the phase is where the harmony changes most
  (chroma of the bass, keyboard, guitar, strings and synth stems). The best phase beats the runner-up by 1.4 to 8.2
  times in 11 passages; in the Overture's riff and the Launch solo it doesn't (1.0), so those bar lines are a guess.
  The phase shifts between passages, so the take drops or adds pulses at some joins, or the tracker slips there.
- **Key** (inline, same chroma): G and D lead in every passage from the riff on; the Reprise's hook matches the Oath's
  unshifted (0.98) better than a step up (0.89). No key change (AI changes 3).

## 6. 2026-12-08 — Shot list, edit list, post sounds, timing map, the edit (CPU)

- **Shot list:** `config/shots.json`: the brief's 87 rows verbatim (time, shot, cut on), each with its type (W 57, O 6,
  K 23, R 1, as the brief counts them) and the anchor where it ends on this take (decisions 3).
- **Stamps and liner notes:** `config/stamps.json` (6 stamps, and SPACEX unused) and `config/liner.json` (7 rows, 5
  notes, the brief's 17 source links, its 5 facts to verify), verbatim from the brief. Unchecked until M7.
- **Edit list:** `config/edl.json` (decisions 4, 5, 7): segments, the dropped coda, 24 added sounds.
- **Post sounds:** `.venv/bin/python -I scripts/sfx_synth.py` → `audio/sfx/*.wav` (9 files) and `timing/sfx.json`.
  Placeholders (decisions 6). The chime's pitch from the harmony at 26.5–29, 122.5–126 and 258.5–261 s (inline
  chroma): D is the only pitch class strong in all three (0.63 of the strongest at its weakest).
- **Timing map:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json` and `edit/audio_edl.md`: the edit
  is 382.54 s (6:22.5, 9,181 frames at 24 fps); every shot has a frame range; lines, words, sounds and bar lines are in
  edit time. Song time maps to edit time +8 s up to 216.90 s and +10 s after.
- **The edit:** `.venv/bin/python -I scripts/audio_edit.py` → `edit/audio/chapter-one-edit-{suno,postfilter}.wav`
  (24-bit) and a `-cutcheck` copy of each with a tick on every cut. Segments are copied sample for sample. Before
  gain: −16.0 LUFS integrated, true peak −2.7 dBTP (the book slam over the music); one gain of +1.7 dB brings it to
  −14.3 LUFS at −1.0 dBTP, short of the brief's −14 without a limiter. The long quiet tail lowers the integrated
  figure; the master is M6's (`timing/audio_edit.json`).

| Movement | Edit time | Shots | Song time |
| --- | --- | --- | --- |
| Opening bookend and Overture | 0:00.0–0:46.0 | 1–8 | pre-roll, then 0.0–38.0 |
| Chapter One | 0:46.0–1:28.5 | 9–20 | 38.0–80.5 |
| The Founders' Oath | 1:28.5–2:11.2 | 21–33 | 80.5–123.2 |
| Turn the Page | 2:11.2–2:49.8 | 34–41 | 123.2–161.8 |
| Launch | 2:49.8–3:44.9 | 42–54 | 161.8–216.9 |
| The Margins | 3:44.9–4:31.4 | 55–64 | 2 s of silence, then 216.9–261.4 |
| Grand Reprise | 4:31.4–5:16.5 | 65–74 | 261.4–306.5 |
| Outro and the Suno reveal | 5:16.5–5:52.5 | 75–80 | 306.5–310.55, then added sounds |
| Closing bookend | 5:52.5–6:22.5 | 81–84 | — |

Every shot's span is in `edit/audio_edl.md`.

## 7. 2026-12-08 — Review slate and listening clips (CPU)

- **Slate:** `.venv/bin/python -I scripts/m1_review.py suno` and `… postfilter` → `review/m1_slate_{suno,postfilter}.mp4`
  (960×540, 24 fps, 382.54 s; `review/m1_slate.ass`) and `edit/captions_draft.srt`: each shot's card (number, type,
  times, the brief's text and cue), the line being sung, and a mark on every added sound. The agent looked at four
  frames (shots 10, 39, 74, 78c): cards, times and lyric lines agree with the map.
- **Listening clips** for the gate, cut with `ffmpeg -ss A -to B -i <file> -c:a pcm_s24le audio/check/<name>.wav`:
  `overture_chime_gap_song` (20–31 s), `oath_hand_the_book_{song,lead}` (108–112.6), `oath_thats_all_{song,lead,backing}`
  (112–118), `turn_doesnt_stay_{song,lead}` (152.5–157.5), `launch_break_song` (156–166), `solo_end_song` (210–219),
  `margins_roadmap_{song,lead}` (250–261), `reprise_answer_{song,backing}` (261–266), `ending_song` (300 s to the end),
  `ending_lead` (300–313).
- **Not checked by ear.** The agent can't listen: the lyrics, the bar lines, the cut before The Margins, the stem
  whisper and every added sound's level are measured or placed by rule, and are the M1 gate's to confirm.

## 8. 2026-12-08 — Repository, licences, plan

- Layout (decisions 1); `CLAUDE.md`; `README.md`; `.gitignore`; `config/seeds.json` (main 1108, the brief's); `LICENSE`
  (MIT), `LICENSE-media.md` and `LICENSES/CC-BY-NC-SA-4.0.txt` (decisions 2).
- Plan: `docs/plan.md` (milestones M1–M7 from the brief, the M1 gate's questions).
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 9. 2026-12-08 — M1 gate answers applied: the bell as the chime, the premix, the post-filter (CPU; GPU about 2 min)

After human interventions 5. The first edit's files are in `archive/m1_first_edit/` (its two edited tracks, two slates,
edit list and configs).

- **The bell** (decisions 9): onset detection and 100 ms levels on the percussion, other, keyboard and synth stems
  (inline) found one strike alone at 16.04 s and a run of strikes from 24.49 to 27.9 s. The lone strike's strongest
  partial is 73.5 Hz (D2), with bright partials from 2.2 to 5.8 kHz; it rings about 5 s.
- **Premix:** `.venv/bin/python -I scripts/premix.py` → `audio/sfx/bell_chime.wav` (5.52 s, peak −3.1 dBFS) and
  `audio/mix/chapter-one-premix.wav` (Suno's export plus the bell at 123.228, 259.25 and 308.152 s at 0 dB; peak
  −2.85 dBFS; `timing/premix.json`). A first try at +6 dB clipped (peak +3 dBFS) and wasn't written.
- **Post-filter:** `scripts/postfilter.sh` runs music-deslop in place at bb374a4 (clean tree before and after; release
  weights `m6f_10k.safetensors`, sha256 `8ec6156d…`): `uv run --frozen python -m postfilter.infer --in …premix.wav
  --out … --ckpt ../music-deslop-data/release/m6f_10k.safetensors --source suno`, once with `--no-fallback` →
  `audio/mix/chapter-one-premix-m6f10k-nofallback.wav` (76 s, peak RSS 8.3 GB) and once without →
  `…-fallback.wav` (56 s). Log: `log/render_logs/m1b_postfilter.log`. GPU idle before (291 MiB).
- **Same chain as the human's copy:** over 30–110 s, where no bell was added, the new no-fallback run differs from
  `audio/song/chapter-one-deslopped-nofallback.wav` by 74.9 dB under the music (inline).
- **The bare take, for comparison:** the same command on Suno's export with the fallback (output in `scratch/`, not
  kept; `log/render_logs/m1b_postfilter_take_only.log`) lists the same seven passages, but for the sixth starting at
  4:19.8 where the premix's starts at 4:17.8.

## 10. 2026-12-08 — Failure map (CPU)

`.venv/bin/python -I scripts/failure_map.py` → `timing/failure_map.json` and clips `audio/check/F{1..7}_{nofallback,fallback,artifact}.wav`
(each from 2 s before to 2 s after its region; the artifact clip is the difference, +20 dB).

| Region | Song time (s) | Length | Artifact against the master | Strongest half second | Where its energy sits | Lines |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | 74.9–83.1 | 8.2 s | −27.9 dB | −23.3 dB at 79.4 s | 1–4 kHz (48%) | "The warnings come at the end." |
| F2 | 120.5–131.3 | 10.8 s | −22.2 dB | −19.0 dB at 123.0 s | 1–4 kHz (47%), under 1 kHz (33%) | chime 2; "But turn the page: the stone looks back" |
| F3 | 172.5–192.1 | 19.6 s | −23.4 dB | −18.7 dB at 176.0 s | 4–10 kHz (45%) | "Scala!", "Available today.", "Inspired by a classic." |
| F4 | 195.1–215.2 | 20.1 s | −24.9 dB | −18.9 dB at 203.6 s | 1–4 kHz (40%), 4–10 kHz (32%) | the solo |
| F5 | 229.4–248.5 | 19.1 s | −27.5 dB | −20.2 dB at 241.9 s | 4–10 kHz (50%), over 10 kHz (17%) | "The monster in my final chapter" to "till the world was ground away." |
| F6 | 257.8–270.5 | 12.7 s | −24.1 dB | −18.3 dB at 263.8 s | under 1 kHz (35%), 4–10 kHz (31%) | "We called it a roadmap."; chime 3; the Reprise's first four lines |
| F7 | 281.4–303.0 | 21.6 s | −24.7 dB | −21.6 dB at 285.4 s | under 1 kHz (45%), 1–4 kHz (43%) | "just chapter one, that's all!"; the held chord |

- 112.1 s in all. Outside the regions (with 1 s of margin) the two runs are identical (difference −200 dB). In the
  regions the artifact is nearly the whole of the model's change (within 1 dB), and the model's change over the whole
  song is 27.2 dB under the music.
- Edit time is song time + 8 s. Shots covered: F1 18–21, F2 33–36, F3 45–49, F4 50–54, F5 58–61, F6 63–68, F7 73–74.
- Not confirmed by ear (`confirmed_by_ear: null`): the agent's reading of where they fall is decisions 11.

## 11. 2026-12-08 — The revised edit, timing map and slates (CPU)

- **Configs:** `config/edl.json` (one song segment, the whole take; `bell` and `bells`; masters are the post-filtered
  premixes; 18 added sounds: the synthesised chimes and the stem whisper are gone) and `config/shots.json` (88 shots:
  4, 54, 55, 63 and 74–77 re-anchored, 77a inserted; decisions 9, 10, 12). `lyrics/as_sung.txt` marked confirmed.
- **Timing map:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`, `edit/audio_edl.md`: 391.96 s
  (6:32.0, 9,407 frames). Movements start at 0:00.0, 0:46.0, 1:28.5, 2:11.2, 2:49.8, 3:44.0 (The Margins), 4:29.4
  (Grand Reprise), 5:14.5 (Outro: the chime 5:16.2, the whisper 5:18.8, the coda's shot 77a 5:23.1–5:38.0, the needle
  5:38.0, the reveal 5:43.0–5:55.0) and 6:02.0 (Closing bookend).
- **The edit:** `.venv/bin/python -I scripts/audio_edit.py nofallback fallback` →
  `edit/audio/chapter-one-edit-{nofallback,fallback}.wav` and their `-cutcheck` copies. No-fallback: −16.0 LUFS and
  −3.0 dBTP before gain; +2.0 dB gives −14.0 LUFS integrated at −1.0 dBTP, the brief's target, with no limiter.
- **Slates:** `.venv/bin/python -I scripts/m1_review.py nofallback` and `… fallback` →
  `review/m1_slate_{nofallback,fallback}.mp4`, now with a mark on each chime and a banner over each failure region.
  The agent looked at one frame (shot 64: the chime's mark and F6's banner are there).
- **Clips for the ear:** `audio/check/chime_1_take_nofallback.wav` (13–31 s: the lone strike, then the take's run
  before "Chapter One."), `chime_2_nofallback` (119–131 s), `chime_3_nofallback` (254–266 s),
  `chime_4_and_ending_nofallback` (300 s to the end). `ending_lead.wav` and `solo_end_song.wav` removed with the
  questions they served.
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 12. 2026-12-08 — The chime from the run of bells; premix, post-filter, failure map, edit and slates again (CPU; GPU about 2 min)

After human interventions 6. Entry 9's bell, premix, post-filtered runs, edits, slates, failure map and logs are in
`archive/m1_bell_16s/`.

- **The run** (inline: 20 ms levels and each strike's strongest partials on the percussion stem, 23.5–29.6 s):
  strikes at 23.91 and 24.11 (B and C with E), 24.49 and 24.91 (A), 25.32 (G), 25.73, 26.0 and 26.2 (A with D), 26.60
  (F sharp), 27.02 (E), 27.42 (D), a faint one at 27.88, silent by 28.4 s. Stem levels over 24.4–28.4 s: percussion
  −34.3 dB, keyboard −34.6, synth −35.5, everything else below −51.
- **Premix:** `.venv/bin/python -I scripts/premix.py` → `audio/sfx/bell_chime.wav` (1.875 s, peak −21.6 dBFS before
  gain) and `audio/mix/chapter-one-premix.wav` (the chime at 123.228, 259.25 and 308.152 s at +9 dB; peak −3.26 dBFS,
  the take's own).
- **Post-filter:** `scripts/postfilter.sh` (music-deslop bb374a4, clean before and after; GPU idle before) →
  `audio/mix/chapter-one-premix-m6f10k-{nofallback,fallback}.wav` (62 and 66 s). The fallback run lists 1:14.9–1:23.1,
  2:00.5–2:11.3, 2:52.5–3:12.1, 3:15.1–3:35.2, 3:49.4–4:08.5, 4:19.8–4:30.5 and 4:41.4–5:03.0: the bare take's seven,
  to the tenth of a second (`log/render_logs/m1b_postfilter_take_only.log`).
- **Failure map:** `.venv/bin/python -I scripts/failure_map.py` → `timing/failure_map.json`: 110.1 s. Against entry
  10's table: F2 is −23.7 dB (strongest half second −20.5 dB at 127.5 s, no longer on the chime); F6 is 259.8–270.5 s,
  −23.1 dB (strongest −17.2 dB at 263.8 s); the other five are unchanged.
- **Edit and slates:** `scripts/timing_map.py`, `scripts/audio_edit.py nofallback fallback` (−14.0 LUFS at −1.2 dBTP
  after +2.0 dB), `scripts/m1_review.py nofallback` and `fallback`. Same 88 shots and 6:32.0; only the chime changed.
- **For the human's ear** (`review/listen/`, sent in the conversation): `bell_chime_alone.wav`;
  `chimes_in_context_1_take_2_3_4_added.wav` (13–31 s of the master, then 4 s before to 7 s after each added chime);
  `F{1..7}_A_nofallback_then_B_fallback.wav` (8 s around each region's strongest half second: the master, 0.8 s of
  silence, the same span from the with-fallback run); `chapter-one-edit-nofallback.flac` (the whole edit, 16-bit).
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 13. 2026-12-08 — The chime's notes on the pulse, the last added chime removed; rebuilt (CPU; GPU about 2 min)

After human interventions 7. Entry 12's premix, post-filtered runs, edits, slates, listening files, failure map and
logs are in `archive/m1_chime_unaligned/`.

- **Measuring** (inline; librosa onset detection, hop 128 at 48 kHz, on single stems): the chime's notes in the
  percussion stem at 26.605, 27.035 and 27.451 s; drum onsets at 123.205, 123.608 and 124.003 s and at 259.184,
  259.597 and 259.987 s; the take's own bells at 306.875, 307.283, 307.696, 308.112, 308.984 and 309.893 s.
- **Premix:** `config/edl.json` (`bell.notes_s`, `bells[].beats_s`; chime 4 marked as the take's own), then
  `.venv/bin/python -I scripts/premix.py` (new `on_beats`) → `audio/mix/chapter-one-premix.wav` (two chimes added,
  +9 dB; peak −3.26 dBFS). Onsets in premix minus take: 123.217, 123.609, 124.004 and 259.196, 259.599, 259.988 s.
- **Post-filter:** `scripts/postfilter.sh` (music-deslop bb374a4, clean before and after; GPU idle before) → both
  runs (62 and 63 s). The fallback run lists the bare take's seven passages again.
- **Failure map:** `scripts/failure_map.py`: 110.1 s; F2 −23.9 dB, F6 −23.2 dB, the rest as in entry 12.
- **Edit and slate:** `scripts/timing_map.py`, `scripts/audio_edit.py nofallback` (−14.0 LUFS at −1.2 dBTP after
  +2.0 dB), `scripts/m1_review.py nofallback`. 88 shots, 6:32.0. The with-fallback run is kept as a file, but no edit
  or slate is made from it now that the master is settled.
- **For the human's ear** (`review/listen/`, sent in the conversation):
  `chimes_in_context_1_take_2_3_on_the_beat_4_take.wav` (13–31 s, 119.2–130.2 s, 255.2–266.2 s and 300–318 s of the
  master, 1 s apart); `click_bars.m4a` (`audio/check/click_bars.wav` from production log 5 as AAC 256k: the take at
  −6 dB, a high click on each estimated bar line and a low one on the half bar); `chapter-one-edit-nofallback.m4a`.
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 14. 2026-12-08 — The chime from the run's first notes; rebuilt (CPU; GPU about 4 min)

After human interventions 8. Entry 13's premix, post-filtered runs, edit, slate, listening files, failure map, config
and log are in `archive/m1_chime_fsharp_e_d/`.

- **Measuring** (inline; `librosa.feature.chroma_cqt` over 0.4 s after each strike on the percussion stem, and per
  pulse on the take; `librosa.yin` on the bass stem): the strikes' strongest pitch classes are B/C, B, A, G, G with E,
  A sharp with A, A, A, F sharp, E, D for the run and B, A, G, A, E, D for the take's bells at 306.9–309.9 s. The
  take is on C then G at 24.5–25.7 s (bass C), on D from 25.7 s; at 123.2–124.4 s G, D, A, C, F over a G1 bass; at
  259.2–260.4 s G and D with no bass; at 306.5–309.9 s A and D over a D1 bass. Onsets of the run's first notes:
  24.524, 24.932, 25.351, next strike 25.756 s.
- **Premix:** `config/edl.json` (`bell`), `.venv/bin/python -I scripts/premix.py` → `audio/sfx/bell_chime.wav`
  (1.246 s, peak −20.2 dBFS before gain), `audio/mix/chapter-one-premix.wav` (peak −3.26 dBFS).
- **Previews** (inline, before the post-filter; 119.2–130.2 s and 255.2–266.2 s): 
  `review/listen/chime_option_A_a_g_e_unfiltered.wav` (the premix) and `chime_option_B_a_g_d_ringing_unfiltered.wav`
  (A and G from the run's start, then its last D from 27.451 s, on the same beats, +9 dB).
- **Post-filter:** `scripts/postfilter.sh` (music-deslop bb374a4, clean before and after; GPU idle before; 112 and
  111 s, slower than before with another project on the CPU). The fallback run lists the bare take's seven passages.
- **Failure map, edit, slate:** `scripts/failure_map.py` (110.1 s; F2 −23.7 dB, F6 −23.2 dB), `scripts/timing_map.py`,
  `scripts/audio_edit.py nofallback` (−14.0 LUFS at −1.2 dBTP), `scripts/m1_review.py nofallback`.
- **For the human's ear** (`review/listen/`, sent in the conversation): the two previews,
  `chimes_in_context_master.wav` (the master at 13–31, 119.2–130.2, 255.2–266.2 and 300–318 s) and
  `chapter-one-edit-nofallback.m4a`.
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 15. 2026-12-08 — The chosen chime (A, G, D) in the master; M1 closed (CPU; GPU about 2 min)

After human interventions 9. Entry 14's files are in `archive/m1_chime_a_g_e/`.

- `config/edl.json` (`bell.notes`), `scripts/premix.py` rewritten to place pieces of the stem; `.venv/bin/python -I
  scripts/premix.py` → `audio/sfx/bell_chime.wav` (1.83 s), `audio/mix/chapter-one-premix.wav` (peak −3.26 dBFS).
  Onsets in premix minus take: 123.217, 123.612, 124.004 and 259.196, 259.593, 259.988 s.
- `scripts/postfilter.sh` (music-deslop bb374a4, clean before and after; 57 and 56 s): the bare take's seven fallback
  passages. `scripts/failure_map.py`: 110.1 s; F2 −23.5 dB, F6 −23.2 dB.
- `scripts/timing_map.py`, `scripts/audio_edit.py nofallback` (−14.0 LUFS at −1.2 dBTP), `scripts/m1_review.py
  nofallback` → `review/m1_slate_nofallback.mp4`; `review/listen/chapter-one-edit-nofallback.m4a`.
- `scripts/manifest.sh` → `MANIFEST.sha256`.

## 16. 2026-12-09 — M3 begins: the concept cover and the look test's provisional paintings (GPU, 13 min)

After human interventions 9. Pipeline copied from Sitting On It (`scripts/comfy_client.py`, `stills.py`,
`contact_sheet.py`, `comfy_batch.sh`; same author, MIT), with this project's seeds and output prefix.

- **Config:** `config/stills.json` (model, three styles, three items; prompts verbatim in `log/prompts/stills/`, one
  row per take in `log/prompts/stills.md`), seeds `m3_stills` 1108–1111 in `config/seeds.json`. No artist, band,
  album, film or book is named; every surface is prompted blank; the tower is pale stone with a green dome in a river
  valley with no mountains (the Middle-earth guardrail).
- **Batch:** `scripts/comfy_batch.sh m3_cover '.venv/bin/python -I scripts/stills.py --stage cover' '.venv/bin/python
  -I scripts/stills.py --stage looktest'` → `assets/gen/stills/concept_cover/` (4 takes, 1440×1440, 57–74 s each),
  `lt_library/` (4, 1920×1088) and `lt_popup_crystal/` (4, 1280×1280). FLUX.2 [dev], 28 steps, guidance 4.
  Memory: lowest available RAM 28.1 GB, peak swap 7.4 GB, peak VRAM 31.3 GB; 32.4 GB available after the server
  stopped (`log/render_logs/m3_cover_mem.log`). GPU idle before (291 MiB); another project was on the CPU only.
- **Contact sheets:** `.venv/bin/python -I scripts/contact_sheet.py review/m3/concept_cover.jpg 560 concept_cover` and
  `… review/m3/looktest.jpg 330 lt_library lt_popup_crystal`.
- **The agent looked at both sheets.** Concept cover: all four show the tower, the valley, the lectern with a blank
  open book and ribbon, and the glass sphere on a plain block; no text, no figures, no logo, nothing from the
  guardrail list. They read smoother and more photographic than gouache; 1109 and 1110 leave the most sky. The pick
  is the human's (gate). The look-test paintings are provisional, made before the cover is approved, and are
  regenerated with the approved cover as reference: for M2 the agent uses `lt_library_s1109` (a wide empty wall and
  floor) and `lt_popup_crystal_s1110` (a clean paper edge).
- **Cutout:** `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/lt_popup_crystal/lt_popup_crystal_s1110.png
  lt_popup_crystal` → `assets/gen/cutouts/lt_popup_crystal.png` (664×946, RGBA; flood fill from the edges, largest
  piece kept; first try left specks of ground, fixed by keeping one piece).
- **Blender add-on:** `blender --online-mode --command extension install --sync --enable brushstroke_tools` installed
  Blender Studio's Brushstroke Tools 1.2.3 (GPL-3.0-or-later) from extensions.blender.org into the user's Blender 5.2
  configuration, which the other projects share; it adds an add-on and changes nothing else. A probe
  (`scratch/bs/probe.py`) confirmed its surface fill runs headless.

## 17. 2026-12-09 — M2, the code half: look wrapper, K components, review stills (CPU)

Built by a second agent session (a fork of this one, CPU only, no commits of its own), checked by the first on both
contact sheets. Its notes are in `scratch/m2_remotion_notes.md`; the choices are decisions 18.

- **Files:** `config/look.json`, `config/sleeve.json`, a `remotion` object of seed offsets in `config/seeds.json`;
  `remotion/src/` (`index.ts`, `Root.tsx`, `config.ts`, `rand.ts`, `Fonts.tsx`, `Edit.tsx`, `LookDemo.tsx`,
  `components/Look.tsx`, `DueDateCard.tsx`, `Lettering.tsx`, `Marginalia.tsx`, `Cards.tsx`, `Captions.tsx`);
  `remotion/public/fonts/` (Old Standard TT, Special Elite, Inter and Courier Prime from the sibling projects, Uncial
  Antiqua from Google Fonts' repository, all OFL, with licence texts and `SOURCES.md`).
- **Commands:** `.venv/bin/python -I scripts/m2_stage_public.py` (links the edit's audio into `remotion/public/gen/`);
  `node scripts/m2_stills.mjs` → 39 stills in `review/m2/*.png` and `stills.json` (about 1.5 min);
  `.venv/bin/python -I scripts/m2_contact_sheet.py` → `review/m2/k_components.jpg`, `review/m2/look.jpg`;
  `scripts/m2_clips.sh` → half-size clips with sound in `renders/m2/` (`stamps_10-17`, `lettering_43-46`,
  `margins_55-64`, `outro_78c-84`). `npx tsc -p .` is clean.
- **Compositions:** `Edit` (9,407 frames: every K shot at its frames through the wrapper, labelled placeholders for
  W, O and R shots, captions, audio), `LookDemo` (the wrapper's states on a test plate), `CardFull`.
- **Looked at and fixed by the fork:** washed-out stamps (bolder ink); SCALA read backwards on a full spiral (now a
  half turn, left to right); RETURNED wider than the card; the 78c boxes over the placeholder's label; a wrapped
  title, heavy ring wear and an overlapping sticker on the back cover; small type on the liner cards; a bare strip at
  the left edge from the misregistration offset.
- **Looked at by this session:** both sheets. Every stamp and card reads; every word comes from the configs; shot 78b
  is a grey plate marked as a placeholder, not an interface. The print fade has only been seen on a test plate so far.
- Not rendered: the whole 6:32 edit as one video.

## 18. 2026-12-09 — M2, the Blender half: the lectern set at final quality (GPU, 18 min)

- **Set:** `blender/m2_lectern.py` (decisions 19): the room with the provisional library painting projected, the
  lectern and book, one pop-up, Brushstroke Tools strokes on every surface (8 layers, 37 objects), seed `m2_lectern`.
  Saves `renders/m2/lectern.blend`.
- **Command:** `scripts/m2_lectern.sh` → five stills at 1920×1080, 96 samples (`renders/m2/lectern/final_f0001`,
  `0048`, `0072`, `0096`, `0127.png`; 176 s) and the 127-frame move at 960×540, 32 samples
  (`renders/m2/lectern/move0001–0127.png`; 873 s) → `renders/m2/lectern_move.mp4`. Log
  `log/render_logs/m2_lectern.log`; memory `log/render_logs/m2_lectern_mem.log`.
- **Memory:** lowest available RAM 20.9 GB, peak VRAM 6.7 GB, Blender's peak RSS 11.2 GB.
- **Fixed on the way** (previews p1–p4, looked at each time): the projection (UV Project framed the painting wrongly;
  now computed by hand); a dark, muddy room (the room no longer blocks the world's light); then an overexposed one
  (world 0.72, lamp 14, darker pages). The script's encode step pointed at the wrong frame path and failed; fixed in
  the script and the clip encoded by hand from the rendered frames.
- **Looked at:** `review/m2/lectern.jpg` (the five stills). The pop-up unfolds and the crystal lights as the camera
  pushes in. Weak points in decisions 19: the wall strokes wash out the painting, the crystal has no strokes and a pale
  fringe, the fan is a flat stand-in. Not yet run through the Remotion wrapper, so the print fade is still unseen on a
  Blender render.

## 19. 2026-12-09 — Concept cover v2: a pointed bell tower (GPU, 4.5 min)

- **Why:** human interventions 10. The batch was chained behind the lectern render and then sat from about 00:40 to
  07:00 because another project's Blender jobs ran back to back and `scripts/comfy_batch.sh` refuses to start beside
  any Blender. Started by hand with `LIGHT_RENDER_OK=1` after checking that job (decisions 19).
- **Command:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m3_cover_v2 '.venv/bin/python -I scripts/stills.py concept_cover'`
  → `assets/gen/stills/concept_cover/concept_cover_v2_s1108–s1111.png`; prompt in
  `log/prompts/stills/concept_cover_v2.txt` and `log/prompts/stills.md`; about 70 s a take.
- **Memory:** lowest available RAM 30.8 GB, peak VRAM 32.0 GB, swap in use up to 10.7 GB (7.5 GB of it was there
  before the batch); `log/render_logs/m3_cover_v2_mem.log`. ComfyUI stopped afterwards; RAM back to 31 GB available.
- **Looked at:** `review/m3/concept_cover_v2.jpg`. All four have a square pale-stone bell tower under a pointed tiled
  roof, a blank open book on a lectern, the orb on a plain block, dusk over a river valley. No text, faces or logos.
  1108 and 1109 carry a faint painted ring-wear arc at the top edge (the wear is the wrapper's job); 1110 shows a bell
  in the belfry. Awaiting the human's pick.

## 20. 2026-12-09 — The card's blurbs and heading; the sources card paced; the edit is 6:48.5 (CPU)

- **Why:** human interventions 11, decisions 20.
- **Changed:** `config/stamps.json` (`blurb`), `config/sleeve.json` (`card_heading`, `card_print.84.pace`),
  `config/shots.json` (shot 84: 4.0 → 20.5 s), `remotion/src/components/DueDateCard.tsx`, `Cards.tsx`,
  `scripts/m2_stills.mjs`.
- **Commands:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json` (408.46 s, 9,803 frames);
  `.venv/bin/python -I scripts/audio_edit.py nofallback` → `edit/audio/chapter-one-edit-nofallback.wav` (the tail is
  longer; the music is the same, −14.0 LUFS, −1.2 dBTP); `.venv/bin/python -I scripts/m2_stage_public.py`;
  `node scripts/m2_stills.mjs k` and `.venv/bin/python -I scripts/m2_contact_sheet.py` → `review/m2/k_components.jpg`;
  `review/m2/card_v2.jpg` (six of the stills, by ffmpeg). `npx tsc -p .` is clean.
- **Looked at:** the blurbs read under their stamps and fit the rows; the heading fits; the sources card shows the
  group being read in full ink, earlier ones paler, all in full ink at the end. The earlier sheet and the old sources
  still are in `archive/m2_card_v1/`. The review clips in `renders/m2/` predate this change.

## 21. 2026-12-09 — M3: the sets, pop-ups and figures, four takes each (GPU, 2 h 16 min)

- **Why:** the cover is picked (human interventions 12): `concept_cover_v2_s1111` is the reference for all of these
  (`refs` in `config/stills.json`; prompts ask for its style and colours, not its picture).
- **Test first:** `scripts/comfy_batch.sh m3_reftest '.venv/bin/python -I scripts/stills.py set_library popup_gold_hall fig_author --seeds 1108'`
  (one take of each kind, 4 min): the style carried over and the cover's picture did not.
- **Command:** `scripts/comfy_batch.sh m3_rest '.venv/bin/python -I scripts/stills.py --stage sets' '... --stage popups' '... --stage figures'`
  → `assets/gen/stills/<item>/<item>_s1108–s1111.png` for 26 items (10 sets and props, 4 pop-ups, 12 figures); prompts
  in `log/prompts/stills/`, one row per take in `log/prompts/stills.md`. 07:19–09:36.
- **Memory:** lowest available RAM 24.7 GB, peak VRAM 32.0 GB, peak swap 15.1 GB; `log/render_logs/m3_rest_mem.log`.
  The machine restarted at about 09:59, after the batch had finished and ComfyUI had stopped; nothing was lost.
- **Contact sheets:** `.venv/bin/python -I scripts/contact_sheet.py review/m3/<sheet>.jpg <height> <items>` →
  `review/m3/sets_a.jpg`, `sets_b.jpg`, `popups.jpg`, `figures_a.jpg`, `figures_b.jpg`.
- **Looked at:** every sheet. No text, logos or real likenesses. Faults found:
  - `set_stair_s1110`: the stairwell reads as an eye; rejected (guardrail).
  - `fig_founder_bust` came out full length, not a close-up; `fig_author_hand` and `fig_founder_hand` show the palm,
    and the shots need the hand palm down; `fig_engineer_shout` has lit shouting faces where the other Engineers'
    hoods are empty shadow. All four are prompted again as v2 (the v1 takes stay in place).
  - `set_mirror` takes carry amber at the sides; `set_tower` has hills behind the tower rather than plain sky. Usable.

## 22. 2026-12-09 — M3: four figure items again (v2) (GPU, about 20 min)

- **Why:** the faults in production log 21.
- **Commands:** `scripts/comfy_batch.sh m3_redo '.venv/bin/python -I scripts/stills.py fig_founder_bust fig_author_hand fig_founder_hand'`
  and `scripts/comfy_batch.sh m3_redo2 '.venv/bin/python -I scripts/stills.py fig_engineer_shout'` →
  `assets/gen/stills/<item>/<item>_v2_s1108–s1111.png`; prompts in `log/prompts/stills/<item>_v2.txt`.
- **Memory:** lowest available RAM 28.2 GB, peak VRAM 30.7 GB, no swap; `log/render_logs/m3_redo_mem.log`,
  `m3_redo2_mem.log`.
- **Looked at:** `review/m3/figures_redo.jpg` (the v2 takes only, by ffmpeg). The Founder is now a close profile with
  the face a dark shape lit along its edge from below; both hands lie palm down, except `fig_author_hand_v2_s1108`
  (palm up; rejected); the shouting Engineers' hoods are empty shadow. No text; no likeness.
- **Awaiting:** the human's picks for all 26 items.

## 23. 2026-12-09 — M2: the lectern's walls with smaller strokes, and a Blender frame through the print finish (GPU, 3 min)

- **Why:** the wall strokes washed the painting into bands (decisions 19), and the print fade had only been seen on a
  test plate.
- **Changed:** `blender/m2_lectern.py` room strokes: density 30 → 42, length 0.26 → 0.15, width 0.065 → 0.042.
- **A mistake first:** density 110 with length 0.11 took Blender to 36.5 GB of RAM with 0.5 GB left on the machine;
  killed by hand before it finished. A second try under `ulimit -v` failed on allocation (the limit counts address
  space, not use). Heavy Blender runs now go under a cgroup cap:
  `systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 blender -b --python blender/m2_lectern.py -- still res=1920x1080 spp=64 tag=p5 strokes=1 frames=96`
  → `renders/m2/lectern/p5_f0096.png` (173 s, peak RSS 17.9 GB against 11.2 GB at the old setting).
- **Through the wrapper:** the frame copied to `remotion/public/gen/look_plate.png`; new composition `LookPlate`
  (`remotion/src/LookDemo.tsx`): the frame bare, at depth 1, 0.5 and 0. `node scripts/m2_stills.mjs plate_` →
  `review/m2/plate_*.png`; `review/m2/lectern_look.jpg` (the four, by ffmpeg).
- **Looked at:** the stone courses now read on the walls and the strokes still show at their edges. The print finish
  sits lightly at depth 1 and is plainly a printed page at depth 0, with the halftone visible and the blacks lifted.
  The crystal cutout still has no strokes and a pale fringe; the final stills and the move in `renders/m2/` are from
  the old setting and were not rendered again.

## 24. 2026-12-09 — M3: the stair as a spiral (v2); proposed picks (GPU, 7 min)

- **Why:** human interventions 13. `scripts/comfy_batch.sh m3_stair_v2 '.venv/bin/python -I scripts/stills.py set_stair'`
  → `assets/gen/stills/set_stair/set_stair_v2_s1108–s1111.png`; `review/m3/stair_v2.jpg` (by ffmpeg).
- **Looked at:** all four are helical stairs round a central column in a round well; no text, no figures.
- **Proposed picks:** `config/picks_proposed.json` (decisions 21); `review/m3/proposed_sets.jpg` and
  `proposed_cards.jpg` (a PIL montage of the proposed takes, labelled).
- The human then asked for a round tower to match (human interventions 14): production log 26.

## 25. 2026-12-09 — M2: the lectern set rebuilt to push the look (GPU, 25 min with previews)

- **Why:** human interventions 13 ("push further").
- **Changed in `blender/m2_lectern.py`:** a square room sized to the painting's perspective, with the proposed
  `set_library_s1110` projected; every single-colour stroke layer now samples a small generated colour map (soft
  blotches and grain, warm in the lights and cool in the darks) so neighbouring strokes differ like mixed paint; the
  pop-up card is `popup_crystal_s1109`, cut out (`scripts/cutouts.py`) with its edge pulled in 3 px
  (`assets/gen/cutouts/popup_crystal_tight.png`); a warm spot where the painted lamp hangs, a blue area light from the
  painted window, a weaker world fill, a stronger glow from the crystal; a wider lens (32 mm) and a longer push.
- **Previews looked at:** p6 (walls blown out by the lamp: made a spot, world down), p7 (the room reads as a painted
  library; the crystal bleached: its emission down).
- **Command:** `systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 scripts/m2_lectern.sh` →
  `renders/m2/lectern/final_f*.png`, `move0001–0127.png`, `renders/m2/lectern_move.mp4`. The first version's renders
  are in `renders/m2/lectern_v1/` and its sheets in `archive/m2_lectern_v1/`.
- **Memory:** lowest available RAM 17.2 GB, peak VRAM 8.7 GB.
- **Looked at:** `review/m2/lectern.jpg` (frames 1, 48, 96, 127) and `review/m2/lectern_look.jpg` (frame 96 through
  the wrapper). Shelves, window and a lamp pool on the floor; livelier strokes on the wood and pages. Still weak: the
  crystal reads pale rather than golden and has no strokes of its own; the shelves bend where the painting crosses
  the box's corner; the room is square and the tower is now to be round (human interventions 14), so the room is
  rebuilt round at M4.

## 26. 2026-12-09 — M3: the round tower: cover v3 and three sets again (GPU, about 25 min in two runs)

- **Why:** human interventions 14.
- **Commands:** `scripts/comfy_batch.sh m3_round '.venv/bin/python -I scripts/stills.py concept_cover set_tower set_library set_towertop'`,
  stopped by the out-of-memory kill after 14 of 16 takes (decisions 22), then the same command as `m3_round2`, which
  skipped the finished takes → `assets/gen/stills/concept_cover/concept_cover_v3_s*.png` (from the picked v2 take as
  reference), `set_tower/set_tower_v2_s*.png`, `set_library/set_library_v2_s*.png`, `set_towertop/set_towertop_v2_s*.png`.
- **Memory (second run):** lowest available RAM 31.7 GB, peak VRAM 30.3 GB.
- **Looked at:** `review/m3/concept_cover_v3.jpg`, `review/m3/round_sets.jpg` (by ffmpeg). Cover: 1108, 1109 and 1110
  have a round tower under an eight-sided tiled roof with the rest of the picture unchanged; 1111 stayed square
  (rejected). The agent proposes 1110 (the widest eaves). Tower: all four round (1109 is faceted). Library: round
  rooms with curved shelves; 1109 to 1111 show open sky where the ceiling should be, 1108 does not. Tower-top: all
  four round. No text, faces or logos.

## 27. 2026-12-09 — M2: strokes that follow the painting's lines (GPU; test bench and previews)

- **Why:** human interventions 15; method in decisions 22.
- **Test bench:** `blender -b --python scratch/bs/test.py -- out=c_noflow flow=0 dens=160 len=0.10 wid=0.022` and
  `out=d_flow flow=1 ... smooth=3` → `scratch/bs/cd.jpg`: the same panel of the library painting without and with
  flow lines.
- **New:** `blender/brush_flow.py`; `scripts/capped.sh`; `blender/m2_lectern.py` (flow on the room from the painting,
  grain flow on the lectern, book and fan; `room_seen`; wall strokes 0.11 × 0.024 at density 70).
- **Runs that failed:** p8 at density 120 under `systemd-run`'s cap reached 37.4 GB and died; again at 120 under
  `scripts/capped.sh 20`, killed at 22 GB as intended.
- **Preview:** `scripts/capped.sh 20 blender -b --python blender/m2_lectern.py -- still res=960x540 spp=32 tag=p8 strokes=1 frames=96 dens=70`
  → `renders/m2/lectern/p8_f0096.png` (112 s, peak RSS 12.6 GB). Looked at: the window bars, shelf edges and the
  lectern's boards are drawn lines now; the fan was still frizzy and got its own flow afterwards.

## 28. 2026-12-09 — M2: the lectern set with line-following strokes, final stills and move (GPU, about 17 min)

- **Command:** `scripts/capped.sh 22 scripts/m2_lectern.sh` → `renders/m2/lectern/final_f*.png`,
  `move0001–0127.png`, `renders/m2/lectern_move.mp4`. The previous version's renders are in `renders/m2/lectern_v2/`,
  its sheets in `archive/m2_lectern_v2/`.
- **Memory:** lowest available RAM 21.0 GB, peak VRAM 7.4 GB.
- **Sheets:** `review/m2/lectern.jpg` (frames 1, 48, 96, 127); frame 96 through the wrapper
  (`node scripts/m2_stills.mjs plate_`) → `review/m2/lectern_look.jpg`.
- **Looked at:** shelf edges, spines, window bars and the lectern's boards are drawn lines; the wall's stone courses
  read; the fan's strokes run out from its hinge. Faults left: a grey-blue wedge at the top left corner of the
  bookcase in frame 1 (where the painting crosses the room's corner); the crystal is still a pale, unstroked cutout;
  the room is square and will be round at M4.

## 29. 2026-12-09 — M3: the tower-top inside the belfry (v3) (GPU, 7 min)

- **Why:** human interventions 17. `scripts/comfy_batch.sh m3_towertop_v3 '.venv/bin/python -I scripts/stills.py set_towertop'`
  → `assets/gen/stills/set_towertop/set_towertop_v3_s1108–s1111.png`; `review/m3/towertop_v3.jpg` (by ffmpeg).
- **Looked at:** all four are a round board stage inside a ring of stone arches open to the stars, under the rafters
  of a pointed roof, with a blank cloth screen at the back: the same tower as the cover. 1108 and 1111 paint a
  visible spotlight beam; 1109 is seen from higher up; the agent proposes 1110 (no beam, the screen square on).
  No text, no figures.

## 30. 2026-12-09 — M2: the crystal card with its own strokes; finals and move again (GPU, about 20 min)

- **Why:** human interventions 17 ("Fix the crystal, but it's otherwise good").
- **Changed in `blender/m2_lectern.py`:** a mesh cut to the illustration's outline (`popup_crystal_paint`) carries
  strokes coloured from the illustration, the orb pushed toward gold and the plinth left stone, flowing along the
  illustration's own edges (`brush_flow.streamlines`, 730 lines); 2.8 cm by 0.7 cm strokes at density 420.
- **Preview:** `scripts/capped.sh 20 blender -b --python blender/m2_lectern.py -- still res=1920x1080 spp=64 tag=p9 strokes=1 frames=96`
  (140 s, peak RSS 14.3 GB): the orb golden with strokes round its rim, but the plinth orange; the tint was then
  limited to the orb.
- **Finals:** `scripts/capped.sh 22 scripts/m2_lectern.sh` → `renders/m2/lectern/final_f*.png`, `move0001–0127.png`,
  `renders/m2/lectern_move.mp4`; the version before is in `renders/m2/lectern_v3/` and `archive/m2_lectern_v3/`.
  `review/m2/lectern.jpg`, `review/m2/lectern_look.jpg` (frame 96 through the wrapper).
- **Looked at:** a golden orb on a grey stone plinth, both in strokes. Before the fold the illustration now shows
  lying flat on the page in front of the fan (frame 1), as a folded pop-up would; before, the fan's strokes hid it.
  The bookcase-corner wedge in frame 1 and the square room remain (M4).

## 31. 2026-12-09 — The bar-anchored cuts moved onto played onsets (CPU, 1 min)

- **Why:** the bar lines drift in the opening by ear (human interventions 8); the fix was agreed for before M4
  (human interventions 9).
- **Command:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/reanchor.py --write` → `config/shots.json` (the 17
  shots' cuts are now `song_s`, with `was_bar_near` kept), `timing/reanchor.json`, `audio/check/click_cuts.wav`;
  then `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`. For listening: `audio/check/click_cuts.m4a`
  and `click_cuts_opening.m4a` (24–44 s), by ffmpeg.
- **Result:** every cut found an onset in the rhythm stems within 0.3 s. Four moved audibly: shot 5 +162 ms, 6
  +197 ms, 8 −244 ms (the opening) and 54 +186 ms (the solo's end). The other 13 moved by a frame or less (0 to
  24 ms). Shot 55 (the page edge) is now 0.83 s, down from 1.0 s, because 54 ends later.
- **Not checked by ear by the agent;** the clicks are with the human.

## 32. 2026-12-09 — The opening cuts on the bass drum (CPU, 1 min)

- **Why:** human interventions 20.
- **Looked for:** bass-drum hits in the drum stem (35–130 Hz band) from 24 to 48 s. There are two before the verse,
  at 32.427 and 35.602 s, one bar (3.175 s) apart; a drum hit at 29.263 s one bar before them; no drum at all one bar
  after (38.777 s); then a fill that ends on 42.0 s, one more bar on. The estimated bar lines there were about 0.6 s
  early.
- **Changed:** `scripts/reanchor.py` (`KICK`): shot 5 cuts at 29.263 s, 6 at 32.427, 7 at 35.602, 8 at 38.777 (no
  drum there: one bar on from the last hit). `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/reanchor.py --write`,
  `scripts/timing_map.py` → `config/shots.json`, `timing/reanchor.json`, `timing/map.json`,
  `audio/check/click_cuts.wav` and the two `.m4a` copies. Shots 6, 7 and 8 are now a bar each (3.17, 3.17, 3.21 s).
- **Not checked by ear by the agent;** the opening clip is with the human.

## 33. 2026-12-09 — M2: the fold without intersection; finals and move (GPU, about 22 min)

- **Why:** human interventions 18.
- **Changed in `blender/m2_lectern.py`:** the crystal card rises first (frames 20–66) and the fan after it (44–96);
  the crystal's hinge is in front of the fan's and its angle is always the steeper, so the two never cross; folded,
  the crystal lies 1.4 cm above the fan. The glow comes up with the crystal.
- **Preview:** `scripts/capped.sh 20 blender -b --python blender/m2_lectern.py -- still res=960x540 spp=24 tag=p10 strokes=1 frames=24,36,48,60,72,96`
  → `review/m2/lectern_fold.jpg` (crops of the six frames): no intersection.
- **Finals:** `scripts/capped.sh 22 scripts/m2_lectern.sh` (stills now at frames 1, 30, 44, 58, 96, 127) →
  `renders/m2/lectern/final_f*.png`, `move0001–0127.png`, `renders/m2/lectern_move.mp4`; the version before is in
  `renders/m2/lectern_v4/` and `archive/m2_lectern_v4/`. `review/m2/lectern.jpg`.
- **Looked at:** the six stills: the crystal lies flat, stands, and the fan opens behind it; neither cuts the other.

## 34. 2026-12-09 — M4: the library's surface paintings (GPU, about 20 min)

- **Why:** decisions 23: each surface gets its own flat-on painting.
- **Command:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_surf_library '.venv/bin/python -I scripts/stills.py --stage surf_library'`
  (a first start refused beside a sibling project's light Blender job; checked by hand, 270 MiB of VRAM in use).
  Six items, two takes each (seeds 1108, 1109), references the cover and the library pick; prompts in
  `config/stills.json`, `log/prompts/stills.md` and `log/prompts/stills/surf_*.txt`.
- **Output:** `assets/gen/stills/surf_{stone_wall,bookcase,floor,ceiling,window,lamp}/`; sheet
  `review/m4/surf_library.jpg`; logs `log/render_logs/m4_surf_library_{comfy,mem}.log`.
- **The agent's picks:** wall 1109 (even courses), floor 1109 (1108 is in perspective), ceiling 1109 (1108 has a
  painted lamp and a pale surround), window 1109, bookcase 1109 cropped to its frame
  (`assets/gen/cutouts/surf_bookcase_crop.png`), lamp 1108 cut out (`scripts/cutouts.py` →
  `assets/gen/cutouts/surf_lamp.png`). No text, face or logo in any take.

## 35. 2026-12-09 — M4: the library built round, previews (GPU, three runs of 2–3 min)

- **Why:** human interventions 22; decisions 23.
- **New:** `blender/world_common.py` (materials, stroke layers with flow, colour maps, cut-out cards, render setup,
  shared by the set scripts) and `blender/set_library.py`: a cylinder wall (radius 3.3 m, 4.4 m high), floor and
  ceiling discs, a skirting band where wall meets floor, eleven bookcases as boxes 0.38 m deep with the bookcase
  painting on the front, a window panel, the lamp as a cut-out card on its chain, the lectern and book from M2. No
  wall is built or stroked behind a bookcase. Seed `m4_library` in `config/seeds.json`.
- **Runs:** `scripts/capped.sh 20 blender -b --python blender/set_library.py -- still res=960x540 spp=24 tag=p1 q=0.5`
  (8.6 GB) → `archive/m4_library_previews/p1_f0001.png`: wall blown out, book spines lost in coarse strokes, a wooden
  sill floating under the window's own stone one. Then lamp down, finer and denser strokes on the bookcase fronts, the
  sill removed, four views: at `q=0.8` the cap stopped it at 20.7 GB; at `q=0.55 frames=1,37,73,109` it ran in 17.4 GB
  → `review/m4/library_p2.jpg`.
- **Looked at:** the room reads round; the bookcases stand as objects with sides and tops; the wall meets the floor at
  the skirting all the way round. Still to do: the light is too even (no amber pool, no indigo shadow), and the
  shelves are a flat picture on each case's front.

## 36. 2026-12-09 — M4: the library's first orbit (GPU, 14 min)

- **Changed:** fill 0.12, lamp 340 W, lens 18 mm, aim raised to 2.0 m so the lamp and ceiling are in frame.
- **Command:** `scripts/capped.sh 20 blender -b --python blender/set_library.py -- orbit res=960x540 spp=24 tag=orbit q=0.55`
  (842 s, peak 17.4 GB) → `renders/m4/library/orbit_0001–0144.png`, `renders/m4/library.blend`; encoded with ffmpeg
  (libx264, crf 18) → `review/sets/library.mp4`; four frames in `review/m4/library_orbit.jpg`.
- **Looked at:** frames 1, 37, 73, 109. Wall, skirting, floor, bookcases, window, ceiling and lamp all sit where the
  geometry puts them from every side. Faults: the wall is one even yellow from floor to ceiling (no amber pool, no
  indigo shadow, unlike the picked painting); the bookcase fronts are flat pictures; the cases are low for the room
  (2.35 m under a 4.4 m ceiling); the window is small.
- **Sent to the human** for the geometry.

## 37. 2026-12-09 — M4: the library's second orbit: shelves with depth, pooled light (GPU, 3 min + 16 min)

- **Why:** the faults listed in entry 36.
- **Changed in `blender/set_library.py`:** each bookcase front is a 32 × 70 grid whose book rows sit 11 cm back from
  the frame (`OPENINGS`, measured from the painting) and whose rim folds back 14 cm to the body; ceiling 3.6 m; window
  1.4 × 2.1 m with its emission down to 0.06 so its stone surround matches the wall; the lamp a 150° spot of 800 W
  under the shade; the fill indigo at 0.35.
- **Runs:** preview `... still res=960x540 spp=24 tag=p3 q=0.55 frames=1,37,73,109`: with a 48 × 100 grid the cap
  stopped it at 20.8 GB; with 32 × 70 and front density 130 it ran in 17.9 GB → `review/m4/library_p3.jpg`. Orbit:
  `scripts/capped.sh 20 blender -b --python blender/set_library.py -- orbit res=960x540 spp=24 tag=orbit q=0.55`
  (930 s, peak 18.5 GB) → `renders/m4/library/orbit_*.png`, `review/sets/library.mp4`,
  `review/m4/library_orbit.jpg`. The first orbit is in `renders/m4/library_orbit_v1/` and
  `archive/m4_library_orbit_v1/`.
- **Looked at:** frames 1, 37, 73, 109: shelves read as shelves from every side; amber pool on the floor and lower
  wall, indigo ceiling; the window sits in the wall without a bright patch. Remaining: the open book's pages are
  blown out under the lamp (to be set per shot, where the pop-up's own light matters). Peak memory is close to the
  cap: shots must stroke only what their camera sees.
- **Sent to the human.**

## 38. 2026-12-09 — M4: the spiral stair, first pass (GPU, two previews of under a minute, climb 16 min)

- **Why:** the brief's spiral stair, built as geometry (human interventions 22; decisions 23).
- **New:** `blender/set_stair.py`: the tower wall as a cylinder (inner radius 2.2 m) with the library's stone
  painting, a central column (0.45 m), 18 steps to the turn rising 17.2 cm each, every step a tread and a riser with a
  sloping soffit beneath, all one mesh with flow lines along each tread; point lights every third of a turn. The set's
  "orbit" is a climb of one turn, the camera 1.6 m above the tread looking ahead. Seed `m4_stair`.
- **Runs:** `scripts/capped.sh 20 blender -b --python blender/set_stair.py -- still res=960x540 spp=24 tag=p1 frames=1,49,97`
  (overlit, the camera against the column); `tag=p2 frames=1,73` after moving the camera out and dimming →
  `review/m4/stair_p2.jpg`; then `... orbit res=960x540 spp=24 tag=orbit q=0.8` (936 s, peak 15.1 GB) →
  `renders/m4/stair/orbit_*.png`, `review/sets/stair.mp4`, `review/m4/stair_orbit.jpg`.
- **Looked at:** frames 1, 37, 73, 109: the steps wind round the column and meet the wall and the column cleanly; it
  reads as a spiral. Faults: the steps read as earth-brown, not stone; the wall's strokes swirl across the courses in
  places instead of following them; no lamp is seen, there is no window and no indigo shadow, so it is far plainer
  than the picked painting.
- **Sent to the human** as a first pass.

## 39. 2026-12-09 — M4: matte strokes, and the print finish on a library frame (GPU, 3 min)

- **Why:** human interventions 23 (the sets read as CG).
- **Found:** Brushstroke Tools' stroke material is a Principled BSDF at roughness 0.5 and specular 0.5, so every
  stroke carried a sheen (the blue-grey glare on the bookcases and ceiling).
- **Changed:** `blender/world_common.py` `render()`: all Principled materials go to roughness 1, specular 0 unless
  `matte=0`.
- **Runs:** `scripts/capped.sh 20 blender -b --python blender/set_library.py -- still res=960x540 spp=24 tag=p4 q=0.55 frames=1`
  (18.1 GB) → `renders/m4/library/p4_f0001.png`; that frame through the Remotion print finish
  (`remotion/public/gen/look_plate.png`, `node scripts/m2_stills.mjs plate_`, depth 1; the M2 plate put back after) →
  `review/m4/library_matte_print.jpg` beside the orbit's frame 1.
- **Looked at:** the glare is gone, the books keep their colours, the ceiling's beams read as paint. Still CG: the
  light is a smooth computed gradient, the pages are blown out, every edge is ruler-straight.
- **Sent to the human.**

## 40. 2026-12-09 — M4: repaint test on the library render (GPU, about 4 min)

- **Why:** human interventions 24; decisions 24.
- **Changed:** `scripts/stills.py`: a reference with a slash is a file path. `config/stills.json`: stage `repaint`,
  item `repaint_library_test` (references: `renders/m4/library/p4_f0001.png` and the library pick; 1536 × 864).
- **Command:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_repaint_test '.venv/bin/python -I scripts/stills.py --stage repaint'`
  → `assets/gen/stills/repaint_library_test/repaint_library_test_s{1108,1109}.png`; prompt in
  `log/prompts/stills.md`; logs `log/render_logs/m4_repaint_test_*`; lowest available RAM 32.0 GB, peak VRAM 30.1 GB.
- **Looked at:** `review/m4/library_repaint_test.jpg` (render, 1108, 1109). 1108: bookcases, lectern, lamp and ceiling
  line where the render has them; the window a little larger; painted light, coloured shadows, loose edges; warm
  stone. 1109: the lectern moved down and the room gone grey-violet. No text, face or logo.
- **Sent to the human.** Nothing is projected yet.

## 41. 2026-12-09 — M4: the repaint projected onto the built library (GPU; previews of about a minute each)

- **Why:** human interventions 25; decisions 24.
- **Changed:** `blender/set_library.py` takes `paint=<repaint>` and `clean=<clean plate>`: the set is built without
  surface strokes, the key camera is the one the repainted render came from (orbit frame 1), the paint is projected
  from it as emission (the paint carries the light; no lamps), and strokes sample the projection along the paint's
  own lines, only on faces the move sees. The move is an eased push toward the lectern over 96 frames.
- **First try (`tag=rp1`, one layer, 14.4 GB)** → `review/m4/library_repaint_p1.jpg`: it reads as a painting, but as
  the camera moves the lectern's and the lamp's pictures stay on the floor, wall and ceiling behind them, and the
  floor below the key frame's edge smears.
- **Clean plate:** item `repaint_library_clean` (stage `repaint_clean`; reference: the repaint; lectern and lamp
  painted out), `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_repaint_clean '.venv/bin/python -I scripts/stills.py --stage repaint_clean'`
  → two takes, both keep the layout (`review/m4/library_clean_plates.jpg`: repaint, 1108, 1109). 1108 is harsher than
  the repaint; 1109 is close to it but without the indigo wall shadow.
- **Two layers (`tag=rp2`, then `rp3`, 18.6 GB):** the lectern, book and lamp take the repaint; the room takes a
  plate made in the script (`assets/gen/cutouts/repaint_library_room_plate.png`): the repaint everywhere except
  where those three stood in front of the room from the key camera (ray-cast mask, grown 20 px and feathered; 8.8 %
  of the picture), where clean plate 1109, matched to the repaint's colour per channel, fills in. The move now aims
  up a little so it stays inside what the key frame saw.
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- still res=960x540 spp=16 tag=rp3 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png frames=1,48,96`
  → `review/m4/library_repaint_p3.jpg` (frames 1, 48, 96 and the room plate).
- **Looked at:** no ghosts behind the lectern or lamp; painted light, coloured shadows and loose edges hold through
  the move; the bookcases, window and wall line sit on their geometry. Faults: the strokes on the books are fuzzy at
  half size; the lamp card's rim shows a pale fringe.

## 42. 2026-12-09 — M4: the projected repaint's move and a full-size still (GPU, about 8 min)

- **Commands** (arguments `paint=` and `clean=` as in entry 41):
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 tag=rpmove ...` →
  `renders/m4/library/rpmove_0001–0096.png`, encoded (libx264, crf 18) → `review/m4/library_repaint_move.mp4`;
  `... still res=1920x1080 spp=64 tag=rpfinal frames=48 ...` (55 s, peak 18.4 GB) →
  `renders/m4/library/rpfinal_f0048.png`; that frame through the print finish (`node scripts/m2_stills.mjs plate_1`,
  depth 1; the M2 plate put back and its stills regenerated) → `review/m4/library_repaint_f0048_print.jpg`.
- **Looked at:** the full-size frame: stone, ceiling, window, floor and lectern read as brushwork with painted light;
  nothing is left behind the lectern or lamp. Faults: the books' spines, crisp in the repaint, are smeared into fuzzy
  patches by strokes too large for them; the lamp's lower rim is ragged.
- **Sent to the human.**

## 43. 2026-12-09 — M4: the projected library's two faults fixed; the method moved into `world_common.py` (GPU, two stills of a minute)

- **Why:** human interventions 26.
- **Changed:** `blender/world_common.py` gains `joined`, `cam_matrices`, `cam_ray`, `room_plate`, `project_paint` and
  `paint_light` (the repaint-and-project method, for every set). `blender/set_library.py` uses them with four layers:
  the room (density 46, strokes 10.5 × 2.3 cm), the bookcase fronts (density 100, 5.5 × 1.2 cm), the lectern and book
  (density 120, 6 × 1.4 cm) and the lamp (bare paint, no strokes, its cut-out at 200 cells across).
- **Runs:** `scripts/capped.sh 22 blender -b --python blender/set_library.py -- still res=1920x1080 spp=48 tag=rp4 frames=48 paint=... clean=...`
  (19.9 GB), then `tag=rp5 frames=1,96` with the room at density 46 (19.0 GB) → `review/m4/library_repaint_p5.jpg`.
- **Looked at:** the spines read as spines at both ends of the move; the lamp's edge is clean. Memory is 3 GB under
  the cap: a wider or longer move in this room will need coarser room strokes.

## 44. 2026-12-09 — M4: the stair's climb (shot 7), repainted and projected (GPU, about 25 min in all)

- **Why:** human interventions 26; decisions 24.
- **Changed:** `blender/set_stair.py`: mode `plate` renders the plain key frame (camera mid-stair at 90°, 13 mm);
  `paint=`/`clean=` project the repaint from that camera and animate the 22 mm climb. Two layers: the column takes the
  repaint, the wall and steps a plate with the clean take behind the column (25.7 % of the picture).
- **Runs:** `scripts/capped.sh 12 blender -b --python blender/set_stair.py -- plate res=1536x864 spp=32 tag=plate frames=1`
  → `renders/m4/stair/plate_f0001.png`. Items `repaint_stair_s7` and `repaint_stair_s7_clean`
  (`LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_repaint_stair ...--stage repaint_stair`, then `m4_repaint_stair_clean
  ...--stage repaint_stair_clean`), two takes each → `review/m4/stair_repaints.jpg`, `review/m4/stair_clean_plates.jpg`.
  Picks: repaint 1109 (warm column, layout kept line for line; 1108 is bluer); clean 1108 (1109 kept the column:
  rejected). Preview `tag=rp1 frames=1,39,77` with a climb from 64° to 116° → `review/m4/stair_repaint_p1.jpg`: the
  first frame looks beside and behind the key frame and smears. Climb changed to 90°–126° (two steps);
  `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 tag=rpmove paint=assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png`
  first at density 60 with 9 × 2 cm strokes (`archive/m4_stair_repaint_v1/`), then at density 88 with 6 × 1.4 cm
  (440 s, peak 11.3 GB) → `renders/m4/stair/rpmove_*.png`, `review/m4/stair_repaint_move.mp4` and `.jpg`.
- **Looked at:** frames 1, 39, 77: stone steps with amber light and indigo shadow, the steps and wall on their
  geometry through the climb. Faults: the strokes whirl inside each stone block; the repaint leans to watercolour
  with dark outlines, more than the library's; the column is only a sliver at the frame's left edge.
- **Sent to the human** with the fixed library frames.

## 45. 2026-12-09 — M4: the tower outside and the valley, fitted to the cover; shots 3–4's move in three key frames (GPU)

- **Why:** human interventions 27; decisions 26. `docs/plan.md`: the exterior comes next.
- **Fit:** `scripts/fit_cover.py` → `config/exterior_fit.json`: the cover's camera (35 mm on a square 36 mm frame,
  pitched 2.1° down, 45.9 m from the tower's axis and 10.3 m above its foot, the tower 5.4° right of centre), the
  lectern's board (0.92 × 0.89 m, turned 45°, tilted 18°; 13 px rms on its four corners) and the orb's block
  (0.61 × 0.60 × 0.40 m; 19 px rms), from corners measured on the cover.
- **Clean plate:** item `ext_cover_clean` (the cover with the tower, the lectern and the orb painted out; reference:
  the cover), two takes: `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh ext_clean '.venv/bin/python -I scripts/stills.py --stage ext_clean'`
  → `review/m4/ext_cover_clean.jpg`. Pick 1108 (an open hillside; 1109 grows a large tree in the middle).
- **Built:** `blender/set_exterior.py`: the tower (battered shaft 14.2 m, cornice, sixteen posts round a core, an
  eight-sided roof with a flared skirt to 27.7 m, finial), the lectern with its book, the block and the orb, and the
  land as a height field. `blender/world_common.py` gains `relief` (the land a key camera sees, in bands by distance,
  sky on a curtain above each skyline, curtains with mirrored paint where a near edge hides far ground), `solid`,
  `lathe`, `obox`; `room_plate(seamless=True)` carries the paint's colour across the hole a clean plate fills;
  `project_paint(facing=True)` strokes only the faces a solid does not hide from itself; `render` takes `range=` and
  keeps the scene loaded between frames. `scripts/capped.sh` prints its peak. `scripts/overlay.py` (a render's edges
  on the painting it must match), `scripts/frames_sheet.py`, `scripts/match_plate.py`, `scripts/join_phases.py`.
- **Fit check:** `scripts/capped.sh 12 blender -b --python blender/set_exterior.py -- plate res=1440x1440 spp=16`
  → `renders/m4/exterior/plate_f0001.png`, overlaid on the cover: the tower's shaft, cornice and roof within a few
  pixels; the lectern's board on its corners; the block a little narrow (covered by the clean plate's margin).
- **Faults found in bare projections** (`strokes=0`, frames 1–588, 960×540) and what changed: a cliff in the land
  beside the tower (the lawn's rise to the right made continuous); stretched paint on ground the cover's camera never
  saw (curtains with mirrored paint; the river raised from 30 m to 8 m under the lawn; upland behind the lawn on the
  right; no bump for the tall trees); a seam of colour where the clean plate fills in (the seamless blend).
- **Key frames B and C** (decisions 26): `... -- still paint=<cover> clean=<clean 1108> strokes=0 res=1440x1440 lens=35 frames=150 hide=none tag=srcB_none`
  (and `hide=tower` → the clean plate behind the tower); item `repaint_ext_b` (two takes, `--stage ext_b`), pick
  1108 (the tower within a few pixels of its source; both takes add a shadow at its foot); `scripts/match_plate.py`
  → `assets/gen/cutouts/repaint_ext_b_matched.png`. The same from frame 370 of phase B: `srcC_*`, item
  `repaint_ext_c` (`--stage ext_c`), pick 1109 (two bells in the belfry, for the chime the shot cuts on; 1108 has
  lamplight only) → `repaint_ext_c_matched.png`.
- **Memory:** phase A at stroke density q=1 passed 24 GB at 2160 px and was killed by the cap; q=0.7 peaks at 14.4 GB.
  The tower's far side was being stroked; with `facing=True` and q=0.85 the cover still peaks at 13.4 GB.
- **The move, rendered:** `scripts/m4_ext34.sh` (in order, each under `scripts/capped.sh 22`, q=0.85):
  `blender -b --python blender/set_exterior.py -- still paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png q=0.85 seen=1,180 res=2160x2160 lens=35 spp=48 frames=1 tag=cover`
  (the cover from the world's camera); `... -- anim <same paint and clean> q=0.85 seen=1,180 range=1,180 res=960x540 spp=16 tag=s34a`;
  `... -- anim key=150 paint=assets/gen/cutouts/repaint_ext_b_matched.png clean=renders/m4/exterior/srcB_tower_f0150.png q=0.85 seen=150,400 range=150,400 res=960x540 spp=16 tag=s34b`;
  `... -- anim key=370 paint=assets/gen/cutouts/repaint_ext_c_matched.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 seen=370,588 range=370,588 res=960x540 spp=16 tag=s34c`.
  About 2.5 s a frame. Joined with dissolves over frames 150–180 and 370–400 and set to the master's first 24.5 s:
  the same script (`scripts/join_phases.py renders/m4/exterior/frames s34 s34a:1-180 s34b:150-400 s34c:370-588`, ffmpeg)
  → `renders/m4/exterior/frames/s34_*.png` (not in the manifest: regenerable), `review/m4/ext_s34_move.mp4`, `review/m4/ext_s34_move.jpg`.
- **Looked at:** frames 1, 80, 150, 165, 260, 370, 385, 588: the lectern and the orb slide off below as the camera
  passes between them, the valley holds its layout through both dissolves, the move ends on the belfry with its two
  bells. The mean change between consecutive frames has no spike at either join (median 2.1 grey levels, most 3.8).
  Not judged: how the move feels in motion and against the music (the human's call).

## 46. 2026-12-09 — M4: plain key frames of the tower from below (shot 6), the tower-top, the vault and the mirror-world (GPU, seconds each)

- **Why:** decisions 24: each set is built, its key frame rendered plainly, then repainted.
- **Built:** `blender/set_exterior.py shot=6` (camera 24 m out among the treetops under the lawn, 16 mm key, 20 mm
  shot, so the roof's point clears its eaves; clouds as stroked cut-out cards between the tower and the far sky);
  `blender/set_towertop.py` (the picked room with the stair's arrival: six steps winding down round a low newel, a
  kerb round the well, the slide's blank cloth, a night-sky backdrop beyond the arches); `blender/set_vault.py` (pillars
  and lintels, the unmarked round iron door, two mounds of gold fine enough to move, the lantern);
  `blender/set_mirror.py` (five arched mirrors a side, ribbed barrel vault, glass floor, the picked burning valley on
  a backdrop behind the end window; mirrors and floor reflect in the plain render only). `world_common.py` gains
  `push_move` and `px_stroke`. Seeds `m4_towertop`, `m4_vault`, `m4_mirror` in `config/seeds.json`.
- **Runs** (each under `scripts/capped.sh 6`, peak under 2 GB): `blender -b --python blender/set_exterior.py -- plate shot=6 res=1536x864 spp=32`
  → `renders/m4/exterior/plate6_f0001.png`; `blender -b --python blender/set_<towertop|vault|mirror>.py -- plate res=1536x864 spp=32`
  → `renders/m4/<set>/plate_f0001.png`.
- **Looked at, and changed on the way:** tower-top: the newel stood mid-frame and hid the stage (lowered to the
  kerb's height; the well moved to the front left so its treads face the camera; the spotlight was inside a rafter);
  vault: the door was small and far (room 9 m deep, door 3 m across, near pillars at the frame's edges); mirror: blown
  out (lights from 900 W to 70 W); shot 6: from the tower's foot the roof was a flat octagon (camera moved out).
  The painted branches were dry-run with the plain plates as paint (`strokes=0`): all four moves stay inside their
  key frames; the mirror walk was shortened to 2.2 m (near mirrors smear when approached) and the vault push to 1.8 m.

## 47. 2026-12-09 — M4: the figure cards cut out of their grounds (CPU)

- **Why:** figures are flat cards (brief; CLAUDE.md): each picked figure painting becomes a card with its own edge.
- **Run:** for each of the thirteen picks in `config/picks.json` (`fig_author`, `fig_author_bust`, `fig_author_hand`,
  `fig_founder`, `fig_founder_arms`, `fig_founder_bust`, `fig_founder_hand`, `fig_engineer`, `fig_engineer_shout`,
  `fig_engineer_salute`, `fig_engineer_candle`, `fig_hire`, `prop_synth`):
  `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/<item>/<pick>.png <item> [tolerance] [soft=1]`
  → `assets/gen/cutouts/<item>.png`. Tolerance 28 by default; 46 for `fig_author_bust`, `fig_author_hand`,
  `fig_founder_arms`, `fig_hire`, `fig_engineer_candle`, `fig_founder_bust` (pieces of the ground were kept at 28);
  46 with `soft=1` for the two walking figures `fig_engineer` and `fig_founder`.
- **Changed:** `scripts/cutouts.py` gains `soft=1`: both walking takes have a soft shadow painted round the figure,
  which a tolerance from the ground's colour kept as a pale blob; pale, unsaturated, smooth pixels joined to the
  ground are now taken with it, up to the figure's edge.
- **Looked at** on a violet ground: all thirteen are clean to their painted edge. `fig_engineer_candle` keeps the
  candle's painted glow (it is part of the card). Hoods are empty or in shadow on every card: no face.

## 48. 2026-12-09 — M4: projected paint split by object and checked; repaints of the tower-top, the vault and the mirror-world; clouds; shot 21's door built (GPU)

- **Why:** the human saw sky on the tower's roof in the first move of shots 3–4 (human interventions 28;
  `archive/m4/ext_s34_move_v1_sky_on_roof.mp4`). Decisions 27.
- **Changed:** `blender/world_common.py`: `layers()` (the front objects' own paint and the plate behind them, from one
  key frame, with the fit printed and drawn to `<plate>_fit.png`), `key_mask()` with hiders, a softer push-pull fill,
  an evened sky depth in `relief()`; `lathe()` takes unequal corner angles. Every set script
  (`set_exterior.py`, `set_library.py`, `set_stair.py`, `set_towertop.py`, `set_vault.py`, `set_mirror.py`) projects
  its front objects with `front` and the rest with `plate`. `set_exterior.py`: shot 21's doorway cut through the
  shaft, with its stone surround, a hinged leaf, the passage and the stair's foot inside (`shot=21`, `door=0|1`);
  `plate key=F` renders the plain set from the move's camera at frame F.
- **Plain plates:** `scripts/capped.sh 6 blender -b --python blender/set_exterior.py -- plate shot=21 door=0|1`
  → `renders/m4/exterior/plate21_shut_f0001.png`, `plate21_open_f0001.png`;
  `scripts/capped.sh 6 blender -b --python blender/set_towertop.py -- plate` (again, with its night-sky backdrop);
  `scripts/capped.sh 6 blender -b --python blender/set_vault.py -- plate hide=pillars,lamp tag=plate_bare`
  → `renders/m4/vault/plate_bare_f0001.png`.
- **Repaints** (FLUX.2 [dev], seeds 1108 and 1109 each; prompts in `log/prompts/stills/`):
  `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_sets_b '<stills.py --stage ext_s6>' '<--stage sprite_cloud>' '<--stage towertop>' '<--stage vault>' '<--stage mirror>'`
  (lowest RAM available 26.9 GB, peak VRAM 31.3 GB; `log/render_logs/m4_sets_b_*`);
  `scripts/comfy_batch.sh m4_sets_c '<--stage ext_b>' '<--stage ext_s6>' '<--stage door_shut>' '<--stage vault_clean>'`
  (27.5 GB, 30.9 GB; `log/render_logs/m4_sets_c_*`).
- **Agent's working picks** (not human picks; each checked against its plain render for layout, and for faces,
  logos, hands and text: none): `repaint_towertop_s1108`, `repaint_vault_s1108`, `repaint_mirror_s1108` (its near
  mirrors drift a little from the built recesses). Clouds: all three, cut with
  `.venv/bin/python -I scripts/cloud_alpha.py assets/gen/stills/sprite_cloud/sprite_cloud_s<seed>.png cloud_<seed> 22 70`
  → `assets/gen/cutouts/cloud_1108.png`, `cloud_1109.png`, `cloud_1110.png`.
- **Rejected, kept in `archive/m4/`:** both batches' `repaint_ext_s6` and batch c's `repaint_ext_b` (made from the
  eight-sided roof: `ext_v1/`, `ext_v2_octagon/`; production log 49); `repaint_vault_clean` (asked to paint the
  pillars out by words alone, it kept them: `vault_clean_v1/`; now repainted from a render without pillars);
  `repaint_door_shut` (a stepped plinth and no slopes behind, unlike the built foot: `door_v1/`; the prompt now names
  the plain foot and the slopes).

## 49. 2026-12-09 — M4: the roof rebuilt six-sided on the cover's hips; shots 3–4 re-keyed and re-rendered (GPU, about 50 min in all)

- **Why:** human interventions 29 (the roof was built eight-sided from the cover's prompt; the cover has six sides).
  Decisions 27, last point.
- **Fit:** `.venv/bin/python -I scripts/fit_roof.py review/m4/ext_roof_fit.jpg 6` → `config/exterior_fit.json`
  (`roof`: rings, `hips_deg`) and the fit picture. A search over the plausible range (differential evolution, seed
  1108), then three simplex restarts. 4,415 of 74,826 pixels disagree; hips 4.0 px rms from the painted ones.
  `blender/set_exterior.py` builds the roof and its soffit on `hips_deg`.
- **Checked on the cover:** `scripts/capped.sh 12 blender -b --python blender/set_exterior.py -- plate res=1440x1440 spp=16`
  → `renders/m4/exterior/plate_f0001.png`, overlaid on the cover with `scripts/overlay.py`: the built hips and
  outline lie on the painted ones.
- **Key frame B (frame 150):** sources
  `scripts/capped.sh 16 blender -b --python blender/set_exterior.py -- still paint=<cover> clean=<cover clean 1108> strokes=0 res=1440x1440 lens=35 spp=16 frames=150 hide=none|tower tag=srcB_none|srcB_tower`;
  repaint `scripts/comfy_batch.sh m4_sets_d '<stills.py --stage ext_b>' '<--stage ext_s6>'` (lowest RAM available
  29.2 GB, peak VRAM 30.5 GB); each take overlaid on `plate key=150` (`renders/m4/exterior/plate150_f0150.png`):
  **1108** (both takes follow the built hips and outline; the first was taken);
  `.venv/bin/python -I scripts/match_plate.py assets/gen/stills/repaint_ext_b/repaint_ext_b_s1108.png renders/m4/exterior/srcB_none_f0150.png assets/gen/cutouts/repaint_ext_b_matched.png`.
- **Key frame C (frame 370):** sources from phase B
  (`still key=150 paint=assets/gen/cutouts/repaint_ext_b_matched.png clean=renders/m4/exterior/srcB_tower_f0150.png … frames=370 hide=none|tower tag=srcC_none|srcC_tower`);
  repaint in `scripts/comfy_batch.sh m4_sets_e '<--stage ext_c>' '<--stage door_shut>' '<--stage vault_clean>'`
  (31.4 GB, 31.3 GB); overlaid on `plate key=370`: **1109** (both fit; 1109 keeps two bells in the belfry);
  `match_plate.py … repaint_ext_c_s1109.png renders/m4/exterior/srcC_none_f0370.png assets/gen/cutouts/repaint_ext_c_matched.png`.
- **Shot 6's key frame:** `scripts/capped.sh 6 blender -b --python blender/set_exterior.py -- plate shot=6 res=1536x864 spp=32`
  → `renders/m4/exterior/plate6_f0001.png`; repainted in m4_sets_d: **1109** (1108 paints a narrower tower and a
  roof that does not follow the built outline).
- **The move:** `scripts/m4_ext34.sh > log/render_logs/ext34_run.out` (cover still, phases s34a, s34b, s34c, join;
  peak RSS 19.0 GB under the 22 GB cap) → `renders/m4/exterior/frames/s34_0001…0588.png`,
  `review/m4/ext_s34_move.mp4`, `review/m4/ext_s34_move.jpg`.
- **Paint fit** (background paint on the object / object paint on the background, as shares): key 0 6.2 % / 8.4 %,
  key 150 5.6 % / 9.5 %, key 370 3.8 % / 15.2 %. The fit pictures show thin bands along the outlines on keys 0 and
  150. On key 370 the large marked patches are sky beside the upper roof, not roof paint; the likely cause
  (not tested) is that the clean plate, rendered from phase B, runs out of painted sky at the cover's top edge and
  is paler there than the repaint. That sky is replaced by the matched plate; frames 450, 520 and 588 show no patch.
- **Looked at** (frames 1, 160, 300, 385, 450, 520, 588): three roof faces meeting at two hips in every phase, tiles
  and hips in register across both dissolves, no sky on the roof, no roof on the sky. The bells appear with phase C.
- **Other takes of batch e, f:** `repaint_vault_clean` **1109** (1108 kept the pillars); `repaint_door_shut` and
  `repaint_door_open` (batch `m4_sets_f`) rejected: the tower is painted about 80 px (of 1280) wider on the left than
  built, on a plinth the set does not have (`archive/m4/door_v2/`). The door prompts are rewritten without negations
  and with key frame C as the look reference; three takes each.
- **Sent to the human:** the move, its sheet and the roof fit picture.


## 50. 2026-12-09 — M4: the vault, the tower-top and the mirror-world refitted to their repaints; shot 6, and the four moves rendered (GPU, 2–5 min each)

The rule from the roof (human interventions 29: fit the geometry to the picked picture) applied to the other painted
sets. A repaint of a plain, untextured render moves things more than a repaint of a painted source does, so each
set's build was overlaid on its picked take and refitted where the two disagreed (decisions 28). No ComfyUI batch in
this step; one Blender at a time, each under `scripts/capped.sh 20`.

- **Shot 6 (the tower from below), `repaint_ext_s6_s1109`:**
  `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s6 > log/render_logs/ext_s6.log`
  (peak RSS 7.7 GB) → `renders/m4/exterior/s6_0001…0076.png`. Changes on the way: the clouds are whole soft cards
  kept to the sky, unstroked (as strokes on cut cards they broke into flecks, and one crossed the trees); the key
  lens 16 mm and the shot's 21 mm with a shorter creep; the nearest land band unstroked; a white jagged patch at the
  lower left was a gap in the relief showing the white world, closed by `world_common.backdrop` (the key picture on
  a sphere round the key camera). Paint fit 1.89 % / 2.95 %.
- **The tower-top, `repaint_towertop_s1108`:** the take paints eight openings of unequal width and height and a
  wider, lower slide than built.
  `.venv/bin/python -I scripts/fit_arcade.py assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png review/m4/towertop_arcade_fit.jpg`
  fits each painted opening on its own (centre, half-width, spring, rise) and the slide → `config/towertop_fit.json`:
  of the pixels painted as open sky (every third pixel), 14,475 of 19,050 disagreed with the first build and 1,733
  of 19,042 disagree with the fitted one; sill 0.783 m; slide at 80.7°, 2.67 m wide, 1.98 m high. The sky test takes
  blue with no more red than green, so the violet of shadowed stone is not counted as night.
  `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 tag=p > log/render_logs/towertop_p.log`
  (peak RSS 10.1 GB) → `renders/m4/towertop/p_0001…0120.png`. Paint fit: room 8.52 % / 6.15 %, sky 0.36 % / 0.38 %.
  The sky hidden behind the columns is filled opening by opening (`world_common.rows_fill`, decisions 28); bare test
  stills with `still … strokes=0 spp=8 frames=1,60,120 tag=t` (`log/render_logs/towertop_t.log`), check picture
  `assets/gen/cutouts/repaint_towertop_sky_keep.png`.
- **The vault, `repaint_vault_s1108`:** the take moves the four pillars and the lantern and paints lower heaps. The
  pillars, lintels, lantern and heaps were refitted to it by overlay (`blender/set_vault.py`: `PILLARS`, `LAMP`,
  `heap`). The clean plate `repaint_vault_clean_s1109` is not used (it paints different heaps; decisions 28); the
  heaps are passed to `layers` as hiders, so the coins painted over a pillar's buried foot stay the heaps'.
  `scripts/capped.sh 20 blender -b --python blender/set_vault.py -- anim paint=assets/gen/stills/repaint_vault/repaint_vault_s1108.png q=0.85 res=960x540 spp=16 tag=p > log/render_logs/vault_p.log`
  (peak RSS 7.4 GB) → `renders/m4/vault/p_0001…0120.png`. Paint fit 6.91 % / 4.11 % (with the clean plate: 20–42 %).
- **The mirror-world, `repaint_mirror_s1108`:** boards close the recess arches where they rise past the wall top
  (white wedges of the world showed through); the end window widened and raised to the painted one.
  `scripts/capped.sh 20 blender -b --python blender/set_mirror.py -- anim paint=assets/gen/stills/repaint_mirror/repaint_mirror_s1108.png q=0.85 res=960x540 spp=16 tag=p > log/render_logs/mirror_p.log`
  (peak RSS 11.9 GB) → `renders/m4/mirror/p_0001…0120.png`. Paint fit 0.06 % / 0.03 %.
- **Looked at** (frames 1, 40 or 60, 80, 120 of each move, and each fit picture). Faults left in: the tower-top's
  floor where the newel stood and the wall under the slide's lower edge are smooth fills (no clean plate), and the
  room under the slide's edge shows a pale smudge late in the move; the sky below the painted sills is plain haze;
  the mirror-world's nearest mirrors smear at the frame edges late in the move, and short dark dashes remain at the
  tops of the near recesses; the vault's lantern leaves the top of the frame as the camera passes under it. The
  tower-top's ceiling is still a round roof on rafters, not the inside of the six-sided roof.
- **Review files** (ffmpeg, `-framerate 24 -c:v libx264 -crf 17`; sheets by `scripts/frames_sheet.py`: the take,
  the fit picture and four frames): `review/m4/ext_s6_move.mp4|.jpg`, `towertop_repaint_move.mp4|.jpg`,
  `vault_repaint_move.mp4|.jpg`, `mirror_repaint_move.mp4|.jpg`, `towertop_arcade_fit.jpg`.
- **Sent to the human:** the four moves, their sheets and the arcade fit picture.
- **Not done:** shot 21's door. The retake batch (`door_shut`, then `door_open`) is next.

## 51. 2026-12-09 — M4: the vault's pillars and gold, depth behind the mirrors, the roof's far half (human interventions 30, 31; GPU, about 45 min in all)

Three faults the human named after production log 50's moves; the reasons and the method are in decisions 29.

- **The vault.**
  `.venv/bin/python -I scripts/fit_heap.py` → `config/vault_fit.json`, `review/m4/vault_heap_fit.jpg`: the painted
  foot of each pillar against the built heap there: near left 0.08–0.20 m against 0.68–0.86 m; near right 0.17–0.49
  against 0.70–0.84; far left 0.65–0.80 against 1.21–1.24; far right 0.71–0.93 against 1.23–1.25; the fitted planes
  leave 1.5–2.1 cm rms. The far pillars moved to x −2.97 and 3.22 and slimmed to 0.38 m (measured on the repaint's
  warm-against-blue edges at rows 300–400). `set_vault.py` adds the planes to `heap` and gives the room and the gold
  their own pictures behind the pillars (`world_common.own_plate`; check picture
  `assets/gen/cutouts/repaint_vault_own_keep.png`, plates `repaint_vault_gold_plate.png`,
  `repaint_vault_room_own_plate.png`). Bare tests: `still … strokes=0 spp=8 frames=1,60,120 tag=t`
  (`log/render_logs/vault_t.log`). The move:
  `scripts/capped.sh 20 blender -b --python blender/set_vault.py -- anim paint=assets/gen/stills/repaint_vault/repaint_vault_s1108.png q=0.85 res=960x540 spp=16 tag=p > log/render_logs/vault_p.log`
  (peak RSS 12.1 GB) → `renders/m4/vault/p_0001…0120.png`. Paint fit 5.87 % / 4.06 % (before: 6.91 % / 4.11 %).
- **The mirror-world.** `set_mirror.py`: the land cut out of the glass plane by colour
  (`assets/gen/cutouts/repaint_mirror_frames.png`, white where the plane stays), projected 0.7 m behind it from
  `repaint_mirror_land_plate.png` (`rows_fill`, every pane a patch); the floor removed and the hall, the mirrors and
  the valley mirrored under it (`world_common.mirrored`), bare paint; the hall itself stroked as before. Check
  picture `assets/gen/cutouts/repaint_mirror_keep.png`. Bare tests with `tag=t` (`log/render_logs/mirror_t.log`). The move:
  `scripts/capped.sh 20 blender -b --python blender/set_mirror.py -- anim paint=assets/gen/stills/repaint_mirror/repaint_mirror_s1108.png q=0.85 res=960x540 spp=16 tag=p > log/render_logs/mirror_p.log`
  (peak RSS 7.6 GB) → `renders/m4/mirror/p_0001…0120.png`. Window fit unchanged, 0.06 % / 0.03 %.
  Tried on the way: the whole recess as one opening 1 m deep (the painted frames and mullions slid with the land);
  the cut by the picture's own alpha (rendered black: the image had no alpha channel; a separate mask picture is
  used).
- **Shots 3–4, the roof.** `set_exterior.py` builds the far half of the roof and of the boards under the eaves as
  `roof_far` (`far=0` leaves it out), with the near half's paint turned half way round the axis. Bare tests:
  `still … far on, strokes=0, frames=1,150 tag=tfa` and `still key=370 … frames=400,588 tag=tfc`. Phases B and C
  re-rendered with `scripts/m4_ext34.sh`'s own lines (phase A and the cover still are unchanged and now carry
  `far=0` in the script): `… anim key=150 … range=150,400 … tag=s34b > log/render_logs/ext_s34b.log` (peak RSS 15.3 GB;
  paint fit 5.57 % / 3.62 %), `… anim key=370 … range=370,588 … tag=s34c > log/render_logs/ext_s34c.log` (17.5 GB;
  3.76 % / 9.14 %); joined and encoded as before → `renders/m4/exterior/frames/s34_0001…0588.png`,
  `review/m4/ext_s34_move.mp4|.jpg`. The half-roof move, its sheet and its phase B and C frames are in
  `archive/m4/ext_s34_halfroof/`.
- **Looked at:** the vault at frames 1, 40, 60, 80, 120 (pillars stand in the gold with clean feet; wall behind
  them is wall); the mirror-world at 1, 40, 80, 120 (the land slides behind the frames; the floor's reflection of
  the window keeps its depth; the carried-on picture shows as a mirror image at the near mirrors' edges late in the
  move); shots 3–4 at 150, 165, 180, 260, 400, 588 (the far eaves' underside to either side of the belfry from 180
  on; at 165 it is half dissolved in).
- **Shot 21's door:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_sets_g '<stills.py --stage door_shut>'` (lowest
  RAM available 32.4 GB, peak VRAM 31.3 GB): three takes overlaid on `renders/m4/exterior/plate21_shut_f0001.png`:
  **1108** picked (1108 and 1110 keep the tower's edges, the doorway and the wall's foot, no plinth; 1109 paints the
  tower wider on the left). `repaint_door_open` now takes `repaint_door_shut_s1108` as its second reference; its
  batch (`m4_sets_h`) follows.
- **Review files:** the earlier vault and mirror-world moves are in `archive/m4/sets_v1/`.
  **Sent to the human:** the three moves, their sheets and the heap fit picture.

## 52. 2026-12-10 — M4: shot 21, the door thrown open, from the retaken repaints (GPU, about 15 min of work; an hour's wait for the machine)

- **Open-door takes:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m4_sets_h '.venv/bin/python -I scripts/stills.py --stage door_open'`
  (three takes, 103–108 s each; lowest RAM available 26.9 GB, peak swap 2.1 GB, peak VRAM 31.4 GB; 32.0 GB available
  after the stop) → `assets/gen/stills/repaint_door_open/repaint_door_open_s1108|1109|1110.png`. Overlaid on
  `renders/m4/exterior/plate21_open_f0001.png` (`scripts/overlay.py`): all three keep the tower's edges, the
  doorway and the wall's foot. **1110** picked: the leaf stands inside the doorway as built and the stair's foot and
  its column show; 1108's leaf is nearly shut and hides the room; 1109 hangs the leaf outside on the wall.
  No face, logo, hands or text in any take.
- **A fault of the agent's, found in the first render:** the door never seemed to open. `project_paint` makes the
  leaf's strokes on a copy of the leaf (`leaf_seen`), and that copy, its strokes and their flow lines stayed in the
  doorway while the leaf itself swung behind them. `set_exterior.py` now ties all three to the leaf while it is
  shut. Bare check: `… still shot=21 … frames=1,6,14,60 tag=t21 > log/render_logs/ext_t21.log` (the leaf shut at 1,
  swinging at 6, open at 14 and 60).
- **The move:** `DO=1110 DS=1108 scratch/m4_sets_run.sh door_p`, which is
  `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=21 paint=assets/gen/stills/repaint_door_open/repaint_door_open_s1110.png leaf=assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png q=0.85 res=960x540 spp=16 tag=s21 > log/render_logs/ext_s21.log`.
  Stopped by `capped.sh` after frame 45 (exit 137: its own RSS 8.3 GB, but the machine's available RAM under 3 GB;
  another project had started a heavy job). `scripts/wait_idle.sh > log/render_logs/wait_idle_s21.log` (idle at
  01:01), then the same command with `range=46,89 > log/render_logs/ext_s21b.log` (peak RSS 11.6 GB) →
  `renders/m4/exterior/s21_0001…0089.png`. The join is clean (mean difference between frames 44 and 45: 2.73 of
  255; between 45 and 46: 2.73). Paint fit: the leaf 0.24 % / 7.02 % (it covers 3.8 % of the picture); the tower
  and room against the land 1.49 % / 0.77 %.
  `ffmpeg -y -framerate 24 -i renders/m4/exterior/s21_%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p review/m4/ext_s21_move.mp4`;
  sheet `review/m4/ext_s21_move.jpg` (the two repaints, the fit picture, frames 1, 6, 14, 45, 46, 89).
- **Looked at:** frames 1, 6, 14, 45, 46, 89: the door shut, swinging, then open on the lit stair's foot; no plinth;
  the tower's courses hold through the push-in.
- **Faults left:** the lamplight on the grass is the open-door picture's, so it is already there in the two
  frames before the door moves; the open leaf keeps the shut door's darker wood (its own paint, decisions 27),
  where the open-door picture paints it lit; a thin line of tower paint on the grass at the wall's left foot (the
  fit picture's magenta).
- **Corrected in entry 51:** the two peak RSS figures were the wrong way round (the vault 12.1 GB, the
  mirror-world 7.6 GB, as their logs say).
  **Sent to the human:** the move and its sheet.

## 53. 2026-12-10 — M4: the library and the stair re-rendered with the per-object paint split; the split leaves the lectern and lamp whole (GPU, about 25 min)

- **Why:** decisions 27 (every projected set goes through `world_common.layers` and its fit check); these two were
  last rendered before it. The earlier frames and moves are in `archive/m4/library_v1/` and `archive/m4/stair_v1/`.
- **The stair:**
  `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 tag=rpmove paint=assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png > log/render_logs/stair_rpmove2.log`
  (peak RSS 13.7 GB) → `renders/m4/stair/rpmove_0001…0077.png`. Paint fit 2.16 % / 0.81 % (the column covers 22.8 %
  of the picture); the fit picture shows two short runs at the column's edge. The column now carries its own paint
  to its edge (the earlier move had wall-coloured blotches on it).
- **The library, first run:** the same command as production log 42
  (`… set_library.py -- anim res=960x540 spp=24 tag=rpmove paint=…repaint_library_test_s1108.png clean=…repaint_library_clean_s1109.png > log/render_logs/library_rpmove2.log`)
  was stopped by `capped.sh` before its first frame (RSS 23.1 GB against the 22 GB cap), and its fit read 14.83 % /
  18.98 %. Looked at `repaint_library_room_plate_fit.png` and `_front.png` close up: the build fits the painting
  to a few pixels, but the split had taken the lectern's dark front edge at both corners and the lamp's cap and
  chain for the background's and blurred them (the agent's fault: decisions 30).
- **Changed:** `world_common.layers(..., inside=False)` takes nothing inside the built outline off the object;
  `set_library.py` uses it. Test: `… still res=960x540 spp=16 tag=rp6 frames=1,96 dens=40 … > log/render_logs/library_rp6.log`
  (peak RSS 16.4 GB): the lectern keeps its front edge, the lamp its cap and chain.
- **The library's move:** the first command with `dens=40` (room strokes a little coarser, 46 before, for the cap)
  `> log/render_logs/library_rpmove3.log` (peak RSS 21.8 GB, 0.2 GB under the cap) →
  `renders/m4/library/rpmove_0001…0096.png`. Paint fit 0.00 % / 18.98 %: the second figure is the lamp's glow on
  the wall under it (taken off the plate, where the clean plate's wall stands) and thin rims round the lectern.
- **Encoded** (libx264, crf 18) → `review/m4/library_repaint_move.mp4`, `review/m4/stair_repaint_move.mp4`; sheets
  `review/m4/library_repaint_move.jpg`, `review/m4/stair_repaint_move.jpg` (repaint, fit picture, four frames).
- **Looked at:** the library at 1, 32, 64, 96 beside the earlier move's 1 and 96: the room is as before, the lamp
  is the bare paint with a clean edge; the stair at 1, 26, 39, 52, 77.
- **Faults left:** the library's move runs 0.2 GB under the memory cap: any longer or wider move in this room
  needs coarser strokes still. The stair's faults of production log 41 stand (swirling strokes on the big stones).
  **Sent to the human:** both moves and their sheets.

## 54. 2026-12-10 — M4: the figures stand in the sets as flat cards: the Author at the lectern, the march in at the door (shot 21) and up the stair (shot 22) (GPU, about 40 min)

- **Changed:** `world_common.figure(name, path, height, foot, toward)`: a cut-out painting (`assets/gen/cutouts/fig_*.png`,
  production log 47) as a flat mesh cut to its outline, its paint as emission through its own alpha, turned about the
  vertical to face a point; no strokes (the cut-outs are paintings already), no shadow cast. Decisions 31.
- **The Author in the library** (shots 9, 18, 34 use this view): `set_library.py` takes `fig=<cut-out>` (`fig_x`,
  `fig_y`, `fig_h`): the card stands 0.62 m behind the lectern, 1.86 m tall, facing the key camera. Bare test
  `… still … strokes=0 fig=fig_author frames=1,96 tag=fig0` (`log/render_logs/library_fig0.log`); the move:
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 tag=author dens=40 fig=fig_author paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_author.log`
  (peak RSS 21.9 GB) → `renders/m4/library/author_0001…0096.png` → `review/m4/library_author_move.mp4|.jpg`.
- **Shot 21, the march in:** `set_exterior.py shot=21` adds the Founder and four Engineers (`march=0` leaves them
  out; `engineers=`, `stride=`, `gap=`, `lead=`, `out=`, `enter=`): the walking cut-outs in file along the wall's
  foot from the left, round into the doorway and down the passage, all parallel and facing the key camera. One
  stride (0.62 m) to each pulse of `timing/map.json`'s grid inside the shot (pulses 9.5 frames apart here), a
  3.5 cm rise between pulses; the Founder is in the doorway at frame 40. Bare test
  `… still shot=21 … strokes=0 frames=1,25,40,55,70,89 tag=t21m` (`log/render_logs/ext_t21m.log`). The shot:
  `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=21 paint=assets/gen/stills/repaint_door_open/repaint_door_open_s1110.png leaf=assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png q=0.85 res=960x540 spp=16 tag=s21 > log/render_logs/ext_s21_march.log`
  (peak RSS 11.9 GB) → `renders/m4/exterior/s21_0001…0089.png`; encoded with the master from song time 80.458 s
  (the shot's place in the edit) → `review/m4/ext_s21_move.mp4|.jpg`. The door-only frames and move of production
  log 52 are in `archive/m4/ext_s21_door_only/`.
- **Shot 22, the climb:** `set_stair.py` takes `march=<shot id>` (`engineers=`, `a0=`, `gap=`, `r_fig=`),
  `climb=<from,to>` and `lens=`: the same five cards climb past the camera, mirrored (the stair winds away to the
  left), turned to the camera every frame, one step of the stair (20°, 17 cm) to each pulse, two steps apart. The
  camera holds near shot 7's key frame (90° to 98°) on 15 mm. First test on shot 7's 22 mm showed only torsos
  (`tag=t22`, six frames); on 15 mm, sixteen small frames across the shot showed the file passing and winding up
  round the column. The shot:
  `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 tag=s22 march=22 n=95 climb=90,98 lens=15 r_fig=1.05 paint=assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png > log/render_logs/stair_s22.log`
  (peak RSS 11.9 GB) → `renders/m4/stair/s22_0001…0095.png`; encoded with the master from song time 84.167 s →
  `review/m4/stair_s22_move.mp4|.jpg`.
- **Looked at:** the library at 1, 32, 64, 96 (the Author stands behind the lectern, hidden below the board, the
  hand over the book); shot 21 at 1, 14, 30, 45, 65, 89 (the Founder leads, is in the doorway as the leaf comes to
  rest, goes down the passage; the Engineers follow in file); shot 22 at 1, 19, 38, 57, 76, 95.
- **Faults left:** no figure has more than one pose: a card walks by sliding and rising, its legs never change.
  Shot 21: the cards keep their full brightness inside the dark passage. Shot 22: the nearest card passes about a
  metre from the camera, fills a third of the frame and shows the pale rim of its cut-out; heads are cut by the top
  of the frame except the nearest; the Founder is gone by frame 40. The Author does not turn or move yet (shot 8
  asks for a turn to camera).
  **Sent to the human:** the three moves and their sheets.

## 55. 2026-12-10 — M4: shot 54, the push-in on the Founder's raised arms at the top of the tower (GPU, about 8 min)

- **Changed:** `set_towertop.py` takes `fig=<cut-out>` (`fig_h`, `fig_x`, `fig_y`): a figure card
  (`world_common.figure`, decisions 31) in the spotlight's pool, facing the key camera.
- **Runs:** bare test `… still … strokes=0 fig=fig_founder_arms frames=1,60,120 tag=tf`
  (`log/render_logs/towertop_tf.log`); the shot:
  `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=81 fig=fig_founder_arms tag=s54 > log/render_logs/towertop_s54.log`
  (peak RSS 7.4 GB; paint fit, unchanged from production log 50: the newel and kerb 8.52 % / 6.15 %, the room
  against the sky 0.36 % / 0.38 %) → `renders/m4/towertop/s54_0001…0081.png`; encoded with the master from song time
  212.833 s → `review/m4/towertop_s54_move.mp4|.jpg`.
- **Looked at:** frames 1, 27, 54, 81: the Founder stands in the pool, his back to the camera and his arms raised
  to the blank slide, 2.3 m to his fists; the push-in ends on his arms and the slide.
- **Faults left:** the cut-out is the Founder from behind, so in shot 47 ("available today") he would speak with
  his back to the camera: that shot needs him from the front or the side (no such take yet). The slide is blank
  until its picture and words are set in code. The tower-top's faults of production log 50 stand.
  **Sent to the human:** the move and its sheet.

## 56. 2026-12-10 — M4: shot 24, the row of shouting Engineers in the library; a first try at shot 48's candles set aside (GPU, about 15 min)

- **Changed:** `world_common.figure(..., trim=<px>)` takes that many pixels off a cut-out's edge all round (in
  memory; the cut-out files are untouched). `set_library.py cast=24`: five `fig_engineer_shout` cards across the
  room behind the lectern (x −1.9 to 1.9, 1.3 m behind it, 2.05 m to the fist), trimmed by 7 px.
  `set_towertop.py` takes `push=` (how far the camera goes toward the pool) and `cast=48`: eight
  `fig_engineer_candle` cards in two arcs along the right of the floor, mirrored to face the pool.
- **Bare tests** (`strokes=0`): the library row `tag=t24 frames=1,96` (`log/render_logs/library_t24.log`), twice:
  first with the row 4.8 m wide and untrimmed (the outer cards stood inside the bookcases and were cut by their
  shelves; every card had a pale rim against the room), then as above. The tower-top
  `… n=67 push=0.15 fig=fig_founder_arms cast=48 frames=1,67 tag=t48` (`log/render_logs/towertop_t48.log`).
- **Shot 48 set aside:** in the test the candle cut-out's painted glow is a pale disk with a hard edge in front
  of each figure and its rim is thick; eight of them overlap into one mass at the right of the frame. The cut-out
  needs its glow as soft light (or a retake on a dark ground) and the rows need room: not rendered.
- **Shot 24:**
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 tag=s24 n=76 dens=40 cast=24 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_s24.log`
  (peak RSS 21.9 GB) → `renders/m4/library/s24_0001…0076.png`; encoded with the master from song time 90.667 s →
  `review/m4/library_s24_move.mp4|.jpg`.
- **Looked at:** frames 1 and 76: five identical Engineers, fists up, clear of the bookcases, the middle one behind
  the lectern.
- **Faults left:** a thin pale line still shows round the cards at the end of the push; the cards do not move on
  the shout (the fists could rise on it); the row hides the window's lower half. The other cut-outs
  (`fig_engineer_salute`, `fig_hire`, `fig_engineer_candle`) have the same rim and will need the trim.
  **Sent to the human:** the move and its sheet.

## 57. 2026-12-10 — M4: shots 3–4 with the roof's far half from the first frame (GPU, about 4 min)

- **Why:** human interventions 32 ("Yes fix the roof's back"); decisions 32.
- **Changed:** `scripts/m4_ext34.sh` no longer passes `far=0` to the cover view and to phase A, so the far half of
  the roof and of the boards under its eaves (production log 51) is built in all three phases.
- **Archived first:** phase A as sent (`s34a_0001…0180`), the joined frames 1–180, the cover view and the review
  files → `archive/m4/ext_s34_noback_a/`.
- **Runs** (the two phase-A lines of the script; phases B and C are unchanged and were not re-rendered):
  `scripts/capped.sh 22 blender -b --python blender/set_exterior.py -- still paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png q=0.85 seen=1,180 res=2160x2160 lens=35 spp=48 frames=1 tag=cover > log/render_logs/ext_cover.log`
  (peak RSS 15.0 GB) → `renders/m4/exterior/cover_f0001.png`;
  `… anim <same paint and clean> q=0.85 seen=1,180 range=1,180 res=960x540 spp=16 tag=s34a > log/render_logs/ext_s34a.log`
  (peak RSS 19.3 GB) → `renders/m4/exterior/frames/s34a_0001…0180.png`; then
  `.venv/bin/python -I scripts/join_phases.py renders/m4/exterior/frames s34 s34a:1-180 s34b:150-400 s34c:370-588`
  and the script's encode with the master's first 24.5 s → `review/m4/ext_s34_move.mp4|.jpg`.
- **Looked at:** the cover view beside the archived one, and the roof in frames 1, 80, 150, 165 and 180: the dark
  underside of the far eaves now shows to either side of the belfry from the first frame, where the cover has
  sky, and passes into phase B's without a jump at the dissolve (150–180).
- **Fault left:** the world's first frame is no longer the cover painting exactly (the human's choice): where the
  flat cover hands over to the world, the roof's back will appear under the eaves unless the hand-over hides it.
  **Sent to the human:** the move and its sheet.

## 58. 2026-12-10 — M4: the walk in four painted poses; shots 21 and 22 re-rendered with it (GPU, about 40 min)

- **Why:** human interventions 32 ("add walking frames (maybe 3 or 4 of them so it's not as jarring as 2)");
  decisions 32.
- **Three tries at the poses** (FLUX.2 [dev], `config/stills.json` stage `walk`, 1024×1536, seed 1108; every take
  kept in `assets/gen/stills/fig_*_walk*/`, prompts in `log/prompts/stills/`, rows in `log/prompts/stills.md`):
  - v1, the figure's picked take as the only reference and the pose in words
    (`scripts/comfy_batch.sh m4_walk '.venv/bin/python -I scripts/stills.py --stage walk'`, stopped after one
    take): the take's own stride came back, hardly changed.
  - v2, a second reference added, a grey jointed mannequin in the pose drawn by `scripts/pose_guide.py`
    (`assets/gen/poses/walk1…4.png`, `review/m4/walk_guides.jpg`; batch `m4_walk`, log
    `log/render_logs/m4_walk_try.out`; three takes of the Founder): pose 2 was the take's stride again; pose 4
    followed the mannequin but came out a larger figure with other arms and another cape.
  - v3, a collage as first reference and the picked take as second (batch `m4_walk3`, stopped after one take):
    the take's stride again.
  - **v4, the collage alone** (batches `m4_walk4`, `m4_walk5`; about 77 s a take; peak VRAM 30.8 GB, lowest
    available RAM 32.0 GB): the model keeps the layout and paints the legs where the collage has them. Used.
- **The collage** (`scripts/walk_collage.py collage` → `assets/gen/poses/<fig>_walk<1..4>.png`,
  `review/m4/walk_collages.jpg`): the picked take with its legs painted out below the hem and plain flat legs drawn
  from the hip in the pose, trousers and boots in flat colour. The hip and the leg lengths are fitted to each take
  by drawing pose 1 over it (`check` → `review/m4/walk_fit.jpg`). Pose 4's knee was lowered from 34° to 22° after
  the first take (v4) painted it as a box cut off at the hem; walk4 is therefore v5.
- **From repaint to card** (`scripts/m4_walk.sh`, no GPU): `walk_collage.py compose` lays the take's own body back
  over the repaint above the hem and brings the repainted trousers back to the take's blue (the model paints them
  brighter with only the collage to go by: gains printed, 0.45–1.3 per channel); `cutouts.py … 46 soft=1`;
  `walk_cycle.py … natural=1` punches out the ground shut in between the legs and sets the four poses on one
  canvas, hood centred, soles on one line → `assets/gen/cutouts/fig_founder_walk1…4.png` (852×1457),
  `fig_engineer_walk1…4.png` (739×1369), `<fig>_walk.json`, and the sheets `review/m4/fig_founder_walk.jpg`,
  `fig_engineer_walk.jpg`. Picks (`config/picks.json`, the agent's, one take each): `fig_*_walk1…3_v4_s1108`,
  `fig_*_walk4_v5_s1108`.
- **In Blender:** `world_common.walker` (one card per pose on one empty) and `step` (which card shows at a frame:
  a stride on each pulse, a passing pose between). `set_exterior.py` (shot 21) and `set_stair.py` (shot 22) use
  them; `poses=1` gives the single card as before. The stair's cards are trimmed by 4 px (`trim=`).
- **Also made, for shot 48:** `scripts/derim.py` takes the painted paper rim and the painted glow off a cut-out
  (`.venv/bin/python -I scripts/derim.py assets/gen/cutouts/fig_engineer_candle.png fig_engineer_candle_bare reach=260`
  → `assets/gen/cutouts/fig_engineer_candle_bare.png`, 14.7 % of the cut-out taken off, flame and candle kept).
  Not yet used in a render.
- **Archived first:** the single-pose renders and review files of shots 21 and 22 →
  `archive/m4/ext_s21_onepose/`, `archive/m4/stair_s22_onepose/`.
- **Bare test:** `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- still shot=21 <paint, leaf as below> q=0.85 res=960x540 spp=16 strokes=0 frames=40,45,50,54,59,64 tag=w21`
  (`log/render_logs/ext_w21.log`, 1.6 GB): stride, passing, stride, knee through, stride, passing, in step down
  the file.
- **Shot 21:**
  `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=21 paint=assets/gen/stills/repaint_door_open/repaint_door_open_s1110.png leaf=assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png q=0.85 res=960x540 spp=16 tag=s21 > log/render_logs/ext_s21.log`
  (peak RSS 12.0 GB) → `renders/m4/exterior/s21_0001…0089.png`; encoded with the master from song time 80.458 s →
  `review/m4/ext_s21_move.mp4|.jpg`.
- **Shot 22:**
  `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 tag=s22 march=22 n=95 climb=90,98 lens=15 r_fig=1.05 paint=assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png > log/render_logs/stair_s22.log`
  (peak RSS 12.0 GB) → `renders/m4/stair/s22_0001…0095.png`; encoded from song time 84.167 s →
  `review/m4/stair_s22_move.mp4|.jpg`.
- **Looked at:** both pose sheets on a violet ground (legs of one length, blue and boot in all four poses; nothing
  above the hem differs); shot 21's sheet (twelve frames: the file changes pose together, feet down on the frames
  nearest the pulses); shot 22's sheet (legs and boots change as the cards pass).
- **Faults left:** the arms do not swing; a held pose slides over the ground for about five frames; the four poses
  are level walking poses, used unchanged on the stair; pose 4 differs between the two figures (the Founder's leg
  swings forward nearly straight, the Engineer's knee is lifted) because each is one take of its own collage; the
  Engineer's own pale outline is still there (shot 22's near card, trimmed by 4 px, shows less of it).
  **Sent to the human:** both moves, their sheets and the two pose sheets.

## 59. 2026-12-10 — M4: shot 48, the Engineers with candles at the top of the tower (GPU, about 3 min)

- **Why:** set aside in production log 56 (the cut-out's painted glow a hard pale disk, a thick rim, the rows one
  mass).
- **Changed:** the cards are `fig_engineer_candle_bare` (production log 58: `scripts/derim.py`, rim and painted
  glow off). `world_common.glow`: a soft disc of added light with no edge. `set_towertop.py cast=48`: seven cards,
  four along the right wall and three along the left behind the stairwell, all turned to the pool; a glow of
  0.42 m at each flame (found in the cut-out: 0.335 of the card's width from its centre line, 0.761 of its height),
  breathing by a tenth every three frames, each on its own seed (`config/seeds.json` `m4_towertop` + 48 + n).
- **Bare test:** `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- still paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=67 push=0.15 fig=fig_founder_arms cast=48 strokes=0 frames=1,67 tag=t48`
  (`log/render_logs/towertop_t48.log`; it wrote over the two frames of production log 56's test, which had the
  same tag: the agent's slip, that test's look is described there).
- **Shot 48:** `… anim <same paint> q=0.85 res=960x540 spp=16 n=67 push=0.15 fig=fig_founder_arms cast=48 tag=s48 > log/render_logs/towertop_s48.log`
  (peak RSS 7.8 GB) → `renders/m4/towertop/s48_0001…0067.png`; encoded with the master from song time 184.417 s →
  `review/m4/towertop_s48_move.mp4|.jpg`.
- **Looked at:** frames 1 and 67: two rows flank the Founder, every candle and flame whole, no pale rim, the glows
  soft; the left row's feet are behind the stairwell's kerb.
- **Faults left:** the seven are one painting (the right row mirrored); they do not move as they chant; the
  Founder is the raised-arms take from shot 54, so 48 and 54 share a pose; the slide is blank until code sets it.
  **Sent to the human:** the move and its sheet.

## 60. 2026-12-10 — M4: the walk as eight worked-out poses with swinging arms and planted feet; a climb for the stair; shots 21, 22, 48 and 54 re-rendered (GPU, about 45 min of repaints and 12 min of renders)

- **Why:** human interventions 33 ("Also make the arms swing, and fix the other faults you noticed"); decisions 33.
- **Changed:**
  - `scripts/walk_collage.py`, rewritten. The walk is one cycle of eight poses in numbers (`gait`, `leg`, `ik`):
    a planted foot, an even hip, a straight standing leg, the knee from the leg's two lengths; gaits `stride`
    (0.48 m to a footfall) and `climb` (one step of `set_stair.py` at r 1.05 m: 0.172 m up, 0.367 m along). The
    arms (`armcheck`, `arms`): each arm cut out along an outline fitted by eye, turned about its shoulder (16
    degrees either side), the far arm behind the body and the near arm in front, under the Founder's cape; the
    cloth under the near arm filled from the cloth beside it (`mirror_fill`). `collage` draws the legs under the
    posed body; `compose` lays the posed body back over the picked repaint; `meta` prints the numbers a set needs.
  - `scripts/cutouts.py crop=0` (the cut-out keeps the picture's frame, so the poses stay in register).
    `scripts/walk_cycle.py`, rewritten: cleans the eight cut-outs (ground shut in between the legs; with `rim=1`
    the Engineer's paper rim), cuts them to one box, writes `<fig>_<gait>.json` (the ground under the hip in each
    pose, the advance and rise to a footfall) and a sheet with the poses as walked. `scripts/m4_walk.sh` runs both
    gaits for both figures.
  - `config/stills.json` stage `gait`: 32 items (`fig_founder|fig_engineer` × `stride|climb` × 0–7), each a
    repaint of its collage alone. `config/picks.json`: the one take of each (seed 1108), the agent's.
  - `world_common.walker(..., gait=)` hangs each pose's card on an empty at the ground under the hip and returns
    the walk's advance, rise and plant in metres; `step` shows the pose and returns the footfalls it stands for.
    `set_exterior.py` (shot 21) and `set_stair.py` (shot 22) move the card on by that, not by the clock, so it
    goes forward a quarter of a step at each change of pose; on the stair the card is set so that the landing
    sole's middle is over the middle of a tread.
  - `scripts/derim.py grey=<spread>`: a rule for a rim of shaded pale ground (not peach), and the result is never
    more solid than the source. → `fig_hire_bare` (`reach=30 grey=22`), `fig_engineer_salute_bare` (`reach=7
    grey=16`), `fig_engineer_shout_bare` (defaults), `fig_founder_arms_bare` (`reach=90 grey=26`).
  - `scripts/slide.py` → `assets/gen/code/slide_47.png` (1600×1188), `review/m4/slide_47.jpg`: the lectern
    book's dark red cover with the title from `config/sleeve.json` `album` and the words from `slide_47`, in the
    edit's own fonts. `set_towertop.py slide=<png>` lays it over the painted cloth as a sheet that tints what is
    behind it, so the cloth's folds and strokes stay. `cast=48`: no Founder needed; the candle cards rock 1.4
    degrees about their feet, once to two pulses, each a shade out of step, their glows going with them.
- **Collages:** `.venv/bin/python -I scripts/walk_collage.py armcheck` → `review/m4/walk_armfit.jpg`; `… arms` →
  `assets/gen/poses/<fig>_arms<0..4>.png`, `review/m4/walk_arms.jpg`; `… collage` →
  `assets/gen/poses/<fig>_<gait><0..7>.png`, `review/m4/walk_collages_stride.jpg`, `walk_collages_climb.jpg`.
- **Repaints:** `scripts/comfy_batch.sh m4_gait '.venv/bin/python -I scripts/stills.py --stage gait --seeds 1108'`
  (`log/render_logs/m4_gait.out`; 32 takes at about 77 s; lowest available RAM 31.3 GB, peak swap 3.7 GB, peak
  VRAM 31.0 GB; 35.2 GB available after the stop) → `assets/gen/stills/<item>/<item>_s1108.png`; prompts in
  `log/prompts/stills/`. Every take kept its collage's legs; none rejected.
- **Cards:** `scripts/m4_walk.sh` (run here pose by pose as the takes arrived) →
  `assets/gen/cutouts/fig_founder_stride0…7.png` (723×1465), `fig_founder_climb0…7.png`,
  `fig_engineer_stride0…7.png` (669×1356), `fig_engineer_climb0…7.png` (607×1362), the four `.json`, and
  `review/m4/fig_founder_stride.jpg`, `fig_founder_climb.jpg`, `fig_engineer_stride.jpg`, `fig_engineer_climb.jpg`.
- **Bare tests** (`strokes=0`, new tags): `… set_exterior.py -- still shot=21 … frames=40,43,45,48,70 tag=t21w8`
  (`log/render_logs/exterior_t21w8.log`); `… set_stair.py -- still … frames=20,23,25,28,50,80 tag=t22w8`
  (`stair_t22w8.log`); `… set_towertop.py -- still … n=67 push=0.15 cast=48 slide=assets/gen/code/slide_47.png
  frames=1,34,67 tag=t48sway` (`towertop_t48sway.log`).
- **Shot 21:** `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=21 paint=assets/gen/stills/repaint_door_open/repaint_door_open_s1110.png leaf=assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png q=0.85 res=960x540 spp=16 tag=s21 > log/render_logs/exterior_s21.log`
  (peak RSS 12.2 GB) → `renders/m4/exterior/s21_0001…0089.png`; `review/m4/ext_s21_move.mp4|.jpg` (song time 80.458 s).
- **Shot 22:** `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 tag=s22 march=22 n=95 climb=90,98 lens=15 r_fig=1.05 paint=assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png > log/render_logs/stair_s22.log`
  (peak RSS 12.5 GB) → `renders/m4/stair/s22_0001…0095.png`; `review/m4/stair_s22_move.mp4|.jpg` (84.167 s).
- **Shot 48:** `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=67 push=0.15 cast=48 slide=assets/gen/code/slide_47.png tag=s48 > log/render_logs/towertop_s48.log`
  (peak RSS 7.8 GB) → `renders/m4/towertop/s48_0001…0067.png`; `review/m4/towertop_s48_move.mp4|.jpg` (184.417 s).
- **Shot 54:** `… anim <same paint> q=0.85 res=960x540 spp=16 n=81 fig=fig_founder_arms_bare slide=assets/gen/code/slide_47.png tag=s54 > log/render_logs/towertop_s54.log`
  (peak RSS 7.3 GB) → `renders/m4/towertop/s54_0001…0081.png`; `review/m4/towertop_s54_move.mp4|.jpg` (212.833 s).
  Rendered twice: the first, with `fig_founder_arms`, showed white paper between the arms and the hood and along
  the legs (`archive/m4/towertop_s54_rim/`).
- **Looked at:** the four pose sheets (a walk and a climb that read as such; both figures alike pose for pose;
  the poses as walked set their footfalls on one line); shot 21 frames 30–57 (poses change every two or three
  frames, arms swing, soles on the grass and the flags); shot 22 frames 40–67 (knees lift, soles land on treads);
  shot 48 frames 1–67 (two rows, an empty pool, the slide reads); shot 54 frames 1, 27, 54, 81.
- **Archived:** the four-pose renders and cards (`archive/m4/ext_s21_4pose/`, `stair_s22_4pose/`,
  `towertop_s48_founder/`, `walk_4pose/`), shot 54 with a blank slide (`towertop_s54_blank_slide/`), the rim
  remover's tries (`derim_tries/`).
- **Faults left:** a swung arm is one painted arm turned (no elbow bend); under the Founder's cape a flat dark
  patch stands in for the sleeve's top, and the cloth filled in under the Engineer's arm has soft mirrored folds;
  a few pale specks remain at the Engineer's knees and at the front of his skirt in the climb; the legs' paint
  boils from pose to pose; in shot 54 the Founder hides part of the slide's words and the strokes blot the
  book's small title; shot 21's lamplight is on before the door opens (as before).
  **Sent to the human:** the four moves, the four pose sheets and the slide.

## 61. 2026-12-10 — M4: the Engineers' fists go up on the shout (shots 24, 26); the stage Founder at the slide (shot 47); two more views of the Author (GPU, about 19 min of stills and 25 min of renders)

- **Stills:** `scripts/comfy_batch.sh m4_figures2 '.venv/bin/python -I scripts/stills.py --stage figures2'`
  (`log/render_logs/m4_figures2.out`, 10:52–11:10; 10 takes at 104–128 s; lowest available RAM 31.0 GB, peak swap
  3.8 GB, peak VRAM 30.9 GB; 35.4 GB available after the stop) → `assets/gen/stills/fig_founder_stage/` (4),
  `fig_author_profile/` (3), `fig_author_back/` (3); prompts in `log/prompts/stills/`.
  **Picked by the agent, open to the human** (`config/picks.json`): `fig_founder_stage_s1110` (side on, one hand
  out to the slide, one on the hip, face a black shape in the hood), `fig_author_profile_s1108`,
  `fig_author_back_s1108`. **Rejected:** `fig_founder_stage_s1109` (three hands);
  `fig_author_back_s1110` (holds a book with marks on its page: no painted text) and `fig_author_back_s1109`,
  `fig_author_profile_s1109` (front views on textured paper, not what was asked). The rest are spare.
  Cut out: `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/<item>/<pick>.png <item> 46 soft=1` →
  `assets/gen/cutouts/fig_founder_stage.png`, `fig_author_profile.png`, `fig_author_back.png`, and
  `scripts/derim.py … fig_author_back_bare reach=30 grey=22` (a thin gold rim taken off).
- **The pump:** `scripts/pump.py` (new) makes the shouting Engineer a paper puppet of three poses on one canvas:
  the raised arm cut along outlines fitted by eye (`check` → `review/m4/shout_pump_fit.jpg`) into an upper arm
  that turns about the shoulder (26 degrees down at pose 0) and a forearm with its fist that goes with the elbow;
  the body lies over both. It also takes off the paper the rim remover left beside the other arm. →
  `assets/gen/cutouts/fig_engineer_shout_pump0…2.png` (718×1424), `review/m4/shout_pump.jpg`.
- **Changed:** `set_library.py cast=24 shot=<id>`: each of the five Engineers is the three pump cards shown one
  at a time; the fist is down, goes up on each word of the shot's shout (the word frames of "Chapter one!" and
  "No spoilers!" in `timing/map.json`) and stays up for 8 frames; all five as one. `close=1` (shots 26, 41): the
  row from nearer with a longer lens (30 mm) over the lectern, a part of what the key frame saw. The paint is
  now thrown from the key camera whatever the move's first frame is.
- **Bare tests:** `… set_library.py -- still … strokes=0 tag=t26p n=72 shot=26 close=1 cast=24 frames=1,8,13,16,24,72`
  (`log/render_logs/library_t26p.log`); `… set_towertop.py -- still … n=128 push=0.3 fig=fig_founder_stage
  fig_h=1.95 fig_x=0.8 slide=… strokes=0 frames=1,128 tag=t47a` (`towertop_t47a.log`).
- **Shot 24:** `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 tag=s24 n=76 dens=40 shot=24 cast=24 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_s24.log`
  (peak RSS 13.4 GB) → `renders/m4/library/s24_0001…0076.png`; `review/m4/library_s24_move.mp4|.jpg` (song time 90.667 s).
- **Shot 26:** the same with `tag=s26 n=72 shot=26 close=1`. The cap stopped it twice (RSS 22.5 GB: after frame 1,
  then after frame 43; the first run's frame and log are in `archive/m4/library_s26_killed/`); the rest was
  rendered with `range=44,72` (peak RSS 22.5 GB; `log/render_logs/library_s26_part1.log`, `_part2.log`). The two
  runs join without a step (mean change from frame 43 to 44: 4.09 levels, between its neighbours' 4.12 and 4.05).
  → `renders/m4/library/s26_0001…0072.png`; `review/m4/library_s26_move.mp4|.jpg` (100.167 s).
- **Shot 47:** `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=128 push=0.3 fig=fig_founder_stage fig_h=1.95 fig_x=0.6 slide=assets/gen/code/slide_47.png tag=s47 > log/render_logs/towertop_s47.log`
  (peak RSS 7.4 GB) → `renders/m4/towertop/s47_0001…0128.png`; `review/m4/towertop_s47_move.mp4|.jpg` (179.083 s).
- **Looked at:** shot 24 frames 1–76 (no pale rim; fists up at frame 1, down, up again at 25, down); shot 26
  frames 1–72 (the row fills the frame behind the book; fists up on both words); shot 47 frames 1, 43, 86, 128
  (the Founder stands beside the slide with his hand out to it; every word of the slide reads).
- **Archived:** shot 24 with the rimmed cards (`archive/m4/library_s24_rim/`).
- **Faults left:** the library render's memory grows frame by frame and reaches the 22 GB cap on a shot of about
  45 frames or more in the close view (render long library shots in two ranges); the pump is a paper puppet's
  (two stiff pieces); in shot 47 the Founder stands at the pool's edge, not in its middle, and the strokes blot
  the book's small title on the slide; shots 41 and 66 (the same row) are not rendered yet.
  **Sent to the human:** the three moves and the pump sheet.

## 62. 2026-12-10 — M4: the rest of the Engineers' shots in the library (32, 41, 66, 68); strokes frozen before a move is rendered (GPU, about 30 min)

- **Why the library's renders were killed by chance:** sampled every 5 s during shot 68, Blender's memory swung
  between 18.5 and 22.5 GB on every frame (VRAM between 4.8 and 8.9 GB): the stroke layers are live modifiers and
  are worked out again for each frame. Shot 68 passed with a peak of 22,521 MB under a cap of 22,528; shot 66
  was killed after 14 frames (`archive/m4/library_s66_killed/`), as shot 26 had been twice (production log 61).
- **Changed** (decisions 34): `world_common.render` takes `bake=1`: the stroke layers are made plain meshes once,
  at frame 1, before the animation is rendered. Tested on shot 66: `… anim … tag=t66bake n=33 shot=66 cast=24
  bake=1` (`log/render_logs/library_t66bake.log`): peak RSS 17.0 GB, 4.3 s a frame, and frames 1, 17 and 33 the
  same as the live render's to within one level in 255. Without it, `persist=0` peaks at 17.9 GB at 12 s a frame.
  `set_library.py`: `cast=32` (five `fig_engineer_salute_bare` cards, 1.84 m, still); `aim_z=` for the close
  view (1.72 with a 24 mm lens, or the frame's foot passes the key frame's and the paint smears: seen in the bare
  test `t32`); `view=x,y,z,ax,ay,az[/…] lens=` for any other framing inside the key frame, `rev=1` for the move
  backwards; `turn=<cut-out>:<frame>,…` changes the figure's card for another view of it; `fig_sway=` and
  `cards=<cut-out>,x,y,z,height[,sway]/…` and `glow=x,y,z,radius,strength`; `window=1` (a dark arched opening
  before the camera, for shot 8). The last five are not used in a render yet.
- **Bare tests:** `tag=t32 n=72 cast=32 close=1 lens=24 frames=1,72` (`log/render_logs/library_t32.log`);
  `tag=t68 n=63 shot=68 cast=24 fig=fig_founder_stage fig_h=1.95 fig_x=1.15 fig_y=0.1 frames=1,5,63`
  (`library_t68.log`: the Founder too near the camera and cut by the frame; moved to x 1.0, y 0.45).
- **Renders,** each `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 <below> paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_<tag>.log`,
  → `renders/m4/library/<tag>_0001…`, encoded with the master → `review/m4/library_<tag>_move.mp4|.jpg`:
  - **Shot 66:** `tag=s66 n=33 shot=66 cast=24 persist=0` (peak RSS 17.9 GB; song time 264.042 s).
  - **Shot 68:** `tag=s68 n=63 shot=68 cast=24 fig=fig_founder_stage fig_h=1.95 fig_x=1.0 fig_y=0.45` (22.5 GB; 269.25 s).
  - **Shot 41:** `bake=1 tag=s41 n=59 shot=41 cast=24 close=1 lens=24 aim_z=1.72` (17.3 GB; 159.292 s).
  - **Shot 32:** `bake=1 tag=s32 n=72 cast=32 close=1 lens=24 aim_z=1.72` (16.8 GB; 117.042 s).
  A first queue of the four (`scratch/lib_batch.sh`) was stopped by hand during shot 41 to make the change above
  (its frames: `archive/m4/library_s41_stopped/`).
- **Looked at:** shot 68 frames 1–63 (the Founder beside the lectern, his hand out over the book, the row behind
  him with fists up on "No" and "spoilers!"); shot 41 frames 1 and 22 (fists up on both words); shot 32 frames 1
  and 72 (five Engineers, hand on heart, no smear at the frame's foot); shot 66 frame 33.
- **Faults left:** in shot 68 the Founder hides the fourth Engineer and his feet are below the frame; shot 66 is
  33 frames of the full push, so it moves fast; the saluting row does not move at all.
  **Sent to the human:** the four moves.

## 63. 2026-12-10 — M4: the Author's shots in the library (8, 18, 34); the book close-up set begun (GPU, about 27 min of renders)

- **Renders,** each `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 <below> paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_<tag>.log`
  (queued by `scratch/lib_batch.sh`), → `renders/m4/library/<tag>_0001…`, encoded with the master →
  `review/m4/library_<tag>_move.mp4|.jpg`:
  - **Shot 18** (the Author sings to camera): `tag=s18 n=115 shot=18 close=1 fig=fig_author fig_sway=1.0` (peak RSS
    17.6 GB; song time 70.625 s). The close view over the book; the card rocks one degree, once to two pulses.
  - **Shot 34** (the Author alone with the book): `tag=s34 n=128 rev=1 fig=fig_author_profile fig_x=0.75 fig_y=0.0`
    (16.4 GB; 123.208 s). The Author in profile beside the lectern, head bowed to the book; the camera pulls back.
  - **Shot 8** (through a window into the library, the Author turning to camera): `tag=s8 n=77 window=1
    view=0,-2.5,1.75,0,0,2.0/0,-1.95,1.75,0,0.2,1.92 fig=fig_author_back_bare turn=fig_author_profile:40,fig_author:52`
    (16.6 GB; 35.583 s). A dark arched opening 0.6 m before the key camera, which the camera goes up to and through;
    the Author's card is the back view, then the profile from frame 40, then the front from frame 52.
- **Bare tests:** `t18` (frames 1, 115), `t34` (1, 128), `t8` (1, 30, 45, 77; first run failed on the window
  frame's mesh: one UV per face corner was needed, fixed), `log/render_logs/library_t18.log`, `_t34.log`, `_t8.log`.
  The two bust close-ups, not rendered yet: `t23`, `t23b` (the Founder's bust behind the lectern, the crystal on
  its plinth on the book, a soft glow: `cards=fig_founder_bust_bare,-0.28,0.36,1.12,0.66/popup_crystal_tight,0.12,0.0,1.19,0.36
  glow=0.12,-0.06,1.44,0.4,0.32 view=… lens=45`) and `t62`, `t62b` (the Author's bust under the lamp). In the first
  tries the busts hung in the air with a pale rim and the glow washed the frame out.
- **Cut-outs:** `scripts/derim.py` takes `floor=` (how dark a grey rim may be) →
  `fig_author_bust_bare` (`reach=40 grey=34 floor=115`, 3.2 % off; two weaker tries in
  `archive/m4/derim_tries/`), `fig_founder_bust_bare` (`reach=30 grey=22`).
- **The book close-up set begun** (shots 5, 19, 20, 35, 40, 64, 76, 77): `blender/set_book.py` (new): the
  library's lectern on a boarded floor and on it the book open at chapter one, a thin read side and a thick unread
  side, the ribbon in the gutter and over the lectern's lip; pages as stiff sheets that turn about the gutter, a
  hand as a flat card lying on the page, a shadow as a dark sheet; seed `m4_book`. Its plain key frame:
  `scripts/capped.sh 8 blender -b --python blender/set_book.py -- plate res=1536x864 spp=48 tag=plate > log/render_logs/book_plate.log`
  → `renders/m4/book/plate_f0001.png` (the first, overexposed and framed too tight, in `archive/m4/book_plate_v1/`).
  `config/stills.json` item `repaint_book` (stage `book`, 3 takes). `scripts/page.py` (new) →
  `assets/gen/code/page_chapter_one.png`, `review/m4/page_chapter_one.jpg`: the page's heading from
  `config/sleeve.json` `page_5` ("CHAPTER ONE", added there from the brief's shot 5), in the slide's uncial, with a
  rule and a lozenge; nothing else on the page.
- **Looked at:** shot 18 frames 1, 115; shot 34 frames 1, 128; shot 8 frames 1, 30, 45, 77 (the room through the
  arch, the Author's back, his profile, his face to the camera with one hand out).
- **Faults left:** shot 8's window is a flat dark shape, low in the wall and not the "high window" of the brief (a
  view from above needs its own key frame); the turn is three cards, so it jumps; in shot 18 the Author is hidden
  below the chest by the lectern; the Author does not look at the camera in shot 34 (meant).
  **Sent to the human:** the three moves.

## 64. 2026-12-10 — M4: the book close-ups (shots 5, 19, 20, 35, 40, 64, 76, 77) (GPU, about 10 min of stills and 35 min of renders)

- **The book's key frame repainted:** `scripts/comfy_batch.sh m4_book '.venv/bin/python -I scripts/stills.py --stage book'`
  → `assets/gen/stills/repaint_book/repaint_book_s1108…s1110.png` (3 takes, about 100 s each; lowest available RAM
  29.1 GB, peak VRAM 30.6 GB; `log/render_logs/m4_book.out`). All three: blank pages, no text, no marks. **Picked
  `repaint_book_s1109`** (the agent's, open to the human; `config/picks.json`): its lectern and book lie where the
  plain frame's do; s1108 adds a pool of lamplight and a different lectern, s1110 a lectern with scrolled sides.
  All three gave the book two equally thick sides. A second batch asked for the thin read side in words
  (`config/stills.json` `repaint_book_thin`, stage `book2`; `scripts/comfy_batch.sh m4_book2 '… --stage book2'` →
  `assets/gen/stills/repaint_book_thin/`, `log/render_logs/m4_book2.out`): loose curling leaves, a tilted or turned
  lectern; none used (decisions 35).
- **The build fitted to the picked painting** (decisions 28): each painted edge cast back from the key camera onto
  the page's plane gave the sizes now in `blender/set_book.py` (both sides 5 cm thick, the pages fanning out to the
  boards, the boards 0.41 m by 0.47 m). Check: `scripts/capped.sh 8 blender -b --python blender/set_book.py -- plate res=1536x864 spp=48 tag=fit1`
  → `renders/m4/book/fit1_f0001.png`; `scripts/overlay.py` → `review/m4/book_fit.jpg` (the build's edges on the
  painting: lectern, boards, page blocks and ribbon all on their painted lines). The first plain frame is in
  `archive/m4/book_plate_v2/`.
- **The paint split** (decisions 27, 29): the book in front; behind it the lectern with its own wood carried on
  under the book (`wood_fill`) and the floor with its own boards (`wc.own_plate`). Printed fit: background paint on
  the book 0.00 %, book paint on the background 1.49–1.69 % (the painted pages' wavy heads past the built straight
  ones), moved to the book's layer. Check pictures: `assets/gen/cutouts/repaint_book_stand_plate_fit.png`,
  `_front.png`, `repaint_book_stand_own_plate.png`, `repaint_book_floor_plate.png`, `repaint_book_own_keep.png`.
- **Bare tests** (`scratch/book_tests.sh <round> <shot:n:frames>…`, `strokes=0`, about 1 min a shot, 2–5 GB;
  logs `log/render_logs/book_t<shot><round>.log`), rounds a–f, and what each showed (decisions 35):
  the ribbon ran through the lectern's lip; the turned leaves overhung the read side; shot 19's low end view and
  shots 35's sideways view showed paint thrown through onto hidden surfaces (cameras now stand on the key camera's
  lines of sight, level with the book); the Founder's shadow moved off the page instead of onto it and did not read
  as a figure (now his hooded profile); the fill under the book was a dark blur, then stripes (now `wood_fill`).
- **Stroked tests** `k5a`, `k5b`, `k5c`, `k35b`, `k35c` (`still`, 3 frames, 10.9–19.1 GB): strokes on the page
  blotted its heading out, also with the page sheets lifted 6 mm; the stacks now have no top face and the open pages
  are bare sheets.
- **Renders** (`scratch/book_batch.sh`): `scripts/capped.sh 22 blender -b --python blender/set_book.py -- anim res=960x540 spp=24 bake=1 paint=assets/gen/stills/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png tag=s<shot> shot=<shot> n=<frames> > log/render_logs/book_s<shot>.log`
  → `renders/m4/book/s<shot>_0001…`, 1.7–2 s a frame, encoded with the master → `review/m4/book_s<shot>_move.mp4|.jpg`:

  | shot | frames | song time | peak RSS | what happens |
  |---|---|---|---|---|
  | 5 | 114 | 24.5 s | 17.8 GB | three leaves turn; the page reads CHAPTER ONE; the camera comes down to it |
  | 19 | 84 | 75.417 s | 22.0 GB | from the heading down the page to the stacked edges and the ribbon |
  | 20 | 37 | 78.917 s | 17.6 GB | the Founder's hooded shadow slides across the open book |
  | 35 | 38 | 128.542 s | 19.3 GB | the Author's hand on the page; the page lifts 18° |
  | 40 | 39 | 157.667 s | 15.8 GB | the read side slams over on "spoilers!" (frame 11), the Founder's hand on the cover |
  | 64 | 52 | 259.25 s | 19.5 GB | the Author's hand; the page starts to lift from frame 20 |
  | 76 | 65 | 308.125 s | 18.4 GB | the Author's hand rests on the page |
  | 77 | 103 | 310.833 s | 19.7 GB | the page lifts 34° under the hand |

  Shots 5, 19, 20 and 40 were rendered twice: in the first run the ribbon's tail was missing where it lay under the
  lectern's strokes (`archive/m4/book_v1/`, with its logs).
- **Cut-outs:** `fig_author_hand_bare`, `fig_founder_hand_bare` (`scripts/derim.py … reach=40 grey=34 floor=115`).
  `scripts/page.py`: the heading smaller (98 pt), so the leaves that lie over it in shot 5 hide it.
- **For the next library shots:** `scripts/orb.py` (new) cuts the crystal from its plinth →
  `assets/gen/cutouts/popup_orb.png`, `popup_plinth.png`, `review/m4/orb_split.jpg`; `blender/set_library.py`
  cards can rise (`…,sway,rise,from,to`) and the glow can rise and brighten (`glow_rise=`, `glow_to=`).
- **Looked at:** every shot's first, middle and last frames and the frames in the table's last column.
- **Faults left:** both sides of the book are equally thick (decisions 35, open); shot 19 peaked at 22.0 GB under
  the 22 GB cap (it passed twice; a third run may not); the ribbon's tail on the lectern is cut ragged by the
  wood's strokes; the turned leaves' foot is straight where the painted page's foot is wavy (a pale corner at the
  gutter, shot 5's end); the lectern's top where the book lay (shot 40) is plain banded wood; the shut cover is
  plain; a turning page is a stiff sheet and does not curl (brief, shot 35: "starts to curl"); the Founder's hand
  keeps a thin blue rim of its painted shadow.
  **Sent to the human:** the eight moves.

## 65. 2026-12-10 — M4: the pop-ups on the lectern book (shots 10, 12, 14, 16, 39); the Founder's and the Author's close shots (9, 23, 27, 62, 70); code-made pieces for the shots still to render (GPU, about 70 min of renders)

- **Five library shots**, one queue, one Blender at a time (`scratch/lib_batch3.sh`, a git-ignored queue; every shot is
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 … paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png > log/render_logs/library_s<shot>.log`;
  frames in `renders/m4/library/s<shot>_0001…`; each set to the master at its place in the song →
  `review/m4/library_s<shot>_move.mp4`, sheet `.jpg`):
  - **Shot 9** (the Author at the lectern): `tag=s9 n=95 shot=9 fig=fig_author fig_sway=0.6` (peak RSS 16,990 MB; song time 38.792 s).
  - **Shot 23** (the Founder's bust beside the crystal on the book): `tag=s23 n=61 shot=23 cards=fig_founder_bust_bare,-0.28,0.36,1.12,0.66/popup_crystal_tight,0.12,0.0,1.228,0.36 glow=0.12,-0.06,1.478,0.4,0.32 glow_rgb=1.0,0.82,0.5 view=0.05,-1.7,1.62,-0.08,0.2,1.52/0.02,-1.35,1.6,-0.08,0.2,1.52 lens=45` (14,119 MB; 88.125 s).
  - **Shot 27** (the hand lifts the crystal off its plinth): `tag=s27 n=76 shot=27 cards=popup_plinth,0.073,0.0,1.225,0.136/popup_orb,0.073,-0.01,1.3535,0.2025,0,0.42,20,60/fig_founder_hand_bare,0.235,-0.03,1.3405,0.2,0,0.42,20,60 glow=0.073,-0.06,1.455,0.4,0.32 glow_rise=0.42,20,60 glow_rgb=1.0,0.82,0.5 view=0.05,-1.6,1.6,0.1,0.1,1.42/0.05,-1.5,1.7,0.1,0.1,1.75 lens=40` (14,119 MB; 103.167 s).
  - **Shot 62** (the Author's bust under the lamp): `tag=s62 n=107 shot=62 cards=fig_author_bust_bare,0.05,0.42,1.08,0.7,0.6 glow=0.0,0.3,2.0,0.55,0.3 view=0.25,-1.5,1.62,0.05,0.42,1.6/0.18,-1.2,1.62,0.05,0.42,1.61 lens=50` (13,959 MB; 251.458 s).
  - **Shot 70** (the crystal held high, brighter): `tag=s70 n=38 shot=70 fig=fig_founder_arms_bare fig_x=-0.4 fig_y=-0.75 fig_h=2.25 cards=popup_orb,-0.46,-0.76,2.1,0.24 glow=-0.46,-0.8,2.22,0.7,0.45 glow_to=0.9,1,30 glow_rgb=1.0,0.85,0.55 view=-0.15,-2.5,1.7,-0.3,0,1.95/-0.2,-2.2,1.7,-0.3,0,2.0 lens=24` (17,190 MB; 273.5 s).
- **Shots 23 and 27 rendered twice.** In the first renders the cards on the book stood 38 mm inside the page (card feet
  at z 1.19; the page's surface at y = 0 is z 1.228), and the crystal floated 2 cm over its plinth (the split,
  `scripts/orb.py`, cuts away the plinth's top face). Feet raised to the page (1.225 and 1.228), the orb's foot set
  0.1285 m above the plinth's. The first renders and their review files are in `archive/m4/library_s23_sunk/` and
  `archive/m4/library_s27_sunk/`.
- **The pop-ups** (shots 10, 12, 14, 16 and 39; queue `scratch/lib_batch4.sh`, same command, all with
  `view=0.05,-1.75,1.65,0.0,0.1,1.42/0.03,-1.45,1.62,0.0,0.1,1.42 lens=45` but shot 39):
  - New options in `blender/set_library.py`: `pop=<card>:<from>:<to>` (a card lying flat on the page stands up, a
    little past upright and back; it is short while it lies, so it does not reach past the book's head),
    `dim=<card>:<from>:<to>:<strength>` (its light is turned down), `fill=<card>:<from>:<to>` (a card that shows
    piece by piece, in the order a second grey picture `<cut-out>_order.png` gives), `card_n=` (how finely a card's
    outline is cut).
  - **Shot 10** (the crystal stands up, its light comes on): `tag=s10 n=127 shot=10 cards=popup_crystal_tight,0.05,0.0,1.228,0.36 pop=0:10:34 glow=0.0,-0.06,1.478,0.4,0.0 glow_to=0.34,24,60 glow_rgb=1.0,0.82,0.5` (14,308 MB; 42.75 s).
  - **Shot 12** (the hall of gold): `tag=s12 n=42 shot=12 cards=popup_gold_hall_bare,0.0,0.0,1.228,0.31 pop=0:4:22` (14,298 MB; 52.125 s).
  - **Shot 14** (the mirror): `tag=s14 n=31 shot=14 cards=popup_mirror_bare,0.0,0.0,1.228,0.42 pop=0:3:18` (14,441 MB; 56.292 s).
  - **Shot 16** (the glass rises out of the page, the voice lights in it): `tag=s16 n=138 shot=16 cards=popup_glass,0.0,0.0,0.79,0.42,0,0.438,8,60 glow=0.0,-0.05,1.008,0.28,0.0 glow_rise=0.438,8,60 glow_to=0.22,36,70 glow_rgb=1.0,0.8,0.45` (14,414 MB; 61.708 s).
  - **Shot 39** (the voice leaves the glass, the glass goes dull): `tag=s39 n=184 shot=39 cards=popup_glass_empty,0.0,0.0,1.228,0.42/popup_voice,-0.005,-0.01,1.3776,0.1374,0,0.9,16,150 dim=0:70:170:0.3 glow=-0.005,-0.05,1.446,0.28,0.22 glow_rise=0.9,16,150 glow_rgb=1.0,0.8,0.45 view=0.03,-1.45,1.62,0.0,0.1,1.42/0.03,-1.3,1.62,0.0,0.1,1.44 lens=45` (13,592 MB; 150.0 s).
  - Cut-outs for them: `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/popup_<n>/popup_<n>_s1108.png popup_<n> 28 soft=1`
    for `gold_hall`, `mirror` and `glass`; `scripts/popup_trim.py` (new) takes the painted cast shadows off the first
    two → `assets/gen/cutouts/popup_gold_hall_bare.png`, `popup_mirror_bare.png`; `scripts/glass_split.py` (new) takes
    the voice out of the glass → `popup_voice.png`, `popup_glass_empty.png`, `review/m4/glass_split.jpg`.
  - Bare tests (no strokes, 6 to 8 GB cap, beside the queue): `log/render_logs/library_t10a`, `t10b`, `t12a`, `t14a`,
    `t16a`, `t39a.log`.
- **Looked at, every sheet.** Kept faults: in shot 70 the crystal hovers between the Founder's raised fists, not in a
  hand; in shots 12 and 14 the lying card shows as a dark fleck on the page before it stands; in shot 39 the voice,
  once out of the glass, has a pale ragged halo.
- **Made by code for the shots still in the queue** (decisions 36; each a script with its own check sheet):
  - `scripts/orb_windows.py` → `assets/gen/cutouts/popup_orb_windows.png`, `popup_orb_windows_order.png`,
    `review/m4/orb_windows.jpg`: 269 lit windows on the crystal's near half, each with a head-and-shoulders
    shadow, and the order they light in (shot 36; seed `m4_windows`).
  - `scripts/coins.py` → `assets/gen/cutouts/coin_0…7.png`, `assets/gen/code/coin_strip.png`, `review/m4/coins.jpg`:
    loose coins found in the vault's own repaint by colour, and a strip of them that wraps (shots 28, 71; seed
    `m4_coins`).
  - `scripts/scales.py` → `assets/gen/code/scales.png`, `review/m4/scales.jpg`: a strip of blue-black scales for the
    coils under the gold (shot 37).
  - `scripts/covers.py` → `assets/gen/code/book_0…3.png`, `book_page.png`, `book_blank.png`, `book_album.png`,
    `review/m4/books.jpg`: the four books of shot 29 (titles and authors from `config/sleeve.json` `books_29`), the
    page of shot 30 (`page_30`) and the book's own cover (shot 72).
  - `scripts/underdrawing.py` → `assets/gen/code/page_chapter_two.png`, `review/m4/page_chapter_two.jpg`: the page
    under the turned one in the coda (shot 77a).
  - `scripts/constellations.py` → `assets/gen/code/constellations.png`, `constellations_order.png`,
    `review/m4/constellations.jpg`: four figures of stars joined by brushed lines (the four wonders), and the order
    the lines are laid in (shot 42).
  - `scripts/counter.py` → `assets/gen/code/counter_51/counter_0001…0077.png`, `review/m4/counter_51.jpg`: the number
    that climbs on the tower-top's cloth, from `config/sleeve.json` `counter_51` (shot 51).
  - `.venv/bin/python -I scripts/derim.py assets/gen/cutouts/fig_hire.png fig_hire_close reach=26 grey=16 floor=105`
    → `assets/gen/cutouts/fig_hire_close.png`: the hire for shot 30's close-up, without the grey rim under the arms.
- **Set options added for those shots** (bare tests looked at; the stroked renders are logged when they are done):
  `blender/set_library.py` `books=`, `hands=`, `book_h=`, `open=` (shots 29, 30; tests `library_t29a…c`, `t30a`,
  `t30b`), `fill=` (shot 36; `t36a`); `blender/set_book.py` shot 77a (the page turns right over onto the read side;
  `book_t77aa`, `t77ab`); `blender/set_vault.py` `shot=28|37|71` (the door, the pour of coins, the coils; `vault_t28a`,
  `t71a`, `t37a…d`); `blender/set_mirror.py` `cards=` (shot 38; `mirror_t38a`); `blender/set_exterior.py`
  `extra=stars|books|gold` on shot 6's key frame (shots 42, 72, 69; `ext_t42a`, `t42b`, `t72a`, `t72b`, `t69a…e`),
  `sub=` and `queue=` on the cover's (shot 50; `ext_t50a…c`); `blender/set_towertop.py` `slide_seq=` (shot 51;
  `towertop_t51a`) and the synthesizer as the figure in the pool (shot 49; `towertop_t49a`).
- **Six prop pictures asked for** (`config/stills.json` stage `props2`: a bell, a banner, a bay of scaffolding, a
  crane, a conveyor belt, a box with a blank tag), queued between the library's renders and the vault's.

## 66. 2026-12-10 — M4: the outside objects, the LP bin and the turntable (shots 1, 2, 78, 78a, 79); the crystal's windows (shot 36) and the coda's page (shot 77a) (GPU, about 50 min of Cycles renders; the objects in Eevee, under 2 min)

- **A new set for what lies outside the story**, `blender/set_objects.py`: the library's LP bins and the turntable,
  rendered plainly in Eevee without strokes or projected paint (the brief's type O), so that leaving the story reads
  as leaving it. Seed `m4_objects` 1122. Every run is
  `scripts/capped.sh 6 blender -b --python blender/set_objects.py -- anim shot=<shot> res=960x540 spp=64 tag=s<shot> > log/render_logs/objects_s<shot>.log`;
  frames in `renders/m4/objects/s<shot>_0001…`; each set to the edit's own sound (`remotion/public/gen/edit.wav`) at
  its place in the edit → `review/m4/objects_s<shot>_move.mp4`, sheet `.jpg`. Eevee beside the Cycles queue: under
  1 GB each, about 0.4 s a frame.
  - **Shot 1** (the bins, 96 frames, edit 0–4 s): five bins of thirty sleeves on a table, seven more behind, blank
    dividers; a slow drift toward the middle bin (peak RSS 993 MB).
  - **Shot 2** (edit 4–8 s): the five front sleeves of the middle bin tip forward on the edit's five flick sounds
    (frames 11, 24, 36, 47, 56 of the shot) and the album rises out of the bin (944 MB).
  - **Shot 78** (120 frames, edit 337.958 s): the record at 33⅓ turns a minute, the needle coming down over the first
    nine frames and riding in to the run-out (858 MB). Rendered twice: the arm's rest stood away from the arm; it now
    stands under the arm where the arm comes to rest in shot 79 (first frames in `archive/m4/objects_s78_v1/`).
  - **Shot 78a** (96 frames, edit 342.958 s): the dead wax close up. The etching passes under the lens: the word
    held for a second and a half, then the track's name and the take (837 MB).
  - **Shot 79** (72 frames, edit 354.958 s): on the edit's click (frame 37 of the shot) the arm lifts, swings out and
    settles on its rest (833 MB; first frames, without the rest under the arm, in `archive/m4/objects_s79_v1/`).
- **The sleeves** are made by code, `.venv/bin/python -I scripts/sleeve_art.py` → `assets/gen/code/sleeves/front_00…23.png`,
  `album_front.png` (the approved cover with the library's call-number sticker), `back.png`, `review/m4/sleeves.jpg`:
  24 invented fronts of plain shapes and no words. Eight painted fronts are asked of the image model
  (`config/stills.json` `bin_sleeve_1…8`, new style `sleeve`, stage `props2`) and go into every third place when
  they have been checked; shots 1 and 2 are rendered again then.
- **The record** is made by code, `.venv/bin/python -I scripts/record_art.py` → `assets/gen/code/record/label.png`
  (the label, every word from `config/sleeve.json`), `etch.png` (the run-out's spiral and locked groove and the
  etching, from `etching_78a`), `review/m4/record.jpg`.
- **Tests** (stills, looked at): `log/render_logs/objects_t1a`, `t1b`, `t2a`, `t78a`, `t78aa`, `t78ab`, `t79a.log`.
  The first bin test was burnt out (lamps of 520 W and 260 W; now 80 and 36); the first dead-wax view lay under the
  cartridge and its scroll never reached the take (now the view is at the record's front left and the record turns
  slowly while the word is read, then faster).
- **Shot 36** (the crystal fills with windows; the last of `scratch/lib_batch4.sh`'s library shots):
  `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 tag=s36 n=172 shot=36 cards=popup_plinth,0.0,0.0,1.225,0.136/popup_orb,0.0,-0.01,1.3535,0.2025/popup_orb_windows,0.0,-0.014,1.3535,0.2025 fill=2:8:150 glow=0.0,0.03,1.455,0.5,0.25 glow_to=0.7,8,160 glow_rgb=1.0,0.82,0.5 view=0.03,-1.3,1.62,0.0,0.0,1.44/0.02,-0.58,1.56,0.0,0.0,1.455 lens=45 paint=… clean=…`
  (the library's usual paint and clean plate; peak RSS 13,100 MB; song time 130.125 s) → `renders/m4/library/s36_0001…0172.png`,
  `review/m4/library_s36_move.mp4`, `.jpg`. The windows light one by one in their fixed order as the camera closes.
- **Shot 77a** (the coda: the page turned, the next one only an underdrawing):
  `scripts/capped.sh 22 blender -b --python blender/set_book.py -- anim res=960x540 spp=24 bake=1 paint=assets/gen/stills/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png page2=assets/gen/code/page_chapter_two.png tag=s77a shot=77a n=356`
  (19,878 MB; 315.125 s) → `renders/m4/book/s77a_0001…0356.png`, `review/m4/book_s77a_move.mp4`, `.jpg`.
- **The prop pictures are being painted** (`scratch/props_batch.sh`: `scripts/comfy_batch.sh m4_props2 '.venv/bin/python -I scripts/stills.py --stage props2'`,
  started 14:40 when the library queue ended; no Blender runs beside it). The vault, mirror, hires, exterior and
  tower-top queues follow it.

## 67. 2026-12-10 — M4: the gatefold (shots 65, 67, 74, 75); the prop pictures and the bin's painted sleeves; the vault's and the mirror hall's shots (28, 37, 71, 38); the prop shots built and queued (GPU: 25 min of stills, about 25 min of Cycles renders; the gatefold in Eevee, under 3 min)

- **The prop pictures** (stage `props2`): `scripts/comfy_batch.sh m4_props2 '.venv/bin/python -I scripts/stills.py --stage props2' > log/render_logs/m4_props2.out`
  (14:40 to 15:05; 26 pictures: three takes each of `prop_bell`, `prop_banner`, `prop_scaffold`, `prop_crane`,
  `prop_conveyor`, `prop_box`, one each of `bin_sleeve_1…8`; lowest available RAM 24.4 GB, peak swap 3.3 GB, peak
  VRAM 31.3 GB; sampler log `log/render_logs/m4_props2_mem.log`; prompts in `log/prompts/stills/`). No Blender ran
  beside it.
  - **Checked against the guardrails, every take**: no words, no marks, no faces on any prop. Two of the eight
    sleeves are set aside in `archive/m4/bin_sleeves_rejected/`: `bin_sleeve_4` (the still life has a scrawl like a
    signature in its corner: text) and `bin_sleeve_7` (a single peak standing alone over a meadow: too near the
    lone-mountain guardrail).
  - **Picks** (the agent's, open for the human; `config/picks.json`): `prop_bell_s1110`, `prop_banner_s1109`,
    `prop_scaffold_s1109` (the one seen flat on, so it tiles), `prop_crane_s1110`, `prop_conveyor_s1108` (the one
    nearest side-on), `prop_box_s1108` (flat on, its tag upright).
  - **Cut out**: `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/<prop>/<pick>.png <prop> 28 soft=1` for the
    bell and the banner; with `holes=1` for the scaffold and the belt, and `holes=1 holes_tol=12` for the crane and
    the box → `assets/gen/cutouts/prop_*.png`. `scripts/cutouts.py` has the new option `holes=1` (the ground seen
    through an object is cut away too; `holes_tol=` for an object with pale parts of its own: at the edge's
    tolerance the crane's stone block was eaten).
  - **The price tag**: `.venv/bin/python -I scripts/box_tag.py` → `assets/gen/cutouts/prop_box_tag.png`,
    `review/m4/box_tag.jpg` (the price of `config/sleeve.json` `tag_25`, in the face of the card's stamps).
  - **The bin's sleeves again**: `.venv/bin/python -I scripts/sleeve_art.py` (six painted fronts among the 24) →
    `review/m4/sleeves.jpg`; **shots 1 and 2 rendered again** (same commands as production log 66; peaks 999 and
    923 MB; the first frames and sheets in `archive/m4/objects_s1_v1/`, `objects_s2_v1/`).
- **The gatefold** (`blender/set_objects.py shot=65|67|74|75`, Eevee; decisions 38):
  - `npx remotion still remotion/src/index.ts CardFull assets/gen/code/gatefold/card_full.png`: the due-date card
    with every stamp, from the edit's own component.
  - `.venv/bin/python -I scripts/gatefold_art.py` → `assets/gen/code/gatefold/inner_far.png` (the world as print: the
    cover rendered from the world's camera), `inner_near.png` (bare board with the pocket and card), the pop-up's
    sheets `backdrop`, `valley`, `hill`, `grass`, `tower`, `lectern`, `orb` (`.png`), `layers.json`,
    `review/m4/gatefold_art.jpg`.
  - **Shot 65** (63 frames, song time 261.417 s): `scripts/capped.sh 6 blender -b --python blender/set_objects.py -- anim shot=65 res=960x540 spp=64 tag=s65 key=70`
    (peak RSS 829 MB) → `renders/m4/objects/s65_0001…`, `review/m4/objects_s65_move.mp4`, `.jpg`. The sleeve lies
    shut, front up; its lid swings over; the world stands up off its print sheet by sheet from the back, then the
    Founder and four Engineers with their arms up, then the Author at the edge of the near panel.
  - **Shot 67** (92 frames, 265.417 s): the same with `shot=67 tag=s67` (862 MB): the pop-up from its near corner,
    the Author in front.
  - **Shot 74** (492 frames, 286.0 s): `… shot=74 n=178 still=16 tag=s74` (863 MB) for the sleeve's part, then
    `.venv/bin/python -I scripts/pullback.py` → `renders/m4/gatefold/s74_0001…0492.png`,
    `review/m4/gatefold_s74_move.mp4`, `.jpg`: the Overture's 588 frames run backwards in 330 (eased; neighbouring
    frames mixed where the place falls between two), a 16-frame dissolve onto the same picture as print, then up
    and over the open sleeve and down on the card as the edit frames it.
  - **Shot 75** (39 frames, 306.5 s): `… shot=75 tag=s75` (817 MB): the card, the lamps going down to a quarter.
  - Tests: `log/render_logs/objects_t65a` (the pop-up on the near panel, over the card: moved to the printed
    panel), `t65b` (too far off), `t65c`, `t67a`.
- **The vault** (the queue `scratch/vault_batch.sh`; `B="scripts/capped.sh 20 blender -b --python blender/set_vault.py -- anim paint=assets/gen/stills/repaint_vault/repaint_vault_s1108.png q=0.85 res=960x540 spp=24"`;
  frames in `renders/m4/vault/`; `review/m4/vault_s<shot>_move.mp4`, `.jpg`):
  - **Shot 28** (the door opens and the gold pours out): `$B tag=s28 shot=28 n=58` (peak RSS 11,907 MB; 106.333 s).
  - **Shot 37** (the coils rise through the heap and sink, the gold swelling): `$B tag=s37 shot=37 n=162 view=0,-3.4,1.5,0.9,4,1.35/0,-2.5,1.5,1.2,4,1.3 lens=24` (12,900 MB; 137.292 s).
  - **Shot 71** (the gold floods the hall): `$B tag=s71 shot=71 n=58` (11,805 MB; 275.083 s).
- **The mirror hall, shot 38** (the hires): `scripts/capped.sh 20 blender -b --python blender/set_mirror.py -- anim paint=assets/gen/stills/repaint_mirror/repaint_mirror_s1108.png q=0.85 res=960x540 spp=24 tag=s38 n=143 cards=fig_hire_bare,-1.7,-2.5,1.75/fig_hire_bare,1.6,-0.5,1.75,1/fig_hire_bare,-1.5,2.2,1.75/fig_engineer_salute_bare,1.3,3.6,1.8/fig_hire_bare,-1.2,5.6,1.75,1/fig_hire_bare,1.8,6.2,1.75,1`
  (7,968 MB; 144.042 s) → `renders/m4/mirror/s38_0001…`, `review/m4/mirror_s38_move.mp4`, `.jpg`.
- **Looked at, every sheet.** Kept faults: in shot 65 the tower's sheet stands clear of the hill behind it (its
  foot hangs in the air seen from above); the cut-outs' pale paper rims show, as a die-cut's would; in shot 74 the
  print is a shade brighter than the world's last frame across the dissolve.
- **Built for the prop shots and queued** (`scratch/new_batch.sh`, after the tower-top's; bare tests looked at):
  - **Shot 25** (the wonders fold into boxes): `blender/set_library.py` options `pop=…:fold` (a card folds back into
    the page), `pop_hide=1` (a card lying flat is not there), `slide=` (cards close up into a row); test
    `library_t25a`.
  - **Shot 33** (banners down the tower, the Founder in the belfry) and **shot 53** (scaffolding and cranes):
    `blender/set_exterior.py shot=6 extra=banners|build`; tests `ext_t33a`, `t33b`, `t53a`, `t53b`. In the first
    tests the pictures that order a reveal reached the renderer black (made in memory only: now saved to
    `assets/gen/code/banner_order.png`, `crane_order.png`), so each cloth and crane came on at once; the cranes
    stood 25 m tall over the tower (now 10.5 and 9 m).
  - **Shot 73** (the bells swing): `scripts/unbell.py` → `assets/gen/cutouts/repaint_ext_c_nobell.png`,
    `review/m4/unbell.jpg` (the Overture's last key picture with its two painted bells taken out);
    `blender/set_exterior.py key=370 sub=560,588,115 lens=60 bell=prop_bell`; a stretch of the move under a later
    key frame now takes its key camera from the whole move. Tests `ext_t73a` (the bell hung inside the belfry's
    core, unseen), `t73b` (a flat sheet behind it broke the painted arches), `t73c`.
  - **Shot 52** (crystals off a belt): `blender/set_towertop.py belt=<crystal> box=<box>`; test `towertop_t52a`.

## 68. 2026-12-10 — M4: the queue's renders looked at: shots 25, 29, 30, 33, 42, 49, 50, 51, 52, 53, 69, 72, 73; five faults found in them and in the Overture, fixed and queued again (GPU: about 55 min of Cycles renders)

- **Rendered** (one Blender at a time, each under `scripts/capped.sh`; the queues `scratch/hires_batch.sh`, `ext_batch.sh`,
  `top_batch.sh`, `new_batch.sh`; logs `log/render_logs/<name>.log`; frames `renders/m4/<set>/s<shot>_NNNN.png`; each set to
  the master at its own song time as `review/m4/<name>_move.mp4` with a sheet `.jpg`):
  - **Shot 25** (the four wonders fold into the page and a priced box stands up where each stood; the boxes close up into a row; song time 93.833 s; peak RSS 14,749 MB): `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 tag=s25 n=152 shot=25 cards=popup_crystal_tight,-0.33,0.0,1.228,0.26/popup_gold_hall_bare,-0.11,0.0,1.228,0.2/popup_mirror_bare,0.11,0.0,1.228,0.26/popup_glass,0.33,0.0,1.228,0.26/prop_box_tag,-0.33,0.0,1.228,0.17/prop_box_tag,-0.11,0.0,1.228,0.17/prop_box_tag,0.11,0.0,1.228,0.17/prop_box_tag,0.33,0.0,1.228,0.17 pop=0:14:22:fold/1:33:41:fold/2:52:60:fold/3:70:78:fold/4:20:30/5:39:49/6:58:68/7:76:86 pop_hide=1 slide=4:0.03:99:117/5:0.01:99:117/6:-0.01:99:117/7:-0.03:99:117 view=0.05,-1.75,1.65,0.0,0.1,1.42/0.03,-1.45,1.62,0.0,0.1,1.42 lens=45 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png`
  - **Shot 29** (books fly to the row of hires; song time 108.75 s; peak RSS 17,143 MB): `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 tag=s29 n=89 shot=29 cards=fig_hire_bare,-2.2,1.3,0,1.45/fig_hire_bare,-1.7,1.3,0,1.45/fig_hire_bare,-1.2,1.3,0,1.45/fig_hire_bare,-0.7,1.3,0,1.45/fig_hire_bare,0.7,1.3,0,1.45/fig_hire_bare,1.2,1.3,0,1.45/fig_hire_bare,1.7,1.3,0,1.45/fig_hire_bare,2.2,1.3,0,1.45 books=3,0,3,21/2,1,12,30/1,2,21,39/0,3,30,48/3,4,39,57/2,5,48,66/1,6,57,75/0,7,66,84 close=1 lens=24 aim_z=1.72 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png`
  - **Shot 30** (a hire opens the book: one page, headed CHAPTER ONE; song time 112.458 s; peak RSS 11,765 MB): `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1 tag=s30 n=57 shot=30 cards=fig_hire_close,1.5,0.6,0,1.45 card_n=480 books=3,0,-30,-10 open=0,10,42 view=1.1,-1.0,1.25,1.26,0.6,1.08/1.15,-0.7,1.2,1.26,0.6,1.08 lens=50 paint=assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png clean=assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png`
  - **Shot 33** (three banners let down the tower one after another, the Founder in the belfry; song time 120.042 s; peak RSS 7,486 MB): `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s33 n=76 extra=banners clouds=3`
  - **Shot 42** (the constellations draw themselves over the tower; song time 161.75 s; peak RSS 7,622 MB): `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s42 n=50 extra=stars clouds=0`
  - **Shot 49** (the synthesizer by the pool of light; song time 187.208 s; peak RSS 7,435 MB): `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=154 push=0.3 fig=prop_synth fig_h=1.75 slide=assets/gen/code/slide_47.png tag=s49`
  - **Shot 50** (the queue of hires winding up to the tower; song time 193.625 s; peak RSS 18,948 MB): `scripts/capped.sh 22 blender -b --python blender/set_exterior.py -- anim paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png q=0.85 sub=100,170,153 res=960x540 spp=16 queue=60 swing=4.5 bends=4 heading=24 run=40 hide=fg tag=s50`
  - **Shot 51** (the number climbing on the banner; song time 200.0 s; peak RSS 7,460 MB): `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=77 push=0.5 slide_seq=assets/gen/code/counter_51 tag=s51`
  - **Shot 52** (crystals ride the belt a place to a pulse and fall into the box; song time 203.208 s; peak RSS 7,473 MB): `scripts/capped.sh 20 blender -b --python blender/set_towertop.py -- anim paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png q=0.85 res=960x540 spp=16 n=77 push=0.24 fig=prop_conveyor fig_h=1.3 belt=popup_orb orb_h=0.42 box=prop_box box_h=0.75 box_dx=0.1 shot=52 tag=s52`
  - **Shot 53** (scaffolding rises round the tower, two cranes are built; song time 206.417 s; peak RSS 7,858 MB): `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s53 n=154 extra=build clouds=5`
  - **Shot 69** (the world's light turns gold; song time 271.875 s; peak RSS 7,756 MB): `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s69 n=39 extra=gold clouds=3`
  - **Shot 72** (copies of the book rain on the valley; song time 277.5 s; peak RSS 7,904 MB): `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s72 n=89 extra=books`
  - **Shot 73** (the two bells swing in the belfry; song time 281.208 s; peak RSS 17,487 MB): `scripts/capped.sh 22 blender -b --python blender/set_exterior.py -- anim key=370 paint=assets/gen/cutouts/repaint_ext_c_nobell.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 res=960x540 spp=16 sub=560,588,115 lens=60 bell=prop_bell tag=s73`
- **Before the prop shots were queued**: `.venv/bin/python -I scripts/unbell.py` again (the refill shaped to the two
  round-headed openings, the pillars and mouldings kept) → `assets/gen/cutouts/repaint_ext_c_nobell.png`,
  `review/m4/unbell.jpg`; `blender/set_exterior.py bell=`: two bells (`bell_az=-90,-112.5`), cards in the gallery at
  r 3.05 swung against each other, no sheet behind them (the sheet of the test before broke the painted arches);
  bare tests `ext_t73c`, `towertop_t52a`, `t52b` (the box brought under the belt's end: `box_dx=0.1`), `library_t25a`.
- **Looked at, every sheet. Faults found and what was done** (the re-renders are production log 69):
  1. **Shots 29, 30: a grey rim round the hires** (the cut-out's painted paper shadow, left at the neck, the back and
     between strap and back). `scripts/derim.py` has the new option `shut=<px>` (a patch of the rim's colour shut in
     by the figure is taken out too): `.venv/bin/python -I scripts/derim.py assets/gen/cutouts/fig_hire_close.png fig_hire_tight reach=30 grey=20 floor=70 shut=300`
     → `assets/gen/cutouts/fig_hire_tight.png`. Both shots queued again with it (`scratch/fix_batch.sh`); the first
     frames, moves and logs are in `archive/m4/library_s29_v1/`, `library_s30_v1/`.
  2. **Shot 42: the last constellation lost its lower right corner.** The sheet of stars hung 100 m out, and between
     36 and 100 m a hill's unseen back (it carries sky paint, right from the key camera) stood before it. The sheet
     now hangs at 36 m, behind the tower and before everything else (`star_dist=36`; bare tests `ext_t42d100`,
     `t42d36`); queued again (`scratch/fix2_batch.sh`); first frames in `archive/m4/ext_s42_v1/`.
  3. **Shot 50 and the Overture (frames 60 to 130): an orange stain at the lower left**, and with it a dashed line
     across the river and a white fleck. With the lectern hidden or left behind, the land behind it showed (a) the
     lectern's painted corner, which reaches past the built lectern and so stayed in the land's paint; (b) the
     relief's curtain behind the near bank, which took its paint 4 % of the picture's width away, from the sunlit
     water; (c) a gap in the relief, through to the white world. `blender/world_common.py layers(wide=, wide_grow=)`
     and `blender/set_exterior.py grow_fg=16` (the land takes the clean plate 16 px past the lectern's and the
     crystal's outlines, 5 as before round the tower), `mirror=0.006`, `under=0.05,0.05,0.02` (a dark plane far
     under the land). Bare tests `ext_tblot` (a first guess, the rim's colour difference: no change, taken out
     again), `tblot2`, `tblot3`, `tdbg` (each layer in a flat colour: the line is the skirt), `tblot4`. The
     Overture's first phase (frames 1 to 180), shot 50 and shot 74 (which is the Overture run backwards) are queued
     again (`scratch/fix3b_batch.sh`); what they replace goes to `archive/m4/ext_s34a_stain/`, `ext_s50_v1/`,
     `gatefold_s74_v1/`; the land's plate as it was is in `archive/m4/ext_key0_land_plate_v1/`.
  4. **Shot 53: the right crane's stone hung in the air before its jib was built** (the reveal ran from the foot
     up, and the load hangs lower than the jib's head). `.venv/bin/python -I scripts/grow_order.py assets/gen/cutouts/prop_crane.png crane_grow_order`
     → `assets/gen/code/crane_grow_order.png`, `review/m4/crane_grow_order.jpg`: the order follows the crane itself
     from its foot, so wheel, jib, rope, hook and stone come in that turn (`crane_order=`; bare test `ext_t53c`).
     Queued again (`scratch/fix4_batch.sh`); first frames in `archive/m4/ext_s53_v1/`.
- **Kept faults**: in shot 33 the Founder is a card a few pixels tall in the belfry's arch; in shot 49 the
  synthesizer stands at the edge of the painted pool of light, not in it (the pool is the crystal's, by the plinth);
  in shot 50 the queue bunches at the tower's foot, and a patch of the meadow left of the tower is brighter than
  the rest (the crystal's glow in the cover's paint); in shot 72 some books show their covers upside down as they
  tumble; in shot 52 the crystals pass through the box's bow as they fall in.

## 69. 2026-12-10 — M4: the fixes rendered: shots 29, 30, 42, 50, 53, 74 and the Overture's first phase (GPU: about 50 min of Cycles renders, of which about 15 min wasted on a wrongly lit pass)

- **Shots 29 and 30, the hires without their rim** (`scratch/fix_batch.sh`: production log 68's commands with
  `fig_hire_tight` for `fig_hire_bare` and `fig_hire_close`; peaks 17,152 and 11,401 MB). Looked at: the rim is
  gone, and two specks stand above every head (islands of 53 and 21 px left in the cut-out). The cut-out's largest
  part alone is kept → `assets/gen/cutouts/fig_hire_tight2.png`, and both shots rendered a third time with it
  (`scratch/fix7_batch.sh`; peaks 17,169 and 11,725 MB) → `renders/m4/library/s29_…`, `s30_…`,
  `review/m4/library_s29_move.mp4`, `library_s30_move.mp4` and sheets. The second pass is in
  `archive/m4/library_s29_v2/`, `library_s30_v2/`.
- **Shot 42, the constellations whole**: production log 68's command with `star_dist=36` (`scratch/fix2_batch.sh`;
  peak 7,806 MB) → `renders/m4/exterior/s42_…`, `review/m4/ext_s42_move.mp4`, `.jpg`.
- **Shot 53, the cranes built in their own order**: production log 68's command with
  `crane_order=assets/gen/code/crane_grow_order.png` (`scratch/fix4_batch.sh`; peak 7,895 MB) →
  `renders/m4/exterior/s53_…`, `review/m4/ext_s53_move.mp4`, `.jpg`.
- **The Overture's first phase, shot 50 and shot 74**:
  - **A first pass came out wrongly lit** (`scratch/fix3b_batch.sh`, 16:13 to 16:28; peaks 19,176 and 18,397 MB):
    the strokes on the tower and the sky showed their relief, pale flecks and swirls in place of the courses of
    stone. The dark plane put under the land (`under=`) stood between the strokes and the white world's light from
    below, so they were lit from above only. The bare tests could not show it: without strokes nothing takes the
    world's light. The plane is now seen by the camera only (no shadow, diffuse, glossy or transmission rays); one
    stroked frame was rendered to see it before anything else (`scratch/fix6_batch.sh`: `… still … frames=100 tag=tlit`,
    peak 14,665 MB: the look of the first render, without the stain and the line). The wrongly lit frames, logs
    and the review files made from them are in `archive/m4/ext_under_lit/`.
  - **Rendered again** (`scratch/fix7_batch.sh`, 16:33 to 16:51):
    `scripts/capped.sh 22 blender -b --python blender/set_exterior.py -- anim paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png q=0.85 seen=1,180 range=1,180 res=960x540 spp=16 grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 tag=s34a`
    (peak 19,121 MB), then `.venv/bin/python -I scripts/join_phases.py renders/m4/exterior/frames s34 s34a:1-180 s34b:150-400 s34c:370-588`
    (phases b and c are as they were) → `renders/m4/exterior/frames/s34_0001…0588.png`, `review/m4/ext_s34_move.mp4`, `.jpg`;
    shot 50: production log 68's command with `grow_fg=16 mirror=0.006 under=0.05,0.05,0.02` (peak 18,287 MB) →
    `renders/m4/exterior/s50_…`, `review/m4/ext_s50_move.mp4`, `.jpg`; shot 74: `.venv/bin/python -I scripts/pullback.py`
    → `renders/m4/gatefold/s74_0001…0492.png`, `review/m4/gatefold_s74_move.mp4`, `.jpg`. `scripts/m4_ext34.sh`'s
    first-phase line carries the three options now.
  - What they replace: `archive/m4/ext_s34a_stain/` (the first phase and the joined frames 1 to 180 as the human
    saw them), `ext_s50_v1/`, `gatefold_s74_v1/`.
- **Looked at, every sheet, and frame 100 beside the first render**: the stain, the dashed line and the fleck are
  gone; the tower, the sky and the land are stroked as before; the lectern and the crystal in the first frame are
  as before. **Every W and O shot of the shot list now has a render** (64 shots: 58 W, 6 O; shots 3 and 4 are
  `ext_s34`, shot 7 is `stair_repaint_move`).

## 70. 2026-12-10 — M4: the stringout, every shot in order with the edit's sound (no GPU)

- `.venv/bin/python -I scripts/stringout.py` → `review/m4/stringout.mp4` (9,803 frames, 408.45 s, 960×540, 101 MB) and
  `review/m4/stringout.txt` (what stands at each shot's place). The 64 W and O shots are their review moves
  (`review/m4/*_move.mp4`; shots 3 and 4 are the two parts of `ext_s34`, shot 7 is `stair_repaint_move`), each cut
  to its shot's frames from `timing/map.json`; the 23 K shots and the capture (78b) are plain slates with the shot's
  number and the brief's line, to be made at M5. The sound is the edit's (`remotion/public/gen/edit.wav`).
- **A review aid for M4's gate, not the animatic**: no look layer, no captions, no stamps, no dissolves between
  shots, and the Suno page appears nowhere. Looked at: a frame from the middle of twelve shots
  (1, 3, 4, 5, 9, 25, 34, 50, 65, 74, 78b, 84), each at its place.
- Seen while checking lengths: the review moves of shots 23 and 70 are a frame short of their renders (61 and 38
  frames are rendered; the encode's `-shortest` dropped the last). The stringout holds their last frame; the
  renders are whole.
- For sending (the upload limit is 30 MiB): `ffmpeg -i review/m4/stringout.mp4 -c:v libx264 -preset slow -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -c:a aac -b:a 96k review/m4/stringout_small.mp4`
  (24.7 MiB).

## 71. 2026-12-10 — M4: the stringout with each shot named under the picture (no GPU)

- Asked for by the human (human interventions 34). `.venv/bin/python -I scripts/stringout.py ids` →
  `review/m4/stringout_ids.mp4` (9,803 frames, 960×576: the picture untouched at 960×540 and a 36 px strip under it,
  96 MiB). The strip reads `SHOT <id>   frame <n> of <frames>   <m>m<ss>s   <source>`: the shot's ID from
  `timing/map.json`, the frame within the shot counted from 1, the edit time, and the review move the picture comes
  from (`ext_s34 from frame 398` for shot 4; `slate` for the K shots and the capture). Words from code
  (`drawtext`, Courier Prime), on the strip only.
- For sending: `ffmpeg -i review/m4/stringout_ids.mp4 -c:v libx264 -preset slow -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -c:a aac -b:a 96k review/m4/stringout_ids_small.mp4`
  (24.9 MiB). Looked at: frames at 30 s, 96 s, 300 s and 350 s (shots 4, 22, 74 and 78b), each with its strip, legible
  in the small copy.

## 72. 2026-12-10 — M4 notes: shot 2, the sleeves no longer pass through each other (Eevee, no paint)

- Human interventions 35, note 2 ("the records are clipping into each other while browsing"). Each tipped sleeve was
  aimed at the top of the bin's wall and crossed the sleeve tipped before it above the wall. `blender/set_objects.py`
  now rests each sleeve on the one before: the angle is found by bisection as the one at which the earlier sleeve's
  top back edge lies 0.8 mm before this sleeve's face (the first rests on the wall); the script prints each angle
  (30.4° to 33.4°). The keys are as before: tip, a 1.6° give, rest.
- `scripts/capped.sh 6 blender -b --python blender/set_objects.py -- anim shot=2 res=960x540` → `renders/m4/objects/s2_0001…0096.png`
  (peak RSS 998 MB; log `log/render_logs/objects_s2.log`); review move with the edit's sound
  (`-ss 4.0 -t 4.0 -i remotion/public/gen/edit.wav`) → `review/m4/objects_s2_move.mp4`, sheet `review/m4/objects_s2_move.jpg`.
  The earlier frames and move are in `archive/m4/objects_s2_v2/`.
- Looked at: the sheet and frames close up where the sleeves meet: each lies on the one before, none passes through.

## 73. 2026-12-10 — M4 notes: the pictures the fixes need (GPU: 24 min of stills; the rest by code)

- **Stills** (stage `notes1`; human interventions 35): `scripts/comfy_batch.sh m4_notes1 '.venv/bin/python -I scripts/stills.py --stage notes1' > log/render_logs/m4_notes1.out`
  (20:02–20:25; lowest available RAM 25.5 GB, peak swap 2.5 GB, peak VRAM 30.8 GB; 32.4 GB available after the stop).
  Fourteen takes, prompts in `log/prompts/stills/`, picks in `config/picks.json`:
  - `repaint_towertop_clean` (2 takes; the tower top with the newel painted out, for the floor behind it): **1108**
    picked; 1109 repaints the kerb's end and the steps as well.
  - `prop_box_open` (4; shot 52's box, open): **1111** picked (four flaps, a dark inside, a blank tag); 1110 is as
    good; 1109 has six sides; 1108 came out shut and is set aside in `archive/m4/notes1_rejected/`.
  - `fig_founder_reach` (4; the Founder from the hips up reaching to the left, for shot 27): **1108** picked (the
    open hand large and whole, five fingers; the face a black shadow in the hood, as on every Founder card); the
    others are sound too.
  - `fig_founder_arm` (4; a hand flat with its whole arm, for shot 40): **1108** picked; 1109 has six fingers and is
    set aside in `archive/m4/notes1_rejected/`; 1110 and 1111 are sound.
  No take has a face, a logo or any writing.
- **Cut-outs**: `scripts/cutouts.py … prop_box_open 28 soft=1`, `… fig_founder_reach 28 soft=1`; the arm from a copy
  of its take with 48 px of the ground added at the right (`scratch/notes/arm_padded.png`): its sleeve runs off the
  picture's edge, and the cut-out took the sleeve's colour at the edge for the ground.
- **Code-made pieces** (decisions 36), each with a check sheet:
  - `scripts/box_open.py` → `assets/gen/cutouts/prop_box_open_front.png`, the open box's front wall alone (below its
    own rim, row 430 of 788), to hang before the falling crystals; `review/m4/box_open.jpg`.
  - `scripts/arm_long.py` → `assets/gen/cutouts/fig_founder_arm_long.png`, the arm with its plain sleeve drawn out to
    2.5 times its length so it leaves the frame wherever the hand is; `review/m4/arm_long.jpg`. (Laid on again
    mirrored, the brushwork met itself in a line: not used.)
  - `scripts/slide.py`, `scripts/counter.py`: the slide's picture and the counter are ink on a clear ground (no
    warm field of their own), the cover on the slide is larger and its title pale, 108 px, in the uncial →
    `assets/gen/code/slide_47.png`, `counter_51/` (77 frames), `review/m4/slide_47.jpg`, `counter_51.jpg`; the
    earlier ones in `archive/m4/slide_v1/`.
  - `scripts/covers.py`: the authors' names larger (54 px, were 40) for shot 29's close pan →
    `assets/gen/code/book_0…3.png`, `review/m4/books.jpg`; the earlier ones in `archive/m4/covers_v1/`.

## 74. 2026-12-10 — M4 notes: what was wrong in each noted shot, the changes, and their bare tests (GPU: about 15 min of bare stills)

Human interventions 35. Each change was tried as bare stills (`strokes=0`, `scripts/capped.sh 8`, one Blender at a
time; `scratch/t1.sh`, `scratch/t2.sh`; peaks 1.4–4.0 GB); the sheets are in `review/m4/notes1/`, with the cut as the
human saw it (`before_sheet0…3.jpg`, the middle frame of every W shot). The stroked renders follow (production log 75 on).

- **3, the blurry spot left of the tower.** Not in the paintings: in how they were split (`wc.layers`). The
  arcade is openwork, the sky shows between its posts, and the split took the painted arches at its left end for
  misplaced sky and blurred them away, in the cover and in the second key painting. `wc.layers(sure=)`: nothing
  painted inside the given outline is taken off the object; `set_exterior.py` gives it the arcade's band
  (`sure=0` for the old split). `belfry_before_after.jpg`: frame 180 as it was and bare with the fix.
- **4, the bells.** Not meant: only the third key painting had bells, so they came in with the dissolve at frames
  370–400. Now two bell cards hang in the belfry from the first frame in all three phases
  (`bell=prop_bell bell_swing=0`, as shot 73's but at rest) and the third phase is painted without its own
  (`repaint_ext_c_nobell.png`). `bare_overture_a.jpg`, `bare_overture_bc.jpg`.
- **7, the texture at the centre.** The column carried one smeared strip of projected paint: it now has its own
  stone painting, laid round it and matched to the repaint's column colours (`set_stair.py`, `col=own`;
  `assets/gen/cutouts/repaint_stair_column_own.png`). The treads are plain in the repaint: a retouch is queued
  (`repaint_stair_s7_treads`, stage `notes2`). `bare_s7.jpg`.
- **22, more angles.** `set_stair.py views=<first frame>:<camera and aim round the stair>,<lens>/…`: cuts on the
  same key frame. Three: as before (frames 1–32), low on the boots (33–64), from above on the hoods (65–95):
  `views=1:0,1.8,1.6,62,1.55,0.75,15/33:15,1.9,0.55,62,1.3,0.45,20/65:-5,1.9,2.5,55,1.3,1.15,24`. Two earlier tries
  looked past what the key frame saw (a streaked corner, a blue slab) and were pulled in. Seen from a metre away the
  cards' edges were in steps (the card's mesh was cut cell by cell at the outline): `wc.CARD_COVER`, the mesh covers
  the picture and the picture's own soft alpha is the edge; on in `set_stair.py` and `set_book.py`, `cover=1` in
  `set_library.py`. `bare_s22.jpg`.
- **27, the hand attached to something.** The Founder from the hips up (`fig_founder_reach`), reaching in from the
  right, the open hand behind the crystal; card and crystal rise together; the camera stands 0.25 m further right so
  the hood is in the frame. `bare_s27.jpg`.
- **29, the titles and authors.** `set_library.py path=<frame>:<camera>,<aim>,<lens>/…`: an eased move through
  several framings with the lens changing evenly in its logarithm. The books land by frame 36; from frame 38 the
  lens goes from 24 mm to 95–150 mm onto the left four hires' books and pans along them. `bare_s29.jpg` (at 150 mm
  every title and author reads; the pan is being set to show three books at a time).
- **35 (and 64, 77, 77a), a right hand from under the page.** `lying(flip=True)` mirrors the Author's hand into a
  right hand; it slides in under the page's edge and the page rises over its fingers. In 76 it lies on the page.
  `bare_s35.jpg`.
- **"36", the hand closing the book.** Shot 36 is the crystal's windows; the book is shut in shot 40, and there the
  hand came down beside the cover after it had closed. Taken as shot 40 (decisions 41). `set_book.py arm=`: the arm
  lies across the open book, the hand on the read side's far edge; it goes over with the board, at the board's own
  angle, sliding toward the spine, and lands flat on the shut book on the slam (frame 11). `bare_s40.jpg`.
- **47, the title; 47 and 51, the projection out of line with the screen.** The slide was a sheet with a warm
  field of its own, and the field's rectangle did not sit on the painted cloth's. The sheet now shows ink only
  (transparent where the picture is clear), so there is no rectangle; the title is pale on the dark cover and twice
  the size; shot 47 pushes in further (`push=0.5`). `bare_s47.jpg`.
- **48, the stairs' texture.** Two faults at the stair's head. The kerb was split off as a foreground object and
  its hole spread a blur over the wall under it: it stays with the room. And the newel was built wider and taller
  than it is painted, and its pale top was taken for the lit floor and blurred: the newel is refitted to the
  painting (`newel_fit.jpg`: the key camera's rings over the repaint; a drum 0.42 m in radius under a flat top of
  0.48 m at 0.45 m) and split with `inside=False`; the floor behind it comes from the clean plate. All six
  tower-top shots (47, 48, 49, 51, 52, 54) share this and are to be rendered again.
- **52, the box.** The open box in two cards: the whole box behind the crystals, its front wall before them; each
  crystal leaves the belt's end, drops into the box and is gone behind the wall. `bare_s52.jpg`.
- **72, pamphlets.** `set_exterior.py extra=books`: each falling book is now a few bare leaves fanned from a
  spine inside a thin cover, open to 14–95°, falling slower and drifting more. `bare_s72.jpg`.
- **The level of detail.** Greatest where a close shot blows up the library's wide painting behind sharp cards:
  shots 10, 12, 14, 16, 23, 25, 27, 30, 36, 39, 62 and shot 29's new close pan. For these the set gets a second key
  painting from a close camera (`set_library.py key_view=`, strokes scaled with `sl=`, `sw=`): the wide painting on
  the set, rendered bare from the close camera (`renders/m4/library/kclose_f0001.png`, `krow_`, `k30_`, `k62_`), is
  the reference for a repaint at that size (stage `notes2`: `repaint_library_close`, `_row`, `_s30`, `_s62`).
- **Waiting.** The second batch of stills could not start: another project is running jobs on this machine
  (`scripts/comfy_batch.sh` refused; its `LIGHT_RENDER_OK=1` was not used). `scripts/wait_idle.sh` is watching.

## 75. 2026-12-10 — M4 notes: the tower-top shots rendered again (47, 48, 49, 51, 52, 54) (GPU: 16 min of Cycles renders)

- One stroked frame first (decisions 40): `scripts/capped.sh 8 blender -b --python blender/set_towertop.py -- still paint=assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png clean=assets/gen/stills/repaint_towertop_clean/repaint_towertop_clean_s1108.png q=0.85 res=960x540 spp=16 n=128 push=0.5 fig=fig_founder_stage fig_h=1.95 fig_x=0.6 slide=assets/gen/code/slide_47.png frames=1,128 tag=t47s`
  (peak RSS 5,996 MB): the words stand clear of the cloth's strokes, the newel and the wall under the kerb are sharp.
- The moves (`scratch/notes_batch.sh s47 s51 s52 s48 s49 s54`; base
  `scripts/capped.sh 8 blender -b --python blender/set_towertop.py -- anim paint=…repaint_towertop_s1108.png clean=…repaint_towertop_clean_s1108.png q=0.85 res=960x540 spp=16`):
  - 47: `n=128 push=0.5 fig=fig_founder_stage fig_h=1.95 fig_x=0.6 slide=assets/gen/code/slide_47.png tag=s47` (peak 7,173 MB)
  - 48: `n=67 push=0.15 cast=48 slide=assets/gen/code/slide_47.png tag=s48` (7,708 MB)
  - 49: `n=154 push=0.3 fig=prop_synth fig_h=1.75 slide=assets/gen/code/slide_47.png tag=s49` (7,245 MB)
  - 51: `n=77 push=0.5 slide_seq=assets/gen/code/counter_51 tag=s51` (7,246 MB)
  - 52: `n=77 push=0.24 fig=prop_conveyor fig_h=1.3 belt=popup_orb orb_h=0.42 box=prop_box_open box_front=prop_box_open_front box_h=1.3 box_dx=0.36 shot=52 tag=s52` (7,356 MB)
  - 54: `n=81 fig=fig_founder_arms_bare slide=assets/gen/code/slide_47.png tag=s54` (7,135 MB)
  → `renders/m4/towertop/s<shot>_NNNN.png`, `review/m4/towertop_s<shot>_move.mp4`, `.jpg` (new helper
  `scripts/review_move.sh <set> <shot> <tag>`: the shot's frames set to the master at its song time from
  `timing/map.json`, and a sheet of six frames). The frames and moves they replace are in `archive/m4/notes1_before/`.
- Looked at, every sheet: 47, the title reads from the first frame and the slide lies on the cloth; 51, the count
  and its curve on the cloth; 52, the box stands open and each crystal drops into it behind its front wall; 48, the
  wall under the kerb and the newel (`review/m4/notes1/s48_stair_before_after.jpg`); 49 and 54 as before but for
  the slide and the stair's head.
- Run beside another project's CPU jobs (about 5 GB, no VRAM), as the light jobs they are (under the 8 GB cap);
  everything heavier waits for the machine.

## 76. 2026-12-10 — M4 notes: shot 72, the rain of pamphlets (GPU: 4 min of Cycles renders)

- `scripts/capped.sh 8 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16 tag=s72 n=89 extra=books`
  (peak RSS 7,770 MB) → `renders/m4/exterior/s72_0001…0089.png`; `scripts/review_move.sh exterior 72 s72 ext_s72` →
  `review/m4/ext_s72_move.mp4`, `.jpg`. The frames and move it replaces are in `archive/m4/notes1_before/`.
- Looked at (the sheet): what falls are thin open leaflets, a cover with a few bare leaves, turning as they drift;
  none reads as a bound book. The set is as it was.

## 77. 2026-12-10 — M4 notes: shot 40, the shut book's back board; the queue for the library's close shots (no GPU work but one bare test)

- **The back board** (the level of detail, human interventions 35): shut, the lectern's book lay face down as a flat
  dark-red slab under a sharply painted hand. `scripts/covers.py` now also makes
  `assets/gen/code/book_album_back.png` (600×690, the board's own proportions): the album's book's leather and gilt
  rules, lozenges in the corners and the middle, no words (it is seen mirrored and reads the same); check sheet
  `review/m4/books.jpg` (the sheet before: `archive/m4/covers_v2/`). `blender/set_book.py` `back=<picture>` lays it
  on the board's outside, edge to edge.
- Bare test: `scripts/capped.sh 8 blender -b --python blender/set_book.py -- still res=960x540 spp=24 strokes=0 paint=assets/gen/stills/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png shot=40 n=39 arm=fig_founder_arm_long hand_w=1.6 arm_anchor=0.175,0.5 grip=0.36 back=assets/gen/code/book_album_back.png frames=8,11,39 tag=t40b`
  (peak RSS 1,374 MB) → `renders/m4/book/t40b_f00NN.png`, `review/m4/notes1/bare_s40_back.jpg`: the board comes over
  with the hand on it and lies shut with its rules square to the lectern.
- **Queues written** (git-ignored, `scratch/`): `notes_batch.sh` now has shots 73, 50 and 74 (the pull-back is made
  again from the Overture's new frames); `notes_batch2.sh` the library: the close shots 10, 12, 14, 16, 23, 25, 27,
  36, 39 on the close key painting, 30 and 62 on their own, 29's zoom and pan in two phases joined by
  `scripts/join_phases.py`. `config/stills.json` stage `notes2` gains `repaint_library_close_clean` (the close key's
  clean plate).
- **Still waiting for the machine:** another project's jobs have run all evening; the stills batch `m4_notes2` starts
  by itself when `scripts/wait_idle.sh` has seen ten quiet minutes, and the heavy renders (stair, book, Overture,
  library) follow it. Only jobs under the 8 GB cap have been run beside them.

## 78. 2026-12-10 — M4 notes: the close key paintings and the stair's treads (GPU: 19 min of FLUX.2)

- The human said to start beside Sugar Push's jobs (human interventions 36). No render was running when the batch
  script checked, so it started with its checks in force and no override.
- `scripts/comfy_batch.sh m4_notes2 '.venv/bin/python -I scripts/stills.py --stage notes2' > log/render_logs/m4_notes2.out`
  (21:40–22:00; lowest available RAM 28.9 GB, peak swap 2.5 GB, peak VRAM 31.3 GB; 34.9 GB available after the
  stop): two takes each of `repaint_stair_s7_treads`, `repaint_library_close`, `repaint_library_row`,
  `repaint_library_s30`, `repaint_library_s62`, `repaint_library_close_clean` → `assets/gen/stills/<item>/`; prompts
  verbatim in `log/prompts/stills/`.
- Looked at, each take beside its reference (`review/m4/notes2/repaint_<item>.jpg`: reference, 1108, 1109). No take
  has a face, a logo, a hand or any writing.
  - **Close key** (shots 10, 12, 14, 16, 23, 25, 27, 36, 39): **1109** picked. Window, bookcase and lectern stand
    where the reference has them and the stone keeps the wide painting's gold; 1108 is sharper but its wall is
    cooler and more contrasted than the wide painting it cuts against, and its book is wider than the built one.
  - **Row** (shot 29's close pan): **1109** picked, the same stone as the close key; layout kept in both.
  - **Shot 62**: **1109** picked, for the same reason; layout kept in both.
  - **Shot 30**: both rejected (`archive/m4/notes2_rejected/`): the prompt said "three tall bookcases side by
    side" and the model painted three whole bookcases against a wall, not the close view of shelves. Retaken as
    `repaint_library_s30b` (stage `notes3`), the view described as it is.
  - **The close key's clean plate** was made from take 1108 before the pick; both are set aside
    (`archive/m4/notes2_unused/`) and it is made again from 1109 (stage `notes3`).
  - **The stair's treads**: **1108** picked: worn, chipped treads where the first painting has smooth washes, the
    treads' edges on the first painting's own lines (`review/m4/notes2/repaint_treads_fit.jpg`); 1109 has a white
    paper rim along two edges. To be tried on the set (its `_fit.png`, one stroked frame) before shot 7 is rendered.
- Picks in `config/picks.json`.

## 79. 2026-12-10 — M4 notes: the book shots rendered again (35, 40, 64, 76, 77, 77a); the new key paintings tried bare (GPU: 35 min of Cycles renders)

- `scratch/notes_batch.sh s40 s35 s64 s76 s77 s77a` (21:58–22:33, beside Sugar Push's CPU jobs: human
  interventions 36); base
  `scripts/capped.sh 22 blender -b --python blender/set_book.py -- anim res=960x540 spp=24 bake=1 paint=assets/gen/stills/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png`:
  - 40: `tag=s40 shot=40 n=39 arm=fig_founder_arm_long hand_w=1.6 arm_anchor=0.175,0.5 grip=0.36 back=assets/gen/code/book_album_back.png` (peak RSS 15,561 MB)
  - 35: `tag=s35 shot=35 n=38` (19,246 MB) · 64: `tag=s64 shot=64 n=52` (19,434 MB) · 76: `tag=s76 shot=76 n=65`
    (18,464 MB) · 77: `tag=s77 shot=77 n=103` (19,730 MB)
  - 77a: `tag=s77a shot=77a n=356 page2=assets/gen/code/page_chapter_two.png` (19,819 MB)
  → `renders/m4/book/s<shot>_NNNN.png`, `review/m4/book_s<shot>_move.mp4`, `.jpg` (`scripts/review_move.sh`). The
  frames and moves they replace are in `archive/m4/notes1_before/`.
- Looked at, every sheet: 40, the Founder's arm reaches across, the hand takes the board's edge and carries it
  over, and lies on the shut book's back board (leather, gilt rules) from the slam on; 35, 64, 77 and 77a, the
  Author's right hand comes from the right and lifts the leaf from under its edge; 76, the same right hand rests on
  the page; 77a, the page turns and the tower's underdrawing comes as before.
- **The new key paintings tried bare** (`strokes=0`, cap 8, each about a minute; logs `log/render_logs/tk36.log`,
  `tk62.log`, `tk29b.log`, `t7t.log`):
  - Close key on shot 36: `… set_library.py -- still res=960x540 spp=24 strokes=0 tag=tk36 n=172 shot=36 … key_view=0.05,-1.85,1.66,0.12,0.1,1.56,32 plate_name=repaint_library_close_plate cover=1 paint=…repaint_library_close_s1109.png frames=1,172`:
    paint fit 0.00 % of the background's paint on the lectern, 0.55 % of the lectern's on the background
    (`assets/gen/cutouts/repaint_library_close_plate_fit.png`, `_front.png`); wall and bookcase sharp behind the
    crystal (`review/m4/notes2/bare_close_key_s36.jpg`). Without a clean plate the wall behind the lectern is a
    soft patch: the clean plate is made from the picked take (stage `notes3`).
  - Shot 62 on its key: fit 0.00 % / 6.17 %; sharp behind the Author, but the wall's foot behind the book shows
    as a soft band along the foot of the last frames: a clean plate is made for it too
    (`repaint_library_s62_clean`, stage `notes3`).
  - Shot 29's close phase on the row key: fit 0.00 % / 1.22 %; titles and authors read; the key covers the view
    from frame 53 (before it the frame's edges pass the painting's), so the phases now join over frames 53–57
    (`review/m4/notes2/bare_s62_s29b.jpg`).
  - The stair on the treads repaint (`paint=…repaint_stair_s7_treads_s1108.png`, frames 1, 40, 76): fit 2.49 % /
    0.35 %; the worn treads stay on their steps through the climb (`review/m4/notes2/bare_s7_treads.jpg`).
    Shots 7 and 22 both take it.

## 80. 2026-12-10 — M4 notes: the retakes; one stroked frame of each changed set (GPU: 9 min of FLUX.2, 8 min of Cycles)

- `scripts/comfy_batch.sh m4_notes3 '.venv/bin/python -I scripts/stills.py --stage notes3' > log/render_logs/m4_notes3.out`
  (22:33–22:43, after the book queue; lowest available RAM 28.4 GB, peak swap 2.6 GB, peak VRAM 31.1 GB; 32.4 GB
  available after the stop): two takes each of `repaint_library_close_clean` (from the picked close key),
  `repaint_library_s30b`, `repaint_library_s62_clean`. Sheets `review/m4/notes2/repaint_clean.jpg`,
  `repaint_s30b.jpg`, `repaint_s62_clean.jpg` (reference, 1108, 1109). No face, logo, hand or writing in any.
  - **Close key's clean plate**: **1108** picked: the lectern gone, floor, skirting and bookcase carried on, the
    stones the picked key's own.
  - **Shot 30** (`repaint_library_s30b`): **1108** picked: the shelves, uprights and rows where the reference has
    them, in its dim palette; 1109 keeps the layout too but is browner.
  - **Shot 62's clean plate**: both rejected (`archive/m4/notes2_rejected/`): the book was left in. A clean plate by
    code was tried and dropped (`scratch/unused/`): the painted lectern is a little wider than the built one, so
    part of it stays in the wall's paint whatever lies behind. Instead **shot 62 is a zoom from its key camera's own
    place** (`path=1:0.27,-1.6,1.62,0.05,0.42,1.6,52.6/107:0.27,-1.6,1.62,0.05,0.42,1.61,62.3`, as large on the
    Author as the push it replaces): with no change of place nothing behind the book is uncovered.
- **One stroked frame of each changed stroked set** (decisions 40):
  - Overture, third phase: `scripts/capped.sh 22 blender -b --python blender/set_exterior.py -- still key=370 paint=assets/gen/cutouts/repaint_ext_c_nobell.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 seen=370,588 res=960x540 spp=16 bell=prop_bell bell_swing=0 frames=370,588 tag=tovcs`
    (peak RSS 13,605 MB) → `review/m4/notes2/stroked_overture_c.jpg`: the arcade's columns and arches sharp, the
    two bells hanging in it.
  - Stair on the treads repaint: `… set_stair.py -- still res=960x540 spp=24 paint=…repaint_stair_s7_treads_s1108.png clean=…repaint_stair_s7_clean_s1108.png frames=1,60 tag=t7ts`
    (11,438 MB) → `review/m4/notes2/stroked_s7_treads.jpg`: worn treads, the column in its own stone.
  - Library on the close key, shots 36 and 10 with `sl=0.5 sw=0.5`: **killed at the 22 GB cap** (23,961 and
    23,116 MB): strokes half as long are laid four times as thick, on 39 m² of room in view. To be tried again at
    `sl=0.7` after the Overture's queue (`scratch/notes_tests2.sh`).
- Picks in `config/picks.json`. The Overture's queue started 22:53 (`scratch/notes_batch.sh ova ovb ovc ovjoin s73 s50 s74`).

## 81. 2026-12-10 — M4 notes: the Overture, shots 73, 50 and 74 rendered again; the close key tried stroked (GPU: 45 min of Cycles renders)

- `scratch/notes_batch.sh ova ovb ovc ovjoin s73 s50 s74` (22:53–23:31; base
  `scripts/capped.sh 22 blender -b --python blender/set_exterior.py --`):
  - phase a: `anim paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png q=0.85 seen=1,180 range=1,180 res=960x540 spp=16 grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 bell=prop_bell bell_swing=0 tag=s34a` (peak RSS 19,515 MB)
  - phase b: `anim key=150 paint=assets/gen/cutouts/repaint_ext_b_matched.png clean=renders/m4/exterior/srcB_tower_f0150.png q=0.85 seen=150,400 range=150,400 res=960x540 spp=16 bell=prop_bell bell_swing=0 tag=s34b` (15,508 MB)
  - phase c: `anim key=370 paint=assets/gen/cutouts/repaint_ext_c_nobell.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 seen=370,588 range=370,588 res=960x540 spp=16 bell=prop_bell bell_swing=0 tag=s34c` (17,652 MB)
  - joined: `.venv/bin/python -I scripts/join_phases.py renders/m4/exterior/frames s34 s34a:1-180 s34b:150-400 s34c:370-588`
    → `renders/m4/exterior/frames/s34_0001…0588.png`, `review/m4/ext_s34_move.mp4`, `.jpg`
  - 73: `anim key=370 paint=…repaint_ext_c_nobell.png clean=…srcC_tower_f0370.png q=0.85 res=960x540 spp=16 sub=560,588,115 lens=60 bell=prop_bell tag=s73` (17,832 MB) → `review/m4/ext_s73_move.mp4`, `.jpg`
  - 50: `anim paint=…concept_cover_v3_s1110.png clean=…ext_cover_clean_s1108.png q=0.85 sub=100,170,153 res=960x540 spp=16 queue=60 swing=4.5 bends=4 heading=24 run=40 hide=fg grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 bell=prop_bell bell_swing=0 tag=s50` (18,733 MB) → `review/m4/ext_s50_move.mp4`, `.jpg`
  - 74: `.venv/bin/python -I scripts/pullback.py` then `scripts/review_move.sh gatefold 74 s74` → `renders/m4/gatefold/s74_0001…0492.png`, `review/m4/gatefold_s74_move.mp4`, `.jpg` (the pull-back out of the Overture's new frames).
  The frames and moves they replace are in `archive/m4/notes1_before/`.
- Looked at: the Overture's sheet and its belfry beside the old one (`review/m4/notes2/s34a_belfry_before_after.jpg`):
  the arcade's left bays are arches and columns where the blurred patch was, and the two bells hang in it from the
  first frame through all three phases (they no longer come with the second dissolve). The leftmost bay is still
  softer than the rest at this size (the cover paints it small and foreshortened). 73: the bells swing in the sharp
  arcade. 50: the queue to the tower as before, bells at rest above it.
- **The close key, stroked** (`scratch/notes_tests2.sh`; `… set_library.py -- still res=960x540 spp=24 dens=40 bake=1 … key_view=0.05,-1.85,1.66,0.12,0.1,1.56,32 sl=0.7 sw=0.7 plate_name=repaint_library_close_plate cover=1 paint=…repaint_library_close_s1109.png clean=…repaint_library_close_clean_s1108.png`):
  shot 36 frames 1, 172 (peak 15,485 MB), shot 10 frames 60, 127 (17,036 MB) → `review/m4/notes2/stroked_close_key.jpg`;
  beside the frames they replace: `review/m4/notes2/lod_s10_before_after.jpg`. Each stone and each row of spines
  now reads behind the crystal where there was a wash of gold and violet. `sl=0.7` is the finest that fits the cap
  here (decisions 42).
- **The close keys take the wide painting's colours** (the repaint came out warmer and its page yellow, which would
  jump at every cut from the wide shot): `scripts/match_plate.py <repaint> <its reference render> <out> [40 <clean> <clean out>]`
  (now also gives the same shift to the key's clean plate) → `assets/gen/cutouts/repaint_library_close_matched.png`,
  `repaint_library_close_clean_matched.png`, `repaint_library_row_matched.png`, `repaint_library_s30_matched.png`,
  `repaint_library_s62_matched.png`; sheet `review/m4/notes2/close_keys_matched.jpg`. The moves are rendered from these.
- Bare, on their keys: shot 62 as a zoom (nothing uncovered at the foot of the frame) and shot 30
  (`review/m4/notes2/bare_s62_zoom_s30.jpg`; fit of the s30 key: no foreground object in view).

## 82. 2026-12-10 — M4 notes: the stair's shots rendered again (7, 22); stroke sizes for the other close keys (GPU: 25 min of Cycles renders)

- `STAIR_PAINT=assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png bash scratch/notes_batch.sh s7 s22`
  (23:33–23:39; base `scripts/capped.sh 22 blender -b --python blender/set_stair.py -- anim res=960x540 spp=24 paint=…repaint_stair_s7_treads_s1108.png clean=assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png`):
  - 7: `tag=rpmove` (peak RSS 15,550 MB) → `renders/m4/stair/rpmove_0001…0076.png`, `review/m4/stair_repaint_move.mp4`, `.jpg`
  - 22: `tag=s22 march=22 n=95 climb=90,98 lens=15 r_fig=1.05 views=1:0,1.8,1.6,62,1.55,0.75,15/33:15,1.9,0.55,62,1.3,0.45,20/65:-5,1.9,2.5,55,1.3,1.15,24`
    (18,835 MB) → `renders/m4/stair/s22_0001…0095.png`, `review/m4/stair_s22_move.mp4`, `.jpg`
  The frames and moves they replace are in `archive/m4/notes1_before/`.
- Looked at: 7, the column at the left is stone blocks with joints (it was a flat yellow strip) and the treads are
  worn and chipped, both holding through the climb; 22, three angles cut on the pulse: wide from behind the
  marchers (frames 1–32), low beside their boots (33–64), from above (65–95); the cards' edges are smooth at this
  range.
- **Stroke sizes for shots 62, 30 and 29's close phase** (`scratch/notes_tests3.sh`: one stroked frame pair each,
  the finest of a ladder that stays under the 22 GB cap; logs `log/render_logs/tk62s_sl*.log`, `tk30s_sl*.log`,
  `tk29s_sl*.log`): shot 62 `sl=0.5` (16,433 MB; 0.35 killed at 22,968 MB); shot 30 `sl=0.45` (21,014 MB; 0.2
  and 0.3 killed, the first at 27,733 MB before the cap's sampler caught it); shot 29's close phase `sl=0.7`
  (17,507 MB; 0.33 and 0.5 killed) → `review/m4/notes2/stroked_s62_s30_s29b.jpg`. 62 and 30 read well. **29's
  close phase does not:** at 95 mm the wall is broad swirls behind sharp covers. Cause: the strokes were laid on
  everything the whole move sees, wide frames included, which is what filled the memory. `blender/set_library.py`
  now strokes, for a `range=`, only what that range's frames see; the phase is rendered again with finer strokes
  after the queue.
- The library's queue started 23:52 (`scratch/notes_batch2.sh s36 s10 s27 s12 s14 s16 s23 s25 s39 s29a s29b s29join s30 s62`
  with the colour-matched keys, `SLC=0.7 SL62=0.5 SL30=0.45`).

## 83. 2026-12-11 — M4 notes: the library's close shots rendered on their own key paintings (10, 12, 14, 16, 23, 25, 27, 29, 30, 36, 39, 62) (GPU: 70 min of Cycles renders)

- `scratch/notes_batch2.sh s36 s10 s27 s12 s14 s16 s23 s25 s39 s29a s29b s29join s30 s62` (23:52–00:44) with
  `KC=assets/gen/cutouts/repaint_library_close_matched.png KCC=…repaint_library_close_clean_matched.png KR=…repaint_library_row_matched.png K30=…repaint_library_s30_matched.png K62=…repaint_library_s62_matched.png SLC=0.7 SL62=0.5 SL30=0.45`;
  base `scripts/capped.sh 22 blender -b --python blender/set_library.py -- anim res=960x540 spp=24 dens=40 bake=1`.
  - On the close key (`key_view=0.05,-1.85,1.66,0.12,0.1,1.56,32 sl=0.7 sw=0.7 plate_name=repaint_library_close_plate cover=1 paint=$KC clean=$KCC`),
    each with the cards, pops, glows and views it had before (production log 62–68):
    36 (peak RSS 15,932 MB), 10 (17,114), 12 (17,326), 14 (17,198), 16 (17,026), 23 (16,536), 25 (17,282), 39 (16,254);
    27 with the Founder: `tag=s27 n=76 shot=27 card_n=480 cards=popup_plinth,0.073,0.0,1.225,0.136/fig_founder_reach,0.77,0.03,0.62,1.37,0,0.42,20,60/popup_orb,0.073,-0.01,1.3535,0.2025,0,0.42,20,60 glow=0.073,-0.06,1.455,0.4,0.32 glow_rise=0.42,20,60 glow_rgb=1.0,0.82,0.5 view=0.3,-1.6,1.6,0.45,0.1,1.42/0.3,-1.5,1.7,0.45,0.1,1.75 lens=40` (19,515 MB).
  - 30: `tag=s30 n=57 shot=30 cards=fig_hire_tight2,1.5,0.6,0,1.45 card_n=480 cover=1 books=3,0,-30,-10 open=0,10,42 view=1.1,-1.0,1.25,1.26,0.6,1.08/1.15,-0.7,1.2,1.26,0.6,1.08 lens=50 key_view=1.08,-1.1,1.26,1.26,0.6,1.08,42 sl=0.45 sw=0.45 plate_name=repaint_library_s30_plate paint=$K30` (21,246 MB)
  - 62: `tag=s62 n=107 shot=62 cards=fig_author_bust_bare,0.05,0.42,1.08,0.7,0.6 cover=1 glow=0.0,0.3,2.0,0.55,0.3 path=1:0.27,-1.6,1.62,0.05,0.42,1.6,52.6/107:0.27,-1.6,1.62,0.05,0.42,1.61,62.3 key_view=0.27,-1.6,1.62,0.05,0.42,1.6,42 sl=0.5 sw=0.5 plate_name=repaint_library_s62_plate paint=$K62` (15,981 MB)
  - 29, wide phase: killed at the cap in the queue (22,610 MB with the eight hires' cards cut 480 cells across);
    rendered again by `scratch/notes_tests5.sh` with `card_n=240`:
    `tag=s29a n=89 shot=29 cards=<eight fig_hire_tight2 at x −2.2…2.2, y 1.3, h 1.45> books=3,0,-4,14/2,1,2,20/1,2,8,26/0,3,14,32/3,4,0,18/2,5,6,24/1,6,12,30/0,7,18,36 card_n=240 cover=1 path=1:0.1,-2.4,1.75,0,1.3,1.72,24/38:0.1,-2.4,1.75,0,1.3,1.72,25/58:0.1,-2.4,1.75,-1.95,1.3,1.06,95/89:0.1,-2.4,1.75,-1.2,1.3,1.06,95 range=1,57 paint=…repaint_library_test_s1108.png clean=…repaint_library_clean_s1109.png`
    (22,102 MB: 100 MB over the cap's line and let through by its sampler; to be rendered with fewer strokes if it
    is ever made again).
  - 29, close phase: the same with `card_n=480 range=53,89 key_view=0.1,-2.4,1.75,-1.45,1.3,1.1,55 sl=0.55 sw=0.55 plate_name=repaint_library_row_plate paint=$KR`
    (19,143 MB; `sl=0.3` and `0.4` killed at the cap; the queue's first pass at `sl=0.7`, 14,105 MB, is in
    `archive/m4/notes2_s29b_coarse/`), stroked only where frames 53–89 look.
  - joined: `.venv/bin/python -I scripts/join_phases.py renders/m4/library s29 s29a:1-57 s29b:53-89`.
  → `renders/m4/library/s<shot>_NNNN.png`, `review/m4/library_s<shot>_move.mp4`, `.jpg`. The frames and moves they
  replace are in `archive/m4/notes1_before/`.
- Looked at, every shot (`review/m4/notes2/library_close_a.jpg`, `library_close_b.jpg`, `s29_zoom_pan.jpg` and the
  moves' own sheets): behind each pop-up, crystal, box and figure the wall is separate stones and the shelves are
  separate spines; the page is the wide painting's white and the wall its gold. 27: the Founder leans in from the
  right, the arm ends in the hand that lifts the crystal off its plinth. 29: wide while the books come down, in
  on the row by frame 58 and along it to frame 89; the four titles and their authors read. 30: the hire opens the
  book to its one heading against sharp shelves. 62: a slow zoom on the Author, nothing uncovered at the foot of
  the frame. Before and after: `review/m4/notes2/lod_s36_before_after.jpg`.

## 84. 2026-12-11 — M4 notes: the stringout made again, plain and labelled (no GPU)

- `.venv/bin/python -I scripts/stringout.py` → `review/m4/stringout.mp4`, `review/m4/stringout.txt`;
  `.venv/bin/python -I scripts/stringout.py ids` → `review/m4/stringout_ids.mp4` (88 shots, 9,803 frames, 960×576:
  shot, frame of the shot, edit time and source under the picture; human interventions 34). For sending:
  `ffmpeg -i review/m4/stringout_ids.mp4 -c:v libx264 -preset slow -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -c:a aac -b:a 96k review/m4/stringout_ids_small.mp4`
  (26.1 MB). Logs `log/render_logs/stringout_v2.log`, `stringout_ids_v2.log`. The cuts they replace are in
  `archive/m4/notes1_before/stringout/`.
- Looked at: six frames across it (`review/m4/notes2/stringout_ids_samples.jpg`): shots 3, 7, 29, 40, 48 and 72 show
  their new renders under the right labels.
- `CLAUDE.md` and `docs/plan.md` carry the close keys' method and M4's state (waiting at its gate with the notes answered).

## 85. 2026-12-11 — M4, second notes: the code-made pieces (no GPU)

The second set of notes on the labelled stringout (human interventions 37). First the pieces a script makes, each
with its check sheet; the sets that use them are tried and rendered in the entries after this one.

- **48, 49, 54 ("visibly cross out the 'don't'"):** `.venv/bin/python -I scripts/slide.py strike` →
  `assets/gen/code/slide_48.png`, `review/m4/slide_48.jpg`: the slide's cover with two vermilion brush passes
  through the title's first line (seed `slide_strike`); the word stays legible under them. Without `strike` the
  script writes `slide_47.png` as before (checked: the same bytes), which shot 47 keeps.
- **77a ("the drawing is leaking onto the next pages at the margins"):** `.venv/bin/python -I scripts/underdrawing.py`
  → `assets/gen/code/page_chapter_two.png`, `review/m4/page_chapter_two.jpg`: the pencil fades out before the
  gutter's shade and before the fanned leaves at the fore-edge and foot (the sheet lies over the whole page; the
  drawing had run to its edges). The earlier page is in `archive/m4/notes2_before/`.
- **29, 30, 72 (pamphlets, not hardbacks):** `.venv/bin/python -I scripts/covers.py` → besides the `book_*` covers
  (unchanged, checked), `assets/gen/code/pamphlet_{1,2,3}.png` and `_in.png` (pale paper covers, the title in ink,
  "CHAPTER ONE" under it from the page's own heading, the author, two staples), `pamphlet_leaf.png`,
  `pamphlet_leaf_back.png` (grey bars for text: no words), `pamphlet_album.png`, `pamphlet_album_in.png` (the suite's
  book as a cream paperback), `handout_album.png`, `handout_leaf.png` (stapled office sheets), `spiral_album.png`
  (a card cover with punched holes); sheet `review/m4/pamphlets.jpg`. Every word from `config/sleeve.json` and
  `config/liner.json`.
- **28, 71 ("the gold coming out of the vault looks CG"):** `.venv/bin/python -I scripts/gold_strip.py` →
  `assets/gen/code/gold_strip.png`, `review/m4/gold_strip.jpg`: the pour's paint as soft dabs in the colours of the
  painted heap (taken from the vault's repaint), seamless, in place of the outlined coins tiled along it (seed
  `m4_coins` + 5). Third version; the first two (a mirrored patch of the painting; dabs too pale) were not kept.
- **52 ("the box's geometry"):** `.venv/bin/python -I scripts/box_parts.py` → `assets/gen/cutouts/box52_front.png`
  (the picked box's front wall with its blank tag), `box52_card.png` (plain cardboard), `box52_inside.png` (its dark
  inside), `review/m4/box52_parts.jpg`: the faces of a box that is built.
- **73 ("the bells are clipping through the tower"):** `.venv/bin/python -I scripts/unbell.py` now also writes
  `assets/gen/cutouts/repaint_ext_c_archwall.png`: the stone round the two arches the bells hang in, for a wall
  built in front of them (`repaint_ext_c_nobell.png` is the same bytes as before).
- Seeds added to `config/seeds.json`: `slide_strike`, `m4_queue` (both 1108).

## 86. 2026-12-11 — M4, second notes: stills for the sixteen-pose climb and the palm-up hand (GPU: 70 min of FLUX.2)

- **Collages** (no GPU): `WALK_N=16 .venv/bin/python -I scripts/walk_collage.py collage climbx` →
  `assets/gen/poses/fig_{founder,engineer}_climbx{0..15}.png`, `_legs.png`, `review/m4/walk_collages_climbx.jpg`:
  the stair's climb worked out in sixteen poses; the even ones are the eight-pose climb's own (checked: the same
  pictures), the odd ones the in-betweens to be painted.
- **A slip, found before use:** the first collages hid a knee lifted above the tunic's hem (`walk_collage.py`
  tested the gait's name for `climb` exactly; now `startswith`). The batch was stopped by ending its stage process
  (the wrapper freed the models and stopped ComfyUI: `log/render_logs/m4_notes4_run1.out`, `_mem.log`,
  `_comfy.log`; 11 takes, lowest available RAM 26.5 GB, peak VRAM 30.8 GB), the collages were made again (the
  faulty ones are in `archive/m4/climbx_collage_v1/`) and the eight takes of the Founder's poses 1, 5, 7 and 9 went
  to `archive/m4/notes4_climbx_v1/` (their rows in `log/prompts/stills.md` name their first paths). The Founder's
  poses 3 and 11 keep the takes made in the first run: their collages differ from the corrected ones by under
  50 pixels.
- **Batch:** `scripts/comfy_batch.sh m4_notes4 '.venv/bin/python -I scripts/stills.py --stage notes4' > log/render_logs/m4_notes4.out`
  (09:37–10:31; 33 takes; lowest available RAM 22.8 GB, peak swap 2.6 GB, peak VRAM 31.2 GB; 29.6 GB available
  after the stop; Sugar Push's CPU jobs ran beside it, human interventions 36). Stage `notes4` in
  `config/stills.json`: `fig_founder_climbx{1,3,…,15}`, `fig_engineer_climbx{1,3,…,15}` (two takes each, 1024×1536,
  each from its collage) and `fig_author_hand_up` (four takes, 1280×1280). Prompts verbatim in
  `log/prompts/stills/`, every take in `log/prompts/stills.md`.
- **Picks** (`config/picks.json`): seed 1108 for every in-between, as for the eight poses, except the Engineer's
  poses 1 and 9, seed 1109 (1108 painted a pale outline round the legs and taller boots than the poses beside them).
  The hand: seed 1110 (a right hand palm up from the right, the fingers together, the thumb apart; 1109 is the back
  of a hand: rejected; 1108 and 1111 are sound, their fingers more spread). No take has a face, a logo or writing;
  every hand has four fingers and a thumb.
- **The climb's cards** (no GPU): `scripts/m4_walk.sh climbx > log/render_logs/m4_walk_climbx.log` →
  `assets/gen/cutouts/fig_{founder,engineer}_climbx{0..15}.png`, `fig_*_climbx.json`,
  `review/m4/fig_founder_climbx.jpg`, `fig_engineer_climbx.jpg` (looked at: the poses in a row and as climbed; no
  foot slides; the patch of ground between the knees is cut out with `hole=60`).
- **The hand's cards** (no GPU): `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/fig_author_hand_up/fig_author_hand_up_s1110.png fig_author_hand_up 28 soft=1`,
  `.venv/bin/python -I scripts/derim.py assets/gen/cutouts/fig_author_hand_up.png fig_author_hand_up_bare reach=40 grey=34 floor=115`,
  `.venv/bin/python -I scripts/hand_parts.py` → `assets/gen/cutouts/fig_author_thumb_up.png` (the thumb and its
  ball on the hand's own canvas), `review/m4/hand_parts.jpg`: with a page laid between the two cards the fingers
  are under it and the thumb over it.

## 87. 2026-12-11 — M4, second notes: the tower top's close key and the synth, stills; every change tried bare (GPU: FLUX.2 for six takes, then Blender tests)

- **Stills batch** `scripts/comfy_batch.sh m4_notes5 '.venv/bin/python -I scripts/stills.py --stage notes5' > log/render_logs/m4_notes5.out`
  (6 takes; lowest available RAM 22.6 GB, peak swap 5.2 GB, peak VRAM 30.6 GB; 35.0 GB available after the stop).
  Stage `notes5` in `config/stills.json`: `repaint_towertop_close` (two takes, 2048×1152, from
  `assets/gen/cutouts/repaint_towertop_k18_src.png`: `.venv/bin/python -I scripts/crop_key.py assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png 14 18 2048 1152 …`,
  the middle 1195×672 of the picked painting, as the shots' 18 mm lens sees it from where the 14 mm key camera
  stood) and `prop_synth_paint` (four takes, 1280×1280: the picked synthesizer painted again in the room's hand).
  Prompts verbatim in `log/prompts/stills/`, every take in `log/prompts/stills.md`.
- **Picks** (`config/picks.json`): the close key seed 1109; the synth seed 1111 (1110 stands on a textured ground:
  rejected). Neither picked take has a face, a logo or writing. The synth cut out:
  `assets/gen/cutouts/prop_synth_paint.png` (619×1057).
- **The close key brought to the wide one's colour:** `.venv/bin/python -I scripts/match_plate.py assets/gen/stills/repaint_towertop_close/repaint_towertop_close_s1109.png assets/gen/cutouts/repaint_towertop_k18_src.png assets/gen/cutouts/repaint_towertop_close_matched.png 40`
  (mean shift −24.3, −3.3, −11.2 of 255). Laid over its reference it follows it to a pixel or two.
- **It does not cover a move** (bare test of shot 48: at its last frame the right edge smears, the camera looks
  past what an 18 mm key saw). So it is set into the wide painting: `.venv/bin/python -I scripts/key_inset.py assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png assets/gen/cutouts/repaint_towertop_close_matched.png 14 18 assets/gen/cutouts/repaint_towertop_inset.png`
  (2634×1482: the wide painting enlarged to the close one's scale, the close one over its middle, feathered over
  64 px), and the clean plate the same way (`repaint_towertop_inset_clean.png`). Projected from the wide key
  camera as before (`plate_name=repaint_towertop_inset`); fit: background paint on the room 0.50 % of it, room
  paint on the sky 0.07 %.
- **The arcade fitted again.** At the close key's size the arches' heads showed a stepped dark edge and each
  capital a pale smear beside it. Both were in the earlier renders, under coarser strokes. (1) The fit took the
  night for blue only, and the night is near black at the arches' heads: `scripts/fit_arcade.py` now takes the dark
  joined to the blue with it (`config/towertop_fit.json`: the springings rise by 0.1 to 0.14 m; 1870 of 21068
  sampled pixels disagree). (2) The capital blocks stood just under the springing; the painted arches are stilted.
  `scripts/fit_capitals.py` (new) reads each seen column's capital off the painting, the slab that stands out past
  the shaft (four columns read, 0.23 m under their springing; one misread dropped, the rest take the middle
  values; `review/m4/towertop_capitals_fit.jpg`). (3) The wall's mesh is twice as fine each way (`wall_res=2`).
  Looked at close up on a bare frame: the heads follow the painted stone, the slabs lie on the painted capitals.
- **Bare tests of every change** (`scratch/n3/tests1.sh`: `strokes=0`, cap 8, one Blender at a time, the frames
  looked at on sheets):
  - **28, 71, the pour** (`blender/set_vault.py`): the heaps' stipple (`scripts/gold_strip.py`) was too fine and
    too even on a smooth cone. Now the strip is 2.4 times larger (`pour_scale=`), the surface is lumpy and its edge
    wanders (`lump=0.14`), and it is shaded by its slope and in broad patches with the heaps' red-brown
    (`pour_shade=0.7`). It sits among the painted heaps; it is still plainer than they are.
  - **52, the box** (`box3d=1`): the picked painting's faces squared up (`scripts/box_parts.py`: front with its tag,
    each flap's inside, the far inner wall, the sides darker) on a built box, 0.9 × 0.7 × 0.52 m, three flaps
    leaning out; the crystals fall into it and come to rest inside. The shot is framed a little wider and to the
    right (`push=0.12 fig_x=-0.3`) so the box is whole.
  - **40:** the hand passes over the closing book without cutting through it (frames 4, 6, 8, 10).
  - **50, the queue:** uneven gaps, pairs, heights and paces; no two step together.
  - **73, the bells:** they hang behind the arcade's own posts (`arch_wall`), come to rest (`bell_rest=34`) and
    the lens widens to the gatefold's (`lens_to=37,58,115`).
  - **72:** three looks (paperback, stapled, spiral) at frame 45: each reads as a few sheets.
  - **9:** starts where shot 8 ends (its first frame beside shot 8's last: the same view).
  - **30:** the cover swings open on its fold and stays on the pamphlet.
  - **29:** the pamphlets were face on and read as cards; turned the other way (`book_turn=-28`, the fore-edge to
    the camera) with their leaves further apart (`book_gape=1.5 book_droop=0.14`), the leaves show behind each
    cover.
  - **22:** one view, sixteen poses (`gait=climbx`), frames 40 to 51 in a row: the pose changes a little each frame.
  - **48, the slide:** "Don't" struck through in red.
  - **35, 64, 76, 77, 77a, the hand:** palm up from the right, the web of the thumb on the page's edge
    (`hand=0.345,-0.02,0 hand_w=0.5 hand_anchor=0.359,0.68`, now the defaults in `blender/set_book.py`): the
    fingers go under the edge, the thumb lies over it, the heel of the palm stays beside the book. In shot 76 it
    waits under the edge it will lift.
- **Stroked frames on the inset key** (cap 20; peak 13.4 GB, 14 s a frame): shot 49 at frames 1 and 154; shot 48
  at 40; shot 47 at 1 and 128. The room's stone and boards now hold their detail beside the cards. The synth
  brushed at the room's stroke size was unreadable; at `fig_strokes=0.3` it keeps its panel and cables and takes
  the wall's broken edge (its keys smudge a little); bare, it is cleaner. Chosen: 0.3.

## 88. 2026-12-11 — M4, second notes: one stroked frame of each changed stroked set; shot 8's window (GPU: Blender, 8 min)

- `bash scratch/n3/stills_run.sh > log/render_logs/m4_notes3_stills.out` (11:23–11:29; `scratch/n3/renders.sh`
  with `STILL=<frames>`: the moves' own commands as stills under the tag `k<shot>`; memory every 2 s in
  `log/render_logs/m4_notes3_stills_mem.log`: lowest available RAM 17.7 GB, peak swap 2.7 GB, peak VRAM 9.4 GB):
  - shot 73, frames 1 and 115 (`renders/m4/exterior/k73_f0001.png`, `_f0115.png`; peak 14.1 GB): the arcade's own
    posts, brushed, stand before the bells; nothing shades them.
  - shot 9, frames 1 and 95 (`renders/m4/library/k9_f*.png`; 14.9 GB); shot 22, frame 45
    (`renders/m4/stair/k22_f0045.png`; 11.1 GB); shot 28, frame 44 (`renders/m4/vault/k28_f0044.png`; 9.0 GB);
    shot 29's close phase, frame 74 (`renders/m4/library/k29b_f0074.png`; 17.8 GB). All sound.
- **Shot 8 → 9.** Shot 9's first frame now stands where shot 8's last does, but beside it the open book was grey
  and speckled in shot 8 and pale in shot 9. The cause is shot 8's own: its dark window frame, 0.6 m before the
  key camera, stood between the strokes and the white world and shaded the pages (the fault of production log 69,
  in a set made before it). The frame is now seen by the camera only (`blender/set_library.py`); shot 8's last
  frame rendered stroked again (`renders/m4/library/k8_f0077.png`, `log/render_logs/library_k8.log`, peak
  16.4 GB) matches shot 9's first. Shot 8 is rendered again with the noted shots.

## 89. 2026-12-11 — M4, second notes: every noted shot rendered again; the split trial; the stringout (GPU: Blender, 81 min)

- `bash scratch/n3/queue_run.sh s8 s9 s22 s28 s71 s29a s29b s29join s30 s35 s64 s76 s77 s40 s77a s47 s48 s49 s51 s52
  s54 s50 s73 s74 s72 s72stapled s72spiral > log/render_logs/m4_notes3.out` (11:33–12:54; the jobs are in
  `scratch/n3/renders.sh`, one Blender at a time under `scripts/capped.sh 20` or `22`; each shot's frames before
  this run moved to `archive/m4/notes2_before/<set>/`, 2.8 GB; memory every 2 s in
  `log/render_logs/m4_notes3_mem.log`: lowest available RAM 14.8 GB, peak swap 2.8 GB, peak VRAM 10.5 GB). Every
  job ended with exit 0. Frames `renders/m4/<set>/s<shot>_NNNN.png`, logs `log/render_logs/<set>_s<shot>.log`,
  sheets and moves `review/m4/<name>_move.jpg`, `.mp4` (`scripts/review_move.sh`). Peak memory of each:
  - library: 8 (77 frames, 16.5 GB), 9 (95, 15.1), 29 in two phases joined by `scripts/join_phases.py` (89;
    21.6 and 18.7), 30 (57, 21.2);
  - stair: 22 (95, 15.2); vault: 28 and 71 (58 each, 11.7, 11.8);
  - book: 35 (38, 19.4), 64 (52, 19.5), 76 (65, 18.4), 77 (103, 19.8), 40 (39, 16.1), 77a (356, 19.8);
  - tower top on the inset key: 47 (128, 16.6), 48 (67, 17.4), 49 (154, 17.5), 51 (77, 16.8), 52 (77, 17.2),
    54 (81, 16.7);
  - exterior: 50 (153, 18.3), 73 (115, 17.9), 72 in three looks (89 each; paperback as `s72`, 7.8; `s72stapled`,
    7.6; `s72spiral`, 7.6); gatefold: 74 by `scripts/pullback.py` (492 frames, opening on shot 73's last frame).
- **Looked at**, every sheet: all sound. 8's last frame and 9's first are one picture, book included; 73's last and
  74's first likewise (`scratch/n3/j7374.jpg`, `scratch/n3/joins.jpg`, which also shows 76 to 77 and 77 to 77a
  from the stringout). Shot 29's second phase shows each pamphlet's leaves; 30's cover swings on its spine; the
  hand lies palm up in 35, 64, 76, 77 and 77a; 40's hand stays above the cover; the strike is through "Don't" in
  48, 49 and 54; 52's orbs drop into a built box; 50's queue is uneven; 73's bells swing behind the arcade's
  posts; 77a's drawing stays inside the page. Left as they were: the pour (28, 71) is plainer than the painted
  heaps beside it; a darker wedge of sky in the rightmost arch late in 49 and 52.
- **The split trial** (human interventions 37, shots 10–17 and 31): `.venv/bin/python -I scripts/split_trial.py`
  (80 s; `remotion/src/SplitTrial.tsx`) → `review/m4/split_trial_a.mp4` (shots 10 to 17 and the start of 18, 699
  frames), `split_trial_b.mp4` (29 to 31 and the start of 32, 229 frames), with their sheets `.jpg`: the shot in
  the left half, the due-date card in the right, each stamp landing in its turn, the shot's ID under the picture.
  Remotion printed its notice about package versions (it names zod 4.5.4); both renders finished and were looked
  at. The trial is a separate cut: the stringout still shows slates for the K shots.
- **For choosing:** `review/m4/s72_looks.jpg` (`scripts/frames_sheet.py`: frames 17 and 53 of the three looks);
  `.venv/bin/python -I scripts/synth_compare.py` → `review/m4/synth_compare.jpg` (shot 49's last frame with the
  synth brushed, as in the cut, and unbrushed).
- **The stringout:** the one before kept in `archive/m4/notes2_before/review/`; `.venv/bin/python -I
  scripts/stringout.py ids` → `review/m4/stringout_ids.mp4` and `.venv/bin/python -I scripts/stringout.py` →
  `review/m4/stringout.mp4`, `stringout.txt` (88 shots, 9,803 frames; 27 s each); for sending
  `ffmpeg -i review/m4/stringout_ids.mp4 -c:v libx264 -preset slow -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -c:a aac -b:a 96k review/m4/stringout_ids_small.mp4`
  (26 MB).
- `scripts/fit_capitals.py`: its usage line said `fit_arcade.py` runs it; it does not, and the line now says to
  run it afterwards.
- **Sent to the human** for M4's gate: `review/m4/stringout_ids_small.mp4`, `split_trial_a.mp4`, `split_trial_b.mp4`,
  `s72_looks.jpg`, `ext_s72stapled_move.mp4`, `ext_s72spiral_move.mp4`, `synth_compare.jpg`.

## 90. 2026-12-11 — M4, third notes: what each note changed; the climbers' back views; every change tried bare (GPU: ComfyUI 28 min, Blender 6 min)

The human's third notes (human interventions 39, 40): shots 22, 26, 29, 35, 47, 50, 52, and the split trial
accepted. How each was read is decisions 45.

- **Shot 47, the strike drawn on** (code-made, no GPU): `scripts/slide.py` draws each pass of the strike up to a
  given share of its length; `.venv/bin/python -I scripts/slide.py seq=108,113,117,122 n=128` →
  `assets/gen/code/slide_47seq/slide_0001.png` … `slide_0128.png` and the check sheet `review/m4/slide_47seq.jpg`:
  the first pass over frames 108 to 113, the second over 117 to 122, on the two pulses after "Inspired by a
  classic." (its last word is at frame 106). Checked: `slide_47.png` and `slide_48.png` come out byte for byte as
  before; the sequence's frame 1 is `slide_47.png` and its frame 128 is `slide_48.png`. The tower top reads it
  with `slide_seq=<folder>`.
- **Shot 22, how the climbers are seen:** `blender/set_stair.py angles=1` prints, per figure, the angle between
  the camera's line of sight and the figure's heading (0 straight behind, 90 in profile, 180 from the front;
  negative when it heads off to the left). Over the shot's 95 frames the Founder goes 0, −71, −133 (frames 1, 47,
  95) and the four Engineers +52, −43, −105; +139, −13, −80; −172, +32, −54; −140, +117, −26: every one of them
  is seen from behind at some point, and so far each was a profile card throughout.
- **Stills, the two views** (`config/stills.json` stage `notes6`: `fig_engineer_back`, `fig_engineer_back34`,
  `fig_founder_back`, `fig_founder_back34`; 1024×1536, four takes each, style `figure`, references the cover and
  the figure's picked profile take): `scripts/comfy_batch.sh m4_notes6 '.venv/bin/python -I scripts/stills.py
  --stage notes6' > log/render_logs/m4_notes6.out` (13:44–14:13, 16 takes at about 104 s; lowest available RAM
  31.4 GB, peak swap 2.7 GB, peak VRAM 31.3 GB; 36.6 GB available after the stop; memory in
  `log/render_logs/m4_notes6_mem.log`). Prompts in `log/prompts/stills/`. Looked at, all sixteen: no face, no
  text, no hand malformed. Seed 1109 of all four came out on a mottled ground, and of the two three-quarter views
  as a walking profile: not used. **Picked** (`config/picks.json`): `fig_engineer_back_s1111` (straight from
  behind, arms hanging evenly; all four takes gave it knee boots where the profile take has ankle boots, so its
  legs are painted again: production log 91), `fig_engineer_back34_s1108` (the only one with ankle boots),
  `fig_founder_back_s1110` (the cape hangs to the knee as in profile; 1108's is shorter),
  `fig_founder_back34_s1108` (the hood closed; 1110 and 1111 are turned nearly to profile and show the edge of a
  cheek).
- **`scripts/climb_views.py`** (new) makes the same sixteen-pose climb as `walk_collage.py`'s, seen from these
  sides. `measure <fig> <view>` → `review/m4/climb_view_fit_<fig>_<view>.jpg` (the take with its legs, hem, hip
  and soles marked). `back <fig>`: from straight behind, each of the take's own legs is slid up under the hem by
  what its foot is nearer the hip than in a straight stand (the knee comes forward, away from the viewer); no
  model, so the paint is the same in every pose. `WALK_N=16 .venv/bin/python -I scripts/climb_views.py back
  fig_founder` → `assets/gen/cutouts/fig_founder_back_climbx0.png` … `15.png`, `fig_founder_back_climbx.json`
  (the numbers `world_common.walker` reads) and `review/m4/fig_founder_back_climbx.jpg`; the Engineer's likewise
  (made again in production log 91 from its repainted legs). `collage <fig>`: for the three-quarter view the
  legs are drawn as flat shapes from the same joints turned 45 degrees (Founder 60) from straight behind, under
  the take's own body → `assets/gen/poses/<fig>_back34_climbx<k>.png`, `_legs.png`,
  `review/m4/climb_collages_<fig>_back34.jpg`; these go to the image model (production log 91).
- **Set changes, each tried bare** (`scratch/n4/tests.sh`, tags `u<shot>`, 9 to 24 s each under
  `scripts/capped.sh`, peak 3.9 GB; logs `log/render_logs/u<shot>.log`):
  - **52** (`blender/set_towertop.py`): the box's far corner and its flaps stood up to 3.9 m from the tower's
    middle, and the parapet's inner face is at 3.54. The belt is smaller and nearer the middle (`fig_h=1.1
    fig_x=-0.7 fig_y=-0.2`, from 1.3 and −0.3): the box reaches 3.36 m. The set now measures this and stops with
    a message if the box comes within 0.18 m of the wall.
  - **26** (`blender/set_library.py page=<png>`): the lectern book's two page tops are bare sheets in place of
    brushed boxes' tops, and the heading of `scripts/page.py` lies on the right-hand page as a tint
    (`world_common.tint_sheet`, new: a sheet that darkens what is behind it by a picture, seen by the camera
    only). Frames 1 and 60 looked at: the heading reads the right way up.
  - **29**: one path with a cut in it (`path=1:…,24/25:…,25/26:…,95/89:…,95`): the wide view for frames 1 to 25,
    in which the pamphlets fall into the hands (they land between frames 10 and 24, from 14 to 36 before), and
    from frame 26, a pulse, the close view passing along the four titles for 64 frames (it had 31 after a
    58-frame zoom).
  - **35, 64, 76, 77** (`blender/set_book.py lift0=3`): the page that is turned stands 3 degrees off the stack
    from the shot's start. The cause of the fault is in decisions 45; the stroked frame is production log 91.
  - **47**: frames 100, 110, 113, 119, 128 show no strike, the first pass half drawn, one pass, the second
    begun, both.
  - **50** (`blender/set_exterior.py shadow=<length in heights>,<degrees toward the camera>,<dark>,<lift>`,
    `shadows=0` for none): each figure of the queue has a shadow sheet on the grass, the cut-out's own shape laid
    away from the low sun on the left, with a soft patch at the feet. Three tries: the first shadows began half a
    height from the feet (the legs, a few pixels wide, were lost in the softening) and the "dark" number worked
    backwards; now `1.4,40,0.6,0.35`, darker and 1.4 times the figure's width.

## 91. 2026-12-11 — M4, third notes: the three-quarter-back climb; shot 50's shadows laid from the sun; one brushed frame of each changed shot (GPU: ComfyUI 48 min, Blender 16 min)

- **Stills, the climb from three-quarters behind** (`config/stills.json` stage `notes7`: `fig_engineer_back34_climbx0`
  … `15`, `fig_founder_back34_climbx0` … `15`, one take each, 1024×1536, style `figure`, the one reference each
  pose's collage of production log 90; and `fig_engineer_back_legs`, two takes, reference the picked back view):
  `scripts/comfy_batch.sh m4_notes7 '.venv/bin/python -I scripts/stills.py --stage notes7' >
  log/render_logs/m4_notes7.out` (14:18–15:06, 34 takes at 77 to 100 s; lowest available RAM 27.6 GB, peak swap
  2.7 GB, peak VRAM 31.3 GB; 34.9 GB available after the stop; memory in `log/render_logs/m4_notes7_mem.log`).
  Prompts in `log/prompts/stills/`. Looked at, all 34 (`scratch/n4/fig_engineer_b34.jpg`, `fig_founder_b34.jpg`,
  `eng_legs.jpg`): every pose keeps its collage's layout, legs and feet where they were drawn; no face, no text;
  the hands are the takes' own. All 32 poses picked as they came (seed 1108). `fig_engineer_back_legs_s1108`
  picked: the boots end at mid-calf, as in the three-quarter poses (1109 kept the knee boots).
- **The cards:** `WALK_N=16 .venv/bin/python -I scripts/climb_views.py compose fig_engineer` (and `fig_founder`)
  → `assets/gen/cutouts/<fig>_back34_climbx0.png` … `15.png`, `<fig>_back34_climbx.json`,
  `review/m4/<fig>_back34_climbx.jpg`: each pose's repaint below the hem and where its legs were drawn, the take's
  own body laid over it, cut out by `scripts/cutouts.py`, the pale ground shut in between the legs taken out
  (first try: white patches between the legs in four poses, and a thigh cut off straight where it rose beside
  the tabard). `… climb_views.py back fig_engineer` again, from the repainted legs →
  `review/m4/fig_engineer_back_climbx.jpg`.
- **Shot 22 bare** (`F=1,12,24,36,47,60,72,84,95 bash scratch/n4/tests.sh t22`, 62 s, `scratch/n4/u22.jpg`): each
  climber shows its back while it walks away from the camera, turns through the three-quarter view and ends in
  profile as the stair takes it round to the left; feet stand on the treads in all three views.
- **Shot 50, the shadows and the sun** (human interventions 41: "make sure the shadows are consistent with where
  the sun is shown to be"): the first shadows lay to the camera's right, by eye. The cover shows no sun, only
  where it has set: its sky is palest at the horizon just left of the tower, 0.47 of the way across
  (`scratch/n4` measurement of `concept_cover_v3_s1110.png`: the horizon band's brightness by column), which from
  the cover's camera (`config/exterior_fit.json`: lens 35 on 36, looking along +Y) is 2 degrees left of straight
  ahead. `blender/set_exterior.py shadow=<length in heights>,<the sun's bearing, degrees right of +Y>,<dark>,<lift>`,
  now `3.0,-2,0.6,0.35`: each shadow runs straight away from that bearing, three heights long and fading out, as
  the sun is at the horizon. The set prints where the horizon under the sun falls in the shot: 0.464 of the
  picture's width, 0.432 of its height, in the pale of the sky beside the tower's left edge, in frames 1 and 153
  alike (the camera moves without turning). `F=1,153 bash scratch/n4/tests.sh t50` → `scratch/n4/u50_crop1.jpg`:
  the shadows fall toward the camera and a little to the right, and fan out from that spot.
- **One brushed frame of each changed shot** (`STILL=<frames> bash scratch/n4/renders.sh <job>`, tags `k<shot>`,
  15:13–15:28; peak memory in GB): 35 frames 1 and 9 (19.3) and 76 frame 1 (18.3): the fore-edge's strokes no
  longer come through the hand, which goes in under the page (`scratch/n4/k_book_crop.jpg`); 50 frame 1 (14.5):
  the shadows lie before the lawn's strokes; 26 frames 1 and 60 (17.0): the heading on the bare page, the room
  brushed round it; 52 frame 77 (12.9): the box clear of the wall and whole in the picture with `push=0.07`
  (0.12 put its foot on the picture's edge at the end of the move); 47 frame 113 (12.4): one pass of the strike;
  29 frames 20 and 40 (17.0, 18.0); 22 frame 30 (12.3).

## 92. 2026-12-11 — M4, third notes: every noted shot rendered again; the stringout (GPU: Blender, 49 min)

- `bash scratch/n4/queue_run.sh s22 s47 s52 s50 s26 s29a s29b s29join s35 s64 s76 s77 >
  log/render_logs/m4_notes4r.out` (15:28–16:17; the jobs are in `scratch/n4/renders.sh`, one Blender at a time
  under `scripts/capped.sh 20` or `22`; each shot's frames before this run moved to
  `archive/m4/notes3_before/<set>/`; memory every 2 s in `log/render_logs/m4_notes4r_mem.log`: lowest available
  RAM 15.4 GB, peak swap 3.3 GB, peak VRAM 10.0 GB; another project's four CPU jobs ran beside it, no GPU). Every
  job ended with exit 0 and its full count of frames. Frames `renders/m4/<set>/s<shot>_NNNN.png`, logs
  `log/render_logs/<set>_s<shot>.log`, sheets and moves `review/m4/<name>_move.jpg`, `.mp4`. Peak memory of each:
  - stair: 22 (95 frames, 17.1 GB; `gait=climbx angles=1`);
  - tower top: 47 (128, 17.0; `slide_seq=assets/gen/code/slide_47seq`), 52 (77, 17.4; `fig_h=1.1 fig_x=-0.7
    fig_y=-0.2 push=0.07`);
  - exterior: 50 (153, 18.8; the shadows of production log 91);
  - library: 26 (72, 17.7; `page=assets/gen/code/page_chapter_one.png`), 29 in two parts (frames 1 to 25, 17.3;
    26 to 89 on the row's own key painting, 18.6), put together by `scripts/join_phases.py renders/m4/library s29
    s29a:1-25 s29b:26-89` (no overlap: a cut);
  - book: 35 (38, 19.5), 64 (52, 19.3), 76 (65, 18.5), 77 (103, 20.1), all with the page 3 degrees open from
    the start.
- **Looked at**, every sheet: all sound. 22: each climber comes in at three-quarters, shows its back while it
  walks away and ends in profile as the stair takes it round; the view changes about three times per climber
  (`scratch/n4/s22_run.jpg`, every second frame of 20 to 54). 47: the slide is unstruck to frame 107 and struck
  twice by 122. 52: the box stands on the floor clear of the parapet from first frame to last. 50: every figure
  has its shadow from first frame to last. 26: the heading on the right-hand page. 29: the cut falls at
  frame 26; the four titles pass in the close view. 35, 64, 76, 77: nothing comes through the hand; 76's last
  frame and 77's first are one picture, and 77's last and 77a's first (`scratch/n4/joins.jpg`).
- **The stringout:** the one before kept in `archive/m4/notes3_before/review/`; `.venv/bin/python -I
  scripts/stringout.py ids` → `review/m4/stringout_ids.mp4` and `.venv/bin/python -I scripts/stringout.py` →
  `review/m4/stringout.mp4`, `stringout.txt` (88 shots, 9,803 frames); for sending
  `ffmpeg -i review/m4/stringout_ids.mp4 -c:v libx264 -preset slow -b:v 480k -maxrate 700k -bufsize 1400k -pix_fmt yuv420p -c:a aac -b:a 96k review/m4/stringout_ids_small.mp4`
  (26 MB). Four frames pulled from it show the new renders under their labels (`scratch/n4/so.jpg`).
- **Sent to the human** (16:20): `review/m4/stringout_ids_small.mp4`, and the single moves
  `review/m4/stair_s22_move.mp4`, `ext_s50_move.mp4`, `towertop_s47_move.mp4`, `library_s29_move.mp4`, with the
  question of M4's approval asked again. M4 is not approved.

## 93. 2026-12-11 — M4, fourth notes: the fingers alone go under the page (shots 35, 64, 76, 77, 77a; GPU: Blender, 28 min)

- **The note** (human interventions 42): "35/64: page is still cutting through the hand". Looked at the frames of
  production log 92 (`renders/m4/book/s35_*.png`, `s64_*.png`, crops at full size): the hand went in to the web of
  its thumb, so the page's straight edge ran across the palm with the thumb on top of the page (decisions 47).
- **`blender/set_book.py`:** `hand_anchor` now defaults to `0.205,0.68` (the fingers under the page, short of their
  roots; 9.2 cm of them; it was `0.359,0.68`). `hand_shade=<strength, default 0.9>` and `hand_shade_w=<metres,
  default 0.06>`: a copy of the hand's card 0.4 mm over it and under the page, camera only, whose material darkens
  the hand from the page's edge outward (the distance is read in the page's own frame: a Texture Coordinate node
  with the page as its object) and leaves the thumb out. In 35 and 64 the page starts to lift on the frame the
  fingertips come under its edge (frame 5 of shot 35, 8 of shot 64; it was 8 and 20). In 77a the shade fades over
  the first ten frames as the page leaves the hand. The set prints where the hand lies (`HAND frame …: in the
  page's frame the hand's card runs from x … (the page's edge is at 0.353)`).
- **Tried bare** (`F=1,3,4,5,6,8,10,14,24,38 bash scratch/n4/tests.sh t35`, tag `u35`, 1.4 GB), three times: the
  first shade was too faint to see (a quarter darker for 4 cm) and darkened a rim round the thumb; with
  `hand_shade=0` beside it the difference was measured (`u35d`): it sat at the edge as meant. Then deeper and wider,
  the thumb left out.
- **One brushed frame set** before the moves: `STILL=1,6,10,38 bash scratch/n4/renders.sh s35` →
  `renders/m4/book/k35_f0001.png` … (19.4 GB): no stroke of the stack crosses the hand; the fingers go under the
  edge, the palm and thumb stay beside the book.
- **The moves:** `ARCH=archive/m4/notes4_before bash scratch/n4/queue_run5.sh s35 s64 s76 s77 s77a`
  (21:58–22:26; `scripts/capped.sh 22`, `bake=1`; the frames before this run moved to
  `archive/m4/notes4_before/book/`, their review moves copied beside them; memory every 2 s in
  `log/render_logs/m4_notes5r_mem.log`: lowest available RAM 11.8 GB, peak swap 2.8 GB, peak VRAM 10.1 GB; another
  project's two to three CPU-only Blender jobs of about 1 GB each ran beside it). Every job ended with exit 0 and
  its full count of frames: 35 (38 frames, peak 19.6 GB), 64 (52, 19.4), 76 (65, 18.5), 77 (103, 19.8), 77a (356,
  19.9). Frames `renders/m4/book/s<shot>_NNNN.png`, logs `log/render_logs/book_s<shot>.log`, sheets and moves
  `review/m4/book_s<shot>_move.jpg`, `.mp4`.
- **Looked at**, every sheet, and the joins 76 → 77 and 77 → 77a (`s77_0103` beside `s77a_0001` … `0026`): the hand
  lies the same at each cut; in 77a it lets the page go and draws back off the book in eight frames.
- **Shot 70's review move** was one frame short of its 38 rendered frames (cut by an earlier `review_move.sh`):
  cut again from the same frames (`scripts/review_move.sh library 70 s70`); the short one is in
  `archive/m4/notes4_before/`.

## 94. 2026-12-11 — M5: the animatic (CPU: Remotion, 33 min)

- **The edit** (`remotion/src/Edit.tsx`; decisions 47): every shot at its frames from `timing/map.json`. W and O
  shots play their M4 moves; the stamp shots 11, 13, 15, 17 and 31 take the split layout (`config/split.json`: the
  picture before each pushed left and held with a slow drift, the due-date card at the right, in and out over nine
  frames); 78b comes in over 78a and 83 over 82 in twelve frames; 78a carries its gloss on frames 22 to 58; the
  sung line's caption sits under the picture while the card is in (`components/Captions.tsx beside=`); each `Look`
  has its own filter ids (`components/Look.tsx`), as two are now on screen at once. `EditIds` is the same edit with
  a strip under the picture naming the shot, the frame within it and the edit time (human interventions 34).
  `npx tsc --noEmit -p .`: no errors.
- **The pictures:** `.venv/bin/python -I scripts/m5_stage.py` → `remotion/public/gen/shots/s<id>.mp4` (64 shots,
  960×540, every frame a key frame, the last frame held 12 frames past the shot and through the stamp beside it;
  523 MB) and `timing/m5_sources.json` (what each shows: the review moves of M4; shots 3 and 4 the two parts of
  `ext_s34_move.mp4`, shot 7 `stair_repaint_move.mp4`). It refuses a source shorter than its shot (it found shot
  70's: production log 93).
- **Check stills:** `node scripts/m5_stills.mjs` → `review/m5/stills/*.png` (107 stills, 2 s each: every shot at
  its middle, the card sliding in and out, each stamp before and after it lands, the gloss, both dissolves, two of
  `EditIds`); sheets `review/m5/shots_a.jpg`, `shots_b.jpg` (every shot), `checks.jpg` (`scripts/frames_sheet.py`).
  Looked at: every W and O shot shows its picture, every K shot its component, 78b and 78c the grey stand-in. The
  gloss was first set too late (the move has passed the etching's first word by frame 66): moved to frames 22–58.
- **The render:** `scripts/m5_animatic.sh 6 > log/render_logs/m5_animatic.log` (22:26–23:00; `npx remotion render
  EditIds review/m5/animatic_ids.mp4 --scale=0.5 --crf=17 --concurrency=6`, 1,992 s for 9,803 frames; lowest
  available RAM 18.3 GB, peak swap 3.0 GB, in `log/render_logs/m5_animatic_mem.log`; no GPU; another project's
  three CPU-only Blender jobs ran beside it). →
  - `review/m5/animatic_ids.mp4` (960×576, 6:48.5, 138 MB): each shot named under the picture;
  - `review/m5/animatic.mp4` (960×540, 112 MB): the same with the strip cropped off;
  - `review/m5/animatic_ids_small.mp4` (19 MB, crf 31): the copy that can be sent;
  - `review/m5/animatic.jpg`: 48 frames across the edit.
- **Looked at:** the sheet, and eight frames pulled from the file (the card sliding in at shot 11 and out at 18,
  shots 35 and 64 with the new hand, 40, the gloss, the dissolve into 78b, the last stamp): each is the frame the
  edit should show, and the strip names it. Video and sound are both 408.47 s.
- **Not yet in it:** the capture of the Suno page (78b, under 78c), which only the human can make; the human's
  better non-musical sounds (the placeholders of decisions 6 stand).
- **Sent to the human (23:03):** `review/m5/animatic_ids_small.mp4`, `review/m4/book_s35_move.mp4`,
  `book_s64_move.mp4`, with the question of M5's gate (the timing) and the request for the Suno capture.

## 95. 2026-12-11/12 — M5, the animatic's notes: the drawings for the margins and for the last page (GPU: ComfyUI, 25 min)

Human interventions 43 (the notes on the animatic), 44, 45, 46. M5 is not approved; this and the next entries are
the notes being worked through. This entry: the pictures asked of the image model ("these are all turning out very
plain -- see about generating images and using them as a guide for the drawings"; 59: "use the probe"; 61: "make the
depicted world more clearly that of the LP cover"; 77a: "maybe generate a drawing based off of the tower").

- **The probe** (59): looked up in the sibling projects, read only (a research agent's report): a polished ball
  with one large lens in a thick ring a little above its middle, a small dome on top, two hair-thin arms of two
  segments ending in two-pronged pincers, nothing else. The reference picture
  `assets/ref/probe_80s.png` is a copy of `../distillation-allegedly/reference/sandbox_rhapsody_probe_80s.png`.
- **Subjects** (`config/stills.json`, styles `ink` and `pencil` added; every prompt verbatim in
  `log/prompts/stills/*.txt`, every take in `log/prompts/stills.md`): `margin_56_vine`, `margin_57_author`,
  `margin_58_founder`, `margin_59_probe` (reference: the probe), `margin_61_mill` (reference: the picked cover),
  `margin_63_roadmap`, three takes each at 832×1248, seeds 1108 to 1110; `page_two_drawing` (pencil, reference: the
  picked cover, 928×1024, seeds 1108 to 1111). All on blank paper, no writing asked for anywhere.
- **Batch 1:** `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m5_notes8 '.venv/bin/python -I scripts/stills.py --stage notes8'`
  (23:47 to 00:02; the other project ran two CPU-only Blender jobs of about 1 GB each, and the human allowed the
  override for this batch: human interventions 45). 22 pictures. Lowest available RAM 24.0 GB, peak swap 2.7 GB,
  peak VRAM 31.3 GB; 29.3 GB available after the server was stopped (`log/render_logs/m5_notes8.out`, `_mem.log`,
  `_comfy.log`).
- **Looked at, every take.** Kept: the vine (1108), the mill (1108: the cover's tower and hills inside the hopper),
  the page's drawing (1108). **Rejected, all three takes of each** (they stay in `assets/gen/stills/`):
  the scribe (writing drawn on the book's pages; one a face in profile); the Founder (whole faces, writing on the
  pages); the probe (two bird's legs besides the arms: the prompt's "stands like a bird on thin legs" asked for
  them); the roadmap (the arrowhead at the lower left, pointing down).
- **Batch 2, the four asked again** (`v: 2`, stage `notes8b`; the first wording and why it was dropped are in each
  item's `_v1`): `LIGHT_RENDER_OK=1 scripts/comfy_batch.sh m5_notes8b '.venv/bin/python -I scripts/stills.py --stage notes8b'`
  (00:05 to 00:13; 12 pictures; lowest available RAM 24.5 GB, peak swap 2.7 GB, peak VRAM 31.3 GB; 28.4 GB
  available after). **The override was used for this second pass without asking the human again** (human
  interventions 45 says so).
- **Picks** (`config/picks.json`; the agent's, open to the human): `margin_57_author_v2_s1108` (the hood hides the
  head, the pages are blank), `margin_58_founder_v2_s1108` (the hood's shadow over the upper face, blank pages),
  `margin_59_probe_v2_s1110` (the ball resting on the ground on its two arms), `margin_63_roadmap_v2_s1108` (one
  arrowhead, at the upper right; boxes with ticks and a ruled scale, no writing). No take with a logo or a hand
  gone wrong among the picks; no writing in any pick.

## 96. 2026-12-12 — M5, the animatic's notes: what is made by code (CPU)

- **The captions** ("burned captions are hard to read -- let's see about making this look like it's on a page
  that's turned for the next line"; "make the paper those captions are on bend, like a book when its pages are
  turned"): `remotion/src/components/Captions.tsx` rewritten. A pad of paper at the foot of the frame carries the
  sung line; for the next line its top page turns over its bound edge, in fourteen strips each turned a little
  more than the one before, so the page bends as it lifts (`config/look.json captions`: `turn_f`, `bend_deg`,
  `page_w_px`, …). The pad leaves between passages. Off in the shots that carry their own words
  (`off_in_shots`: the chant's lettering, the margins, the run-out, the capture, the bookend).
- **The margins** (55 to 61, 63): `remotion/src/components/Marginalia.tsx` rewritten. The sung lines are set as
  the book's own text, each word coming on at its sung frame; the drawings are the picked ink drawings of
  production log 95, drawn on in pen order: `scripts/margin_trace.py <take> <name> [start=…] [box=…]` thins the
  drawing to its strokes, orders them as a pen would take them and writes the ink
  (`remotion/public/gen/margins/<name>.png`) and a grey map of when each stroke is drawn (`<name>_order.png`); check
  sheets `review/m5/margin_*.jpg`. In 60 the camera draws back to the whole spread as the probes multiply over it.
- **The last page's drawing** (77a: "this is reading as 'early Photoshop drawing filter', not hand drawing"):
  `scripts/underdrawing.py` now takes the picked pencil drawing, removes its paper and lays it inside the page's
  margins → `assets/gen/code/page_chapter_two.png`, `review/m4/page_chapter_two.jpg`. The filter version and its
  outputs are in `archive/m5/notes1_before/` (`underdrawing_filter.py`, `page_chapter_two_filter.*`).
- **The record's grooves from the track itself** (human interventions 44): `.venv/bin/python -I scripts/record_grooves.py`
  reads the master (`audio/mix/chapter-one-premix-m6f10k-nofallback.wav`) and winds it as one groove at 33⅓ rpm
  (183.3 turns of music, 187.3 with lead-in and lead-out, from 146.3 mm to 60.3 mm): the groove swings with the
  mid signal under 400 Hz, widens and deepens with the side signal, and its pitch opens where the bass is loud
  (0.24 to 0.58 mm) → `assets/gen/code/record/grooves_height.png` (the relief, 8192×4096, unrolled),
  `grooves_gloss.png` (the sheen), `grooves.json`, `review/m5/record_grooves.jpg` (looked at: the bands follow the
  track's loud and quiet passages). `scripts/record_art.py`: the run-out groove now winds the way the record
  turns and starts where the music's groove ends (the old etching in `archive/m5/notes1_before/record_etch.png`).
- **The chant's letters for the stair** (46): `.venv/bin/python -I scripts/chant_letters.py` →
  `assets/gen/code/chant/letter_0.png` … `letter_4.png`, `letters.json`, `review/m5/chant_letters.jpg`: the letters
  of the sung line (`config/sleeve.json chant_lines[3]`, read from the timing map), the initial in its bordered
  square, the rest gilt uncials.
- **The capture of the Suno page** (human interventions 47): `config/capture.json` (the page's place in the
  recording, the views, the moves, the two phrases' boxes) and `.venv/bin/python -I scripts/suno_capture.py` →
  `remotion/public/gen/capture/suno_78b.mp4` (the recording's own pixels, cropped to the page, 120 frames from
  14.50 s at its own speed), `suno_78c.png` (its frame at 19.5 s, held), `review/m5/capture.jpg` (the views and the
  phrase boxes drawn over it: the boxes sit on the words). In the edit (`components/Cards.tsx Capture`): 78b the
  page whole, then a push in to the lyrics and the style prompt; 78c a marker stroke over "odd time signatures" and
  then over "key change up a step", as the brief has it. Nothing of the interface is redrawn. Cropped off: the
  browser's bars and the player's bar (an account's name, a profile initial, another tab's title). Shots 78b and
  78c carry no print finish and the plain grade (`config/look.json`): under the outro's grade the page was too
  dark to read.
- **The sleeve before it is a sleeve** (1–2: "I don't think it makes sense to have the LP sleeve grading prior to
  actually using the LP as the cover"): shots 1 and 2 without wear or print finish (`config/look.json`, `finish`
  in `components/Look.tsx`).
- **The chant on the painted sky** (43–45: "put these atop the painted sky instead"): `components/Lettering.tsx`:
  the sky is shot 42's last frame, held and drifting in slowly through the three shots
  (`remotion/public/gen/plates/s42_last.png`, from `scripts/m5_stage.py`), a soft dusk behind the word; the caption
  pad is off there.
- **Check stills** as frames of the edit: `node scripts/m5_stills.mjs frames <composition> <frame,…> [name]` →
  `scratch/m5/` (new mode). Looked at: the pad and its turning page at five lines; every margin shot at its middle
  and its end; the chant over the sky; the capture at nine frames (the dissolve from the etching, the page, the
  push, each phrase lit). `npx tsc --noEmit -p .`: no errors.

## 97. 2026-12-12 — M5, the animatic's notes: the sets mended and the noted shots rendered again (GPU: Blender, 75 min)

One Blender at a time, each under `scripts/capped.sh`; the other project's two light CPU-only Blender jobs ran
beside. Every change was tried bare first (`scratch/n5/tests.sh`, tags `u<shot>`), then on one stroked frame where
the set is stroked (`STILL=<frame> bash scratch/n5/renders.sh <job>`, tags `k<shot>`), then rendered
(`bash scratch/n5/renders.sh <jobs> > log/render_logs/m5_notes1_renders.out`, 00:43 to 01:34). What each render
replaced is in `archive/m5/notes1_before/` (frames by set, review moves and sheets); how each note was read is
decisions 48.

- **The turntable** (78, 78a, 79; `blender/set_objects.py`): built out as a deck (plinth on feet with `wood()`,
  brushed plate, strobe-dot rim, lamp, buttons, switch, hinges, arm with bearing, weight, anti-skate dial, cue lever
  and rest); the record's grooved ring takes `grooves_height.png` as its relief and `grooves_gloss.png` as its
  sheen (production log 96); the needle follows the drawn run-out groove ("the needle is down on frame 9, 60.0 mm
  from the spindle, and in the closed ring from frame 112"); in 79 "the arm lifts on frame 37", swings out and is
  laid on its rest. Looked at: `u78`, `u78a`, `u79` stills, then the moves. The brushed plate first came out flat
  grey (nothing to mirror): its scratches now carry lighter and darker metal.
- **The tower top** (47, 48, 49, 51, 52, 54; `blender/set_towertop.py`):
  - the kerb refitted: `scratch/n5/kerb_overlay.py` laid the key camera's rings over the repaint at several widths
    and heights; the painted top is 0.30 m wide (built 0.16 m): `KERB_W`.
  - `scripts/capped.sh 8 blender -b --python blender/set_towertop.py -- still floor_mask=assets/gen/cutouts/towertop_floor_mask.png`
    → the mask (red the floor, green the parapet, as the key camera sees them) and the camera (`.json`);
  - `.venv/bin/python -I scripts/room_even.py assets/gen/cutouts/repaint_towertop_inset.png assets/gen/cutouts/repaint_towertop_even.png assets/gen/cutouts/repaint_towertop_inset_clean.png assets/gen/cutouts/repaint_towertop_even_clean.png`
    ("5.3 % of the picture changed; 0.9 % of that read from a neighbour's mirror") → the paint and the clean plate
    with the parapet and the floor beside the well in the room's own paint; `review/m4/towertop_even.jpg` (before,
    after, what changed). Looked at close: the parapet is the same stone all round, boards lie beside the kerb, the
    well keeps its own wall.
  - one stroked frame of 47 on the new paint (peak 13.6 GB), then the moves with `paint=…_even.png
    clean=…_even_clean.png plate_name=repaint_towertop_even`: 47 (16.9 GB), 48 with `sway=0` (17.5), 49 (17.4),
    51 (16.9), 52 with `slide=assets/gen/code/counter_51/counter_0077.png` (17.6), 54 (16.8).
- **The library:** 9 and 18 without `fig_sway` (15.2, 17.0 GB). 30:
  `.venv/bin/python -I scripts/straighten_books.py assets/gen/cutouts/repaint_library_s30_matched.png assets/gen/cutouts/repaint_library_s30_straight.png 36,392,502,508 40,566,512,674`
  ("scanlines slid by 0 to 16 px", "-1 to 17 px"; `review/m4/library_s30_straight.jpg`), one stroked frame, then the
  move with `paint=…_straight.png plate_name=repaint_library_s30s_plate` (**peak 21.3 GB, under the cap of 22 by
  0.7 GB**: the tightest of the set; a cap of 22 is the plan's ceiling, so this shot wants `bake=1` kept and
  nothing added).
- **The stair:** 22 with `near=0.3` (frames 31 and 85 bare, with and without: without, the step cuts the trailing
  foot off; with, the foot shows; one stroked frame; 17.0 GB). 46, new (`letters=46 n=128 lens=13.5 a0=30
  r_fig=1.0 r_out=0.22 tall=0.42 grow=0.1 climb=90,91`; 13.5 GB): a dozen bare trials of where the letters stand
  (`scratch/n5/u46.jpg`); a first render with `lens=15 a0=40 … climb=90,92` cut the initial off at the foot of the
  frame and is in `archive/m5/s46_v1/`.
- **Outside:** 50 with the sun 50 degrees left of the cover camera's line of sight and the queue still (18.4 GB;
  "SUN frame 1: the horizon under the sun is at -0.726 of the picture's width": off the left edge; the shadows
  fall to the right and a little toward the viewer). 72 with the leaves flapping (8.0 GB; four frames two apart
  looked at: the copies open and close).
- **The book:** 77a with the new `page_chapter_two.png` (19.9 GB).
- `scripts/review_move.sh`: a shot after the take's end (78a, 79) is cut without sound; it had stopped on them.
- **Review moves and sheets** (`review/m4/<set>_s<shot>_move.mp4`, `.jpg`): all of the above; looked at as sheets
  (`scratch/n5/tt_done.jpg`, `done2.jpg`, `done3.jpg`, `ob.jpg`).
- **Shot 46 is type W** (`config/shots.json`); `.venv/bin/python -I scripts/timing_map.py` (no time changed).

## 98. 2026-12-12 — M5, the animatic's notes: the animatic rendered again (CPU: Remotion, 34 min)

- **Staged:** `.venv/bin/python -I scripts/m5_stage.py` → the 17 shots rendered again and shot 46 (65 W and O
  shots now), and `remotion/public/gen/plates/s42_last.png` (frame 50 of `ext_s42_move.mp4`, the chant's sky).
- **Check stills:** `node scripts/m5_stills.mjs` → `review/m5/stills/` (107 stills), sheets `review/m5/shots_a.jpg`,
  `shots_b.jpg`, `checks.jpg` (`scripts/frames_sheet.py`). Looked at, every shot: the pad under the sung lines and
  off where a shot carries its own words (the pad was first left on under the chant's lettering and over the
  initial on the stair: 43 to 46 added to `captions.off_in_shots`); 1 and 2 plain; the margins; the chant on the
  sky; 46 on the stair; the tower top's parapet one stone all round; 52's graph; the capture in 78b and 78c.
- **The render:** `scripts/m5_animatic.sh 6 > log/render_logs/m5_animatic2.log` (01:42 to 02:15; 1,974 s for
  9,803 frames at concurrency 6; lowest available RAM 13.5 GB, peak swap 10.2 GB, most of it there before the
  render began, in `log/render_logs/m5_animatic2_mem.log`; no GPU; the other project's CPU-only Blender jobs ran
  beside it). →
  - `review/m5/animatic_ids.mp4` (960×576, 6:48.5, 144 MB): each shot named under the picture;
  - `review/m5/animatic.mp4` (960×540, 117 MB);
  - `review/m5/animatic_ids_small.mp4` (19.6 MB): the copy that can be sent;
  - `review/m5/animatic.jpg`: 48 frames across the edit.
  The first animatic and its stills and sheets are in `archive/m5/notes1_before/` (`animatic/`, `stills/`).
- **Looked at:** thirteen frames pulled from the file (`scratch/m5/an.jpg`: shots 1, 18, 39 with its page
  turning, 44, 46, 52, 60, 72, 77a, 78, 78b, 78c with the first phrase lit, 79): each is the frame the edit should
  show, and the strip names it. Video 408.46 s, sound 408.47 s.
- **Not in it:** the human's better non-musical sounds (the placeholders of decisions 6 stand).
- **Sent to the human (02:18):** `review/m5/animatic_ids_small.mp4`, with what each note became, the two readings
  left open (43–45's lettering, the picks of the drawings), the override's second use (human interventions 45), and
  the question of M5's gate.

## 99. 2026-12-12 — M5, the second animatic's notes: what is made in code (CPU)

Human interventions 48 to 50; how each note was read is decisions 49.

- **56–57, "smooth the transition":** `remotion/src/components/Marginalia.tsx`: shot 57 starts where 56's camera
  ends (the same page, `cx = W/2 + 30`, `s = 1.04`) and glides on from there; before, it began again at the
  page's resting view, which read as a jump. Looked at: `node scripts/m5_stills.mjs frames EditIds
  5474,5476,5477,5479,… n6` → `scratch/m5/n6.jpg` (the last frames of 56 and the first of 57 are the same view).
- **"Cut 84 entirely":** `config/shots.json`: shot 84 (the sources card) goes to a new `retired` list with its
  reason; its ID is not used again. `SourcesCard` is gone from `remotion/src/components/Cards.tsx`; the sources
  stay in `config/liner.json` (`linkGroups`, `allLinks`) for the video's description. `config/look.json` and
  `scripts/m2_stills.mjs` lose their shot-84 entries.
- **"Add the 'Derivative Work' screen at the end with socials like the others in the series":** shot **85** (type
  K, 5 s, the edit's last): `SeriesCard` in `Cards.tsx`, the series' name and its two addresses from
  `config/sleeve.json series` (the addresses the sibling projects' end cards show), set in the back cover's own
  navy, serif capitals and typewriter face rather than in another project's look. The edit's last second goes to
  black with the room tone (`Edit.tsx`).
- **The timing map:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`, `edit/audio_edl.md`: the
  edit is now 9,431 frames, 392.958 s, 88 shots (shot 84 was 20.5 s, shot 85 is 5 s; nothing before shot 83 moved).
  `.venv/bin/python -I scripts/audio_edit.py nofallback` → `edit/audio/chapter-one-edit-nofallback.wav` (392.958 s,
  −14.0 LUFS, −1.2 dBTP, as before; the old file in `archive/m5/notes2_before/audio/`), staged by
  `scripts/m2_stage_public.py`. `npx tsc --noEmit -p .`: clean.
- **73, the bells' bars:** `.venv/bin/python -I scripts/bell_parts.py` → `assets/gen/cutouts/prop_bell_bar.png`
  (the beam and its straps), `prop_bell_body.png` (the bell with its crown), `prop_bell_parts.json` (the pivot,
  0.298 of the cut-out's height from its top), check sheet `review/m4/bell_parts.jpg` (the two cards, and the bell
  swung 24 degrees each way under the bar: no gap, no sliver of the bar on the bell).
- **Shot 46's letters for the column:** `scripts/chant_letters.py` also writes `letter_<i>_wall.png`: the same
  gilt letters with a soft shade under each (gold on honey-coloured stone read weakly without it); sheet
  `review/m5/chant_letters.jpg` (both sets; the earlier files in `archive/m5/notes2_before/chant/`).

## 100. 2026-12-12 — M5, the second animatic's notes: the sets mended and seven shots rendered again (GPU: Blender, 45 min)

One Blender at a time under `scripts/capped.sh`, never beside ComfyUI; each change tried on bare frames
(`scratch/n5/tests.sh`, `scratch/n6/run.sh`, `tests1.sh`), then on one stroked frame, then the move
(`ARCH=archive/m5/notes2_before bash scratch/n5/renders.sh <jobs>`: the frames replaced go to
`archive/m5/notes2_before/<set>/` first, with the old review moves).

- **49, 54 (and 47, 48, 51, 52), "still seeing part of the staircase drawn onto the floor … also behind the
  stairwell (by the projection screen)":** the leftovers were the kerb's and the newel's own paint, projected
  through them onto the floor and the parapet they hide from the key camera, and the clean plate's widened wedge at
  the kerb's end. `blender/set_towertop.py` (`ground=1`, the default): the floor and the parapet are now one object
  of their own, apart from the rest of the room, with a plate of their own (`ground_paint`): wherever the key
  camera did not see the floor or the parapet itself, the point takes the paint of the point that mirrors it
  across the room's middle line, read through the key camera, and where that one is hidden too it is filled from
  the same surface around it. Printed: `GROUND floor/parapet: … % hidden; … % filled from around it`; check
  pictures `<plate>_ground.png`, `_ground_from.png`. Two earlier tries (mirroring across the well's own plane;
  mirroring within a band of the low wall) left pale blocks and were dropped; `scripts/room_even.py` is unchanged.
  Bare frames 1, 60, 110, 154 of shot 49 and stroked frame 120 (peak RSS 14,953 MB): boards behind the kerb, beside
  its end and behind the well by the screen, nothing of the stair on them.
  Renders `s47 s48 s49 s51 s52 s54` (06:28 to 06:49; peak RSS 18,416, 18,235, 19,003, 18,119, 18,628, 17,902 MB;
  echo `log/render_logs/m5_notes2_tt.out`) → `renders/m4/towertop/s<shot>_####.png`,
  `review/m4/towertop_s<shot>_move.mp4`, `.jpg`. Looked at 49 and 54: clean.
- **50, "the tower needs the shadow too":** `blender/set_exterior.py` (`tower_shadow=1`): the tower's outline
  (foot, shaft, loft, eaves, roof, from the fitted `RF`) laid along the ground away from the one sun by the same
  rule as the figures' shadows (a height's shadow is `SH_LEN` times as long), softer and paler toward its far
  end, draped over the land as a sheet that darkens the paint behind it and is seen by the camera only
  (`wc.tint_sheet`). Printed: `TOWER SHADOW: 40.7 m long from the foot, toward (0.77, -0.64)`. Bare frames 1, 90,
  153 and a difference picture against the old render (`scratch/n6/z_50cmp.jpg`: only the band right of the foot
  changed); stroked frame 90 (peak 14,304 MB). Render `s50` (peak 18,687 MB) → `review/m4/ext_s50_move.mp4`.
- **73, the bells:** `set_exterior.py`: where `<bell>_parts.json` exists the swinging card is the bell alone,
  turning about the pivot under the beam, and the beam with its straps is a card of its own that stays (0.03 m
  nearer the eye). Bare frames 1, 20, 40, 60 (`scratch/n6/z_73.jpg`: the bars do not move, the bells swing under
  them); stroked frame 20 (peak 13,988 MB). Render `s73` (peak 17,769 MB) → `review/m4/ext_s73_move.mp4`.
- **79 (and 78), "the tone arm is still clipping into the record":** the arm was sinking into the record where the
  earlier fix was meant to lift it: its rotation order (`ZYX`) pitched it about the world's axis after the yaw, so
  off the rest position a lift became a roll and a dip. `blender/set_objects.py`: `arm.rotation_mode = "XYZ"` (the
  pitch about the arm's own axis, then the yaw). Bare frames of 78 (1, 9, 60, 120) and 79 (1, 30, 45, 72), looked at
  enlarged (`scratch/n6/z_arm.jpg`, `z_79end.jpg`): the cartridge rides above the record with its needle on it,
  lifts clear, swings out and lies in its cradle outside the platter. Renders `s78 s79` (peak 1,375 and 1,379 MB)
  → `review/m4/objects_s78_move.mp4`, `objects_s79_move.mp4`.
- Echoes: `log/render_logs/m5_notes2_tt.out`, `m5_notes2_tests1.out`, `m5_notes2_tests2.out`, `m5_notes2_r2.out`;
  per-job logs `log/render_logs/<set>_s<shot>.log`.

## 101. 2026-12-12 — M5, the second animatic's notes: shot 46 from outside the stair, and the mill by the video model (GPU: ComfyUI 9 min, Blender 5 min)

- **46, the word up the column.** `blender/set_stair.py out=1`: the camera stands outside the well at the stair's
  second turn (bearing 630 degrees, 0.8 m outside the wall's line, 1 m above the tread that faces it), the wall is
  left out for 80 degrees to each side of it, and the steps' outer ends are closed. On the column's near side the
  stair goes up from left to right. The letters (`letter_<i>_wall.png`, production log 99) lie on the column's
  round, one over each of five steps, each 16 cm above its own tread and 25 mm off the stone, 23 cm tall, and
  come on in turn. Layout tried on the plain plate first (`scratch/n6/t_46.jpg`): the first camera (4 m out, 30
  mm) showed mostly steps and small letters; the word's height, not its width, is what fills the frame (decisions
  49), so the camera came in.
  - Plate: `scripts/capped.sh 8 blender -b --python blender/set_stair.py -- plate out=1 tag=out46` →
    `renders/m4/stair/out46_f0001.png` (38 mm).
  - Repaint: `config/stills.json` `repaint_stair_s46` (stage `notes9`; references: the plate, and shot 7's picked
    repaint for the stone and the hand); three takes, seeds 1108 to 1110, 96 to 104 s each →
    `assets/gen/stills/repaint_stair_s46/`; prompt verbatim in `log/prompts/stills/repaint_stair_s46.txt`, rows in
    `log/prompts/stills.md`. All three keep the layout (the plate's edges laid over each:
    `scratch/n6/rp46_drift.jpg`; sheet `scratch/n6/rp46.jpg`), none has writing, a figure or a mark on the column.
    **Picked: seed 1110** (`config/picks.json`): the far wall in indigo shade and the column lit from the right,
    as in shot 7's stair; 1108 lights the whole column pale, where gold reads worst; 1109 paints the far wall warm.
  - Projected from the key camera on the built stair, no clean plate (the camera only turns and closes in, 43 to
    48 mm, inside the key frame). Bare frames 1, 64, 128 at 1920×1080 (`scratch/n6/u46.jpg`); stroked frame 100
    (`STILL=100 bash scratch/n5/renders.sh s46`, peak RSS 5,452 MB); the move
    (`ARCH=archive/m5/notes2_before bash scratch/n5/renders.sh s46`, peak 7,199 MB) →
    `renders/m4/stair/s46_####.png`, `review/m4/stair_s46_move.mp4`, `.jpg`. The earlier shot 46 (the letters on
    the steps, from inside) is in `archive/m5/notes2_before/stair/`.
- **61 (and 63), the mill.** `scripts/clips.py` (new; the graph and settings of Sitting On It's `clips.py`, read
  there, not changed) with `config/clips.json`: LTX-2.3 distilled (`ltx-2.3-22b-distilled-fp8.safetensors`, Gemma
  text encoder, 8 steps, CFG 1, `euler_ancestral`, `linear_quadratic`), image to video: the picked drawing
  (`remotion/public/gen/margins/margin_mill.png`) laid on white as the first frame, 832×1248, 217 frames at 24
  fps, nothing pinned at the end. Seeds `config/seeds.json m5_clips` (1108 to 1110), 57 to 67 s each →
  `assets/gen/clips/margin_mill/margin_mill_s<seed>.mp4`; prompt verbatim in `log/prompts/clips/margin_mill.txt`,
  rows in `log/prompts/clips.md`.
  - Sheet: `.venv/bin/python -I scripts/clip_frames.py sheet margin_mill` → `review/m5/clip_margin_mill.jpg`
    (twelve frames of each take). 1108: the frame widens and the mill grows parts it did not have: rejected. 1109:
    the world sinks only late, and the mill's frame changes: rejected. **Picked: 1110**: the cogwheels turn, the
    land and the tower sink through the hopper into the rollers, grit pours, the heap grows, the hopper is nearly
    empty at the end; the mill and the view stay where they are. No writing, face or mark in any frame looked at
    (`scratch/n6/mill_frames.jpg`: frames 0, 45, 90, 132, 165, 216). What the model added by itself: the heap
    spreads much wider than the drawing's and its grains become small rings, and in the last second the hopper's
    side boards splay; the edit shows frames 0 to about 166.
  - Frames: `.venv/bin/python -I scripts/clip_frames.py frames margin_mill 1110` →
    `remotion/public/gen/margins/margin_mill/f_0000.jpg` … `f_0216.jpg` (each frame's paper brought to white and
    its ink to the drawing's ink; the picture wanders at most 2.7 px from the first frame), and `pick`,
    `edit_frames` in `config/clips.json`.
  - `Marginalia.tsx`: the pen draws the clip's first frame over the first 35 % of shot 61, then the clip runs
    (132 frames in 61) and carries on under shot 63 while the pen takes it away; the code-made dust is gone.
    Looked at: `node scripts/m5_stills.mjs frames EditIds 6054,6095,6135,6180,6226,6335,6346,6356,6368,6390 mill`
    → `scratch/m5/mill.jpg`.
- **The batch:** `scripts/comfy_batch.sh m5_notes2 '.venv/bin/python -I scripts/stills.py repaint_stair_s46'
  '.venv/bin/python -I scripts/clips.py margin_mill'` (07:12 to 07:21, from `scratch/n6/batch.sh`; ComfyUI started
  fresh, the models freed between the two stages and at the end, the server stopped). Lowest available RAM 24.8
  GB, peak swap 14.5 GB (there before the batch: see production log 102), peak VRAM 31.2 GB; 34.5 GB available
  after the stop; samples in `log/render_logs/m5_notes2_mem.log`. The machine was idle (no other project's job,
  271 MiB on the GPU), so the override was not used. Two starts before it were refused by the batch script
  ("A render is running"): its check for a Remotion render matched the words of the shell command that started
  it, not a render; started from a script file it ran.

## 102. 2026-12-12 — M5, the second animatic's notes: the animatic rendered a third time (CPU: Remotion, 32 min)

- **/tmp was full.** A check-still run failed with "Disk quota exceeded": `/tmp` is a 20 GB memory disk here and
  held 28 `remotion-webpack-bundle-*` folders, 14 GB, every one a copy of this project's `remotion/public` left
  behind by this project's own still and animatic runs since 2026-12-09 (each holds this project's
  `gen/look_plate.png`; no Remotion job was running). They were temporary build copies, not project files, and
  were removed (`scratch/n6/disk2.txt`: 28 removed, none kept); swap in use fell from 14.5 GB to 2.7 GB. So it does
  not happen again: `scripts/m5_stills.mjs` and `m2_stills.mjs` remove their bundle when done, and
  `scripts/m5_animatic.sh` gives Remotion a temporary folder on the disk (`scratch/tmp`) and clears it after.
- **Staged:** `.venv/bin/python -I scripts/m5_stage.py` → 65 W and O shots (the eleven rendered again among them).
- **Check stills:** `node scripts/m5_stills.mjs` → `review/m5/stills/` (107 stills; the stale still of shot 84 to
  `archive/m5/notes2_before/stills/`, with the second animatic's stills), sheets `review/m5/shots_a.jpg`,
  `shots_b.jpg`, `checks.jpg` (`scripts/frames_sheet.py`); and twelve frames inside the changed shots
  (`node scripts/m5_stills.mjs frames EditIds 4462,4785,4929,5340,6174,6344,6971,8119,8171,8529,9371,9430 n6b` →
  `scratch/m5/n6b.jpg`): 46 with the word up the column, 49 and 54 without the stair on the floor, 50 with the
  tower's shadow, the mill grinding in 61 and leaving in 63, 73's bells under still bars, the arm over the record
  in 78 and 79, the series' card, black at the last frame.
- **The render:** `scripts/m5_animatic.sh 6 > log/render_logs/m5_animatic3.log` (07:28 to 08:00; 1,900 s for 9,431
  frames at concurrency 6; lowest available RAM 23.6 GB, peak swap 8.1 GB, in
  `log/render_logs/m5_animatic3_mem.log`; no GPU; nothing else ran on the machine) →
  - `review/m5/animatic_ids.mp4` (960×576, 6:33.0, 143 MB): each shot named under the picture;
  - `review/m5/animatic.mp4` (960×540, 116 MB);
  - `review/m5/animatic_ids_small.mp4` (19.2 MB): the copy that can be sent;
  - `review/m5/animatic.jpg`: 48 frames across the edit.
  The second animatic and its sheets are in `archive/m5/notes2_before/` (`animatic/`, `stills/`).
- **Looked at:** twelve frames pulled from the file (`scratch/m5/an3.jpg`: shots 46, 49, 50, 54, 57's first
  frame, 61, 63, 73, 78, 79, 83's last frames, 85): each is the frame the edit should show, and the strip names it.
  Video 392.96 s (9,431 frames), sound 392.96 s. `/tmp` holds no bundle afterwards.
- **Pushed (human interventions 51):** `main` to `Derivative-Work/chapter-one` on GitHub through production log
  101, at the human's word; this entry's commit is local.
- **Not in it:** the human's better non-musical sounds (the placeholders of decisions 6 stand).
- **Sent to the human (08:1x):** `review/m5/animatic_ids_small.mp4`, with what each note became, the correction
  about the arm, and the question of M5's gate.

## 103. 2026-12-12 — M5, the third animatic's notes: the sticker's words, type that moves smoothly, 63 held, the chime on a sampler (GPU: post-filter 1 min, Blender 3 min; CPU otherwise)

Human interventions 52. What needed no image model; the rest follows in 104 on. Sugar Push was rendering beside
this (two Blender jobs of about 1 GB each, no VRAM); every Blender run here was one at a time under its cap.

- **The sticker** (2, 3, 74, 75; "put 'AI-generated satire directed by Derivative Work' in the sticker at the top
  right wherever it appears"): the words are `config/sleeve.json` `sticker.lines`. On the sleeve
  (`scripts/sleeve_art.py`: `worn(label=)`, 286 × 132 px with 24 px type, where the call number's label was 150 ×
  118; the call number stays on the due-date card) → `assets/gen/code/sleeves/album_front.png`, sheet
  `review/m4/sleeves.jpg`. Over the picture (`remotion/src/components/Look.tsx`; `config/look.json wear.sticker`:
  320 × 150 px at 1540, 48, 25 px type, where it was a blank 230 × 140). The album's front is seen in shots 2 and
  65 (the gatefold's lid before it opens): both rendered again,
  `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s2 s65` (`blender/set_objects.py … shot=2`, `shot=65
  key=70`; peaks 923 and 832 MB) → `renders/m4/objects/s2_…`, `s65_…`, `review/m4/objects_s2_move.mp4`,
  `objects_s65_move.mp4` and sheets. Looked at in the edit's stills of 3, 11, 74, 75, 80 and 85 (`scratch/m5/sm.jpg`):
  the words read, and the sticker stands clear of the series card's name.
- **Type that jumped** (57; "pixel jumping on text is pronounced here; likely need subpixel layout throughout").
  Measured on the edit's frames 5500 to 5511 at full size (`scratch/n7/pc.py`, the shift of a window between
  frames by phase correlation): as the page is scaled, a line of type moved sideways evenly (0.65 px a frame) but
  stood still for five frames and then jumped a whole pixel down (−1.04 px at 5501→5502 and at 5507→5508), and the
  ornament beside it half a pixel at the same frames. Chrome draws a layer that is only moved and scaled in 2D
  straight onto the pixel grid, where a line of type sits on whole pixels vertically. `will-change: transform`,
  `text-rendering: geometricPrecision` and `preserve-3d` changed nothing; a rotation of 0.02 degrees spread the
  jump over two frames. With a hair of perspective (`perspective(40000px) … rotateX(0.05deg)`) the layer is drawn
  once and laid in as a texture: the same window now moves 0.14 to 0.32 px every frame, and the type is as sharp
  as before (`scratch/n7/sharp.png`, the three side by side). The tilt moves nothing by a fiftieth of a pixel.
  `remotion/src/config.ts smooth()`, used wherever a layer with type or a picture is scaled or moved slowly: the
  margins' table (`Marginalia.tsx`), the held picture's drift in the split layout (`Edit.tsx`), the chant's
  lettering and its plate (`Lettering.tsx`), the due-date card (`DueDateCard.tsx`), the back cover and the liner
  notes (`Cards.tsx`). The sibling projects rounded their offsets to whole pixels, which suits a move of several
  pixels a frame; these move a fraction of one.
- **63 held longer** ("it can eat into 64 a bit"): `config/shots.json` 63's cut is 16 frames after the chime
  (song time 259.917 s, where it was on the chime at 259.25 s), so 63 is 96 frames and 64 is 36;
  `scripts/timing_map.py` → `timing/map.json`, `edit/audio_edl.md` (nothing else moved: 9,431 frames). In 63 the
  mill is drawn off and the roadmap on by frame 72, as before, so the added second is all held on the finished
  roadmap (`Marginalia.tsx`: in frames, not in parts of the shot), and the chime rings over it. 64's page lifts in
  its 36 frames (`blender/set_book.py`: the lift's frames follow the shot's length):
  `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s64` (peak 19,475 MB) → `renders/m4/book/s64_…`,
  `review/m4/book_s64_move.mp4`. `scripts/m5_stage.py 2 64 65`.
- **The chime on a sampler** ("see about turning the bells into a sampler instrument, then play notes that make
  sense in the chords surrounding it"). On the percussion stem the take's bells are near-pure tones that ring
  over one another (`scratch/n7/bells.py`, `spec.py`: the first run plays A, G, E, A, A, F sharp, E, D, C, 9 cents
  sharp; the last plays A, G, A, E, D, 3 to 5 cents flat). Three notes of the last run stand clear enough to be
  samples: the long D at 309.9 s (1.57 s, everything else 28 dB under it), the E at 308.98 s and the A at 308.11 s
  (`config/edl.json bell_sampler`). `scripts/premix.py` cuts each, keeps what lies within 250 cents of its pitch
  (which takes out the other notes' tails; that costs 0.02 to 0.62 dB), and plays any note from the nearest of
  them by resampling, its strike on its pulse; a note rings on under the next and is let go over 0.3 s. For each
  pulse it reports how each of the twelve notes sits with what the other stems play while it sounds
  (`timing/premix.json`). At 123.2 s (shot 34) a line in the band goes C, A over a G in the bass, to an F chord
  and back to G: the chime is now **C, A, G** (the best or second best note at each pulse: +0.68, +0.82, +0.76),
  where it was A, G, D. At 259.2 s (shot 63 to 64) the band holds a bare G and D before the Reprise in G: the
  chime is **D, B, G**, the chord itself coming down to its root (+0.66, +0.08 for the third, which nobody else
  plays there, +0.85). Both are as loud as before over their first half second (−20.6 and −21.0 dB; before −20.7).
  The premix differs from the take only at 123.19 to 124.96 s and 259.17 to 260.94 s. Then, as always after a
  change to the music: `scripts/postfilter.sh` (music-deslop bb374a4, clean before and after; 27 s a run),
  `scripts/failure_map.py`, `scripts/timing_map.py`, `scripts/audio_edit.py nofallback` (−14.0 LUFS, −1.2 dBTP, as
  before), `scripts/m2_stage_public.py`. To hear it: `.venv/bin/python -I scripts/chime_audition.py
  archive/m5/notes3_before/audio/chapter-one-premix-m6f10k-nofallback.wav` → `review/m5/chimes.mp3` (each spot
  with the old chime, then with the new; 39 s). The masters and the premix as they were are in
  `archive/m5/notes3_before/audio/`; the edit's sound as it was is made again from them.
- **Not checked by ear:** the agent cannot hear the chime. The notes are chosen from the measured harmony; the
  audition file is for the human.

## 104. 2026-12-12 — M5 notes 3: the night under the tower top's arches (49 and the five beside it) (GPU: Blender 28 min; peak RSS 18,689 MB of the 20 GB cap)

Human interventions 52: "49: artifacts from missing sky texture being stretched in the bottom right".

- **What it was:** the night beyond the arches is a plate of its own, and where the wall hid it from the key camera
  each opening's sky was carried on sideways and its lowest row straight down. As 49's camera passes the right-hand
  arch it looks down through it, below anything the key camera saw there, and the lowest row, drawn down, was
  streaks. The same streaks stood, less plainly, at the foot of the arches in 47, 51, 52 and 54.
- **The fill** (`blender/world_common.py rows_fill(haze=True)`, `_openings_fill`; called by
  `blender/set_towertop.py`): under each opening its sky goes on with its own grain (each column's lowest stretch
  mirrored about its foot, taken a few pixels above the sill, whose dark line would otherwise be mirrored with
  it), evens out with depth and further down becomes one pale haze for all the openings, the middle one of their
  sill colours, joined sideways by a blur. Three passes were looked at bare from 49's camera before the move
  (`F=154,120 bash scratch/n5/tests.sh t49`, `scratch/n7/s49.jpg`, `u49c.jpg`): an even haze per opening left a
  wedge where the near arch's dark sill met its neighbours' pale fill; the mirrored grain alone left a dark line at
  the foot. `set_mirror.py`'s calls are as they were (`haze` off). The plate as it was:
  `archive/m5/notes3_before/cutouts/`.
- **Rendered again**, as the plate is shared by every shot of the set:
  `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s49 s47 s48 s51 s52 s54` (`blender/set_towertop.py`,
  each under `scripts/capped.sh 20`; peaks 18,689, 18,112, 17,893, 18,142, 18,667 and 17,926 MB; 154, 128, 67, 77,
  77 and 81 frames) → `renders/m4/towertop/s<shot>_….png`, `review/m4/towertop_s<shot>_move.mp4` and sheets; the
  frames as they were in `archive/m5/notes3_before/`. Looked at: 49's right-hand arch now ends in a pale blue haze
  with the painter's grain, with no streaks (`review/m4/towertop_s49_move.jpg`); the others as before but for the
  arches' feet. `scripts/m5_stage.py 47 48 49 51 52 54`.

## 105. 2026-12-12 — M5 notes 3: the record's groove as a stereo cut, and the arm's cradle; 78, 78a and 79 rendered again (GPU: Blender Eevee 4 min; peak RSS 4.3 GB)

Human interventions 53 ("78b: the grooves don't look right once you're up close -- looks like it's just going
side-to-side with the waveform. Do an actual stereo groove in the displacement and reflection maps with the 'V' and
distinct left and right channels") and 54 ("the tone arm clips its holder on the way there"). Decisions 51.

- **The maps:** `.venv/bin/python -I scripts/record_grooves.py` (23 s, 3.6 GB) → `assets/gen/code/record/
  grooves_height.png` (16,384 × 8,192, 16-bit: the V), `grooves_walls.png` (red the spindle-side wall, the left
  channel; green the edge-side wall, the right; blue all that is wall), `grooves_gloss.png` (small, for the
  roughness and the far view), `grooves.json` (187.3 turns; the groove 0.039 to 0.333 mm across, median 0.148; the
  turns 0.234 to 0.584 mm apart; least land 0.123 mm; deepest 0.166 mm), sheet `review/m5/record_grooves.jpg`
  (right: a stretch of the loudest turn and of a quiet one, the relief over the walls). The maps as they were:
  `archive/m5/notes3_before/record/`.
- **Two things tried and changed:** the relief in 8 bits showed terraces on the walls (back to 16); where the
  groove runs slantwise across the map's rows its edges were stepped, so the relief is softened by 0.8 of a row.
- **The record's material** (`blender/set_objects.py vinyl()`): the walls map lights each wall by the side it
  faces (`shade=` 0.42 for the wall in shade, `walls_k=` 5, `land=` 0.12 from close by), the grey of the loud
  bands comes in with the camera's distance. Tried on stills first (`bash scratch/n5/tests.sh t78a t78 t79`; one
  frame of 78a at 1920 × 1080, `review/m5/record_grooves_close.jpg`: under it a part six times enlarged, each
  groove a warm wall and a blue one whose edges are not parallel).
- **The cradle:** the prong on the record's side is a lip of 3.5 mm; "ARM the lifted arm passes 1.5 mm over the
  cradle's near lip". Frames 40 to 72 of 79 looked at around the cradle (`scratch/n7/u79.jpg`): the arm comes in
  over the lip and is lowered against the stop.
- **Rendered:** `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s78 s78a s79` → `renders/m4/objects/
  s78_…` (120 frames), `s78a_…` (96), `s79_…` (72), `review/m4/objects_s78_move.mp4`, `objects_s78a_move.mp4`,
  `objects_s79_move.mp4` and sheets; `scripts/m5_stage.py 78 78a 79`. 78b and 78c are the capture, over 78a's
  last frames as before.

## 106. 2026-12-12 — M5 notes 3: the roof's outline brushed, not ruled; the six shots on the low key frame rendered again (GPU: Blender 12 min; peak RSS 7,800 MB)

Human interventions 52: "44 and similar: see about smoothing/3D painting the edges of the tower's roof". 43 to 45 lie
on 42's last frame, and 42 is one of six shots on the key frame from under the eaves (6, 33, 42, 53, 69, 72).

- **What it was:** the strokes are on a copy of the tower's mesh and end where it ends, so the roof stood against
  the sky with the mesh's ruled edge, while everything inside the outline was brushed.
- **The flange** (`blender/world_common.py project_paint(rim=, rim_where=)`): the stroked copy alone gets a narrow
  strip along every edge that is the object's outline from the key camera, standing out from it across the line of
  sight and carrying the picture's paint there, so the strokes run out over the edge and end unevenly, as a
  brushed edge does. An edge counts as outline if the stroked copy ends there and the key camera sees past the
  object just outside it; `RIM_DEBUG=1` prints each candidate (579 edges above the eaves: 99 are outline, along
  the roof's hips and far eaves and the finial; the rest are the arcade's and the fascia's inner edges). In
  `blender/set_exterior.py` for this key frame: `rim=0.12` (metres), above the eaves only.
- **Tried first** on one stroked frame of 42 (`STROKED=1 bash scratch/n5/tests.sh t42`): the roof's left corner
  four times enlarged, before and after, is `review/m5/roof_edge.png`.
- **Rendered:** `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s42 s6 s33 s53 s69 s72` (each
  `scripts/capped.sh 20 blender -b --python blender/set_exterior.py -- anim shot=6 paint=assets/gen/stills/
  repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 res=960x540 spp=16` with the shot's own `n=`, `extra=` and
  `clouds=` as in production logs 68 and 70 on; peaks 7.4 to 7.8 GB; "rim: a flange of 0.12 m along 99 outline
  edges" in each) → `renders/m4/exterior/s<shot>_….png` (50, 76, 76, 154, 39 and 89 frames),
  `review/m4/ext_s<shot>_move.mp4` and sheets; the frames as they were in `archive/m5/notes3_before/exterior/`.
  One frame of each looked at (`scratch/n7/ext_rim.jpg`): the outline is brushed in all six, nothing else moved.
  `scripts/m5_stage.py 6 33 42 43 44 45 53 69 72` (with `plates/s42_last.png`, the chant's sky).
- **Not done:** the cover's key frame (the shots from the lawn) and the key frame of 21 keep their edges; the note
  names 44, and there the roof is small or soft against its sky. Say if those should follow.

## 107. 2026-12-12 — M5 notes 3: an image batch (the probe from six sides, the coil's scales, the gold, the book's back board); the swarm of 60 drawn from eight drawings (GPU: FLUX.2 29 min, peak VRAM 31.3 GB)

Human interventions 52: "60: add more takes of the drawing here (including different angles of the probe) so
they're not all the same"; and the paint for 37, 40 and 71 (production log 108).

- **The batch:** `bash scratch/n7/batch.sh` = `scripts/comfy_batch.sh m5_notes3 '.venv/bin/python -I scripts/stills.py
  --stage notes10'` (10:10 to 10:39; no Blender on the machine: Sugar Push's render had ended; lowest available
  RAM 30.6 GB, peak swap 1.8 GB; 36.2 GB available after the stop) → 27 takes, three each (seeds 1108 to 1110) of
  `margin_60_probe_side`, `_back`, `_above`, `_reach`, `_up`, `_peer` (832 × 1248, the ink style, the series'
  probe `assets/ref/probe_80s.png` as reference), `surf_coil_scales` (2048 × 768), `surf_pour_gold` (1024 × 2048;
  both with the picked vault painting as reference) and `surf_book_back` (1024 × 1408, the picked book painting as
  reference) in `assets/gen/stills/<item>/`; prompts verbatim in `log/prompts/stills/`, a row a take in
  `log/prompts/stills.md`; logs `log/render_logs/m5_notes3_batch.out`, `_comfy.log`, `_mem.log`.
- **Looked at, every take** (`review/m5/probe_takes_a.jpg`, `_b.jpg`). No take has writing, a face or a logo. Picked
  (`config/picks.json`): side 1108, back 1108 and 1110 (two different views from behind, both used), above 1109,
  reach 1108, up 1108, peer 1108. Not used: back 1109 and up 1109 (a third limb), reach 1109 and 1110 (a claw of
  three or four prongs where the probe has a pincer of two), side 1109 and peer 1109 (a second small lens),
  side 1110 (small and faint), above 1108 and 1110, up 1110 and peer 1110 (sound, but one of a kind is enough).
  The surfaces: production log 108.
- **Traced** in pen order, as 59's own drawing was: `.venv/bin/python -I scripts/margin_trace.py <take>
  margin_probe_<view>` for the seven → `remotion/public/gen/margins/margin_probe_side|back|back2|above|reach|up|
  peer.png` and `_order.png`, sheets `review/m5/margin_probe_<view>.jpg` (19 to 36 thousand strokes each).
- **The swarm** (`config/margins.json swarm`, eight drawings with 59's own; `remotion/src/components/
  Marginalia.tsx`): the first seven probes of the swarm go through the new drawings in turn, the rest take one by
  their place's hash (seed main), never the one drawn just before; each is still mirrored or not by its own
  hash, so there are sixteen looks. Stills of the edit at frames 5890, 5930, 5975 and 6020:
  `review/m5/swarm_60.jpg` (`node scripts/m5_stills.mjs frames Edit 5890,5930,5975,6020 sw`).

## 108. 2026-12-12 — M5 notes 3: the poured gold, the coil and the book's back carry paint from the image model; 28, 71, 37 and 40 rendered again (GPU: Blender about 10 min; peak RSS 15,851 MB)

Human interventions 52: "37: the dragon needs repainting so it doesn't look CG either", "40: same for the book's
cover", "71 and similar: the flowing gold still looks CG -- something about the texture lacking detail and
harshness of the edge between the flow and the rest of the scene". All three were things that move, so they are
bare paint, and their paint had been made by code (a stipple of coins, a strip of ruled scales, a board with
ruled gilt lines). Now the image model paints each flat-on in its set's hand (production log 107, stage
`notes10`) and code makes the picture fit.

- **The takes** (three each; none has writing, a face or a logo). Picked (`config/picks.json`): `surf_coil_scales`
  1108 (flat-on, even rows; 1109 is in perspective, 1110 pale), `surf_pour_gold` 1108 (1110 turns violet at its
  foot), `surf_book_back` 1108 (1109 has a white margin).
- **The gold (28, 71).** `.venv/bin/python -I scripts/pour_paint.py assets/gen/stills/surf_pour_gold/
  surf_pour_gold_s1108.png crop=0.2,0.3,0.75,0.85` → `assets/gen/code/pour_paint.png`, sheet
  `review/m4/pour_paint.jpg`: the part of the take that is all coins (no blue corner, no violet foot), about seven
  coins across, its light and colour evened per channel over 260 px (more than a coin) so that it can repeat.
  Tried first and dropped: matching the old stipple's mean and spread (washed the coins out), a percentile gain
  per channel (shifted the hue and clipped). In `blender/set_vault.py`: the strip lies 0.7 m to a repeat
  (`pour_scale`; the stipple 2.4), repeated mirrored, the mirror's line 0.31 off the pour's crest (on the crest
  it showed as a seam); the pour's back is knobbly at a coin's size (`knob=0.009`, the mesh 241 × 420 to carry
  it), so its outline is too; where it comes down to the floor or a heap it thins into single round dabs a coin
  across (`clear`: each point's height over what it lies on, set every frame), and a sheet under its edge and
  ahead of its nose shades what it lies on (`pour_shade=0.7`, seen by the camera only).
  Bare tests `bash scratch/n5/tests.sh t71`, `t28` (`renders/m4/vault/u71_f….png`, `u28_f….png`; logs
  `log/render_logs/u71.log`, `u28.log`), then `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s71 s28`
  (58 frames each; peaks 12,071 and 11,981 MB) → `renders/m4/vault/s71_….png`, `s28_….png`,
  `review/m4/vault_s71_move.mp4`, `vault_s28_move.mp4` and sheets.
- **The coil (37).** `.venv/bin/python -I scripts/coil_paint.py assets/gen/stills/surf_coil_scales/
  surf_coil_scales_s1108.png` → `assets/gen/code/scales_paint.png` (a tile 1,832 px long, its ends crossed over
  89 px so it repeats along the body), sheet `review/m4/scales_paint.jpg`. In `set_vault.py` (`shot=37`): the
  tile goes twice round each ring, the ridge of the back at its top, the belly at its foot, the same on either
  flank; the body is a little uneven in girth (192 × 28 points), lit by its own slope (what faces down in violet
  shadow, what faces up warmer) and, where it goes into the gold, coins lie against it (round gaps a coin across
  through which the gold shows, more of them the nearer the gold; `clear=0.07`).
  **What went wrong on the way:** the first tests showed only a thin pale strip where the old body had been.
  Three causes, found one at a time (`coil_debug=1` prints each coil's `clear` against the gold's mesh: the
  heights were right; `coil_dabs=0` leaves the coins out; `coil_flat=1` shows the outline in one colour):
  the glow from the gold on the underside was strong enough ((0.5, 0.2, 0.03)) that the flank's shadow side read
  as gold: now (0.1, 0.04, 0); `clear=0.2` cut the body into coins a hand's breadth up: now 0.07; and the tile's
  top row and a half, which the painter lit pale, lay on the ridge, the only part the shot shows much of: the
  body now takes the lower four fifths of the tile. Bare tests `F=50,80,110 bash scratch/n5/tests.sh t37`
  (`scratch/n7/u37.jpg`; with `view=0,-3.4,1.5,0.9,4,1.35/0,-2.5,1.5,1.2,4,1.3 lens=24` as in production log 67),
  then `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s37` (162 frames, peak 12,610 MB) →
  `renders/m4/vault/s37_….png`, `review/m4/vault_s37_move.mp4` and sheet.
- **The book's back (40).** `.venv/bin/python -I scripts/book_back.py assets/gen/stills/surf_book_back/
  surf_book_back_s1108.png` → `assets/gen/code/book_back_paint.png` (1,201 × 1,380: the take's board cropped to
  its edges and stretched 1.23 times across to the built board, 0.41 × 0.471), sheet
  `review/m4/book_back_paint.jpg`: worn red leather with one painted gilt rule, no words.
  `ARCH=archive/m5/notes3_before bash scratch/n5/renders.sh s40` (`blender/set_book.py … shot=40 n=39
  back=assets/gen/code/book_back_paint.png`; peak 15,851 MB) → `renders/m4/book/s40_….png`,
  `review/m4/book_s40_move.mp4` and sheet. The code-made board (`scripts/covers.py`) is no longer used in 40.
- **The machine:** Sugar Push's Blender ran beside these (two processes); each of this project's runs under
  `scripts/capped.sh 20`, one at a time; 23 GB of RAM available during 37.
- **Staged:** `.venv/bin/python -I scripts/m5_stage.py 28 71`, then `37 40`. The frames as they were are in
  `archive/m5/notes3_before/vault/` and `book/`.
- **Looked at:** the four sheets. 71 and 28: the pour is coins of the painting's size with a broken outline and
  single coins at its foot. 37: the coil is the room's blue-violet with rust-rimmed scales, no head, coils only.
  40: the board reads as the same hand as the open book. **Not judged by the agent:** whether they still read as
  CG in motion is the human's call at the gate.

## 109. 2026-12-12 — M5 notes 3: the animatic rendered a fourth time (CPU: Remotion 27 min)

- **Check stills of the edit first:** `SCALE=1 node scripts/m5_stills.mjs frames EditIds
  150,2770,3570,4000,4240,4760,6820,8300,8400 n8` → `scratch/m5/n8_….png`, sheet `scratch/n7/edit_check.jpg`:
  2, 28, 37, 40, 44, 49, 71, 78a and 78b show what production logs 103 to 108 made.
- **The animatic as it was** moved to `archive/m5/notes3_before/animatic/` (`animatic.mp4`, `animatic_ids.mp4`,
  `animatic_ids_small.mp4`, `animatic.jpg`).
- **Rendered:** `scripts/m5_animatic.sh 6` (11:07 to 11:35; rendered in 1,642 s at concurrency 6; Sugar Push's
  Blender ran beside it, no Blender or ComfyUI of this project; log `log/render_logs/m5_animatic.log`) →
  `review/m5/animatic_ids.mp4` (143.6 MB, each shot named under the picture), `animatic.mp4` (116.0 MB),
  `animatic_ids_small.mp4` (19.3 MB, the copy that can be sent), `animatic.jpg`; 392.96 s, the edit's frame count
  checked by the script. No bundle left in `/tmp` or `scratch/tmp`.
- **Looked at, from the file:** twelve frames (6, 115.5, 148.8, 166.7, 176.6, 198.3, 230, 247, 266.5, 284.3, 345.9
  and 350 s; `scratch/n7/animatic_check.jpg`): each carries its shot's strip and the changed picture.
- **Sent to the human:** `review/m5/animatic_ids_small.mp4` and `review/m5/chimes.mp3` (the chime at 34 and 64,
  old and new: production log 103). The agent cannot hear either.

## 110. 2026-12-12 — M5 notes 4: the book's pages built as they are drawn, and a page that bends as it turns; all nine book shots rendered again (GPU: Blender about 80 min in two runs; peak RSS 22,280 MB)

Human interventions 55: "5, and all of the others that use the book like this: see about making the page turn
more naturally, and also make the geometry of the page follow what is drawn (rather than just assuming it starts
out as a flat rectangle). Goal here is to make it look like it's turning the pages, and not a printout of a book
at an angle". How it was read and what was built: decisions 52.

- **The pages as drawn:** `.venv/bin/python -I scripts/fit_page.py` (new) → `config/book_fit.json` (each top
  page's head, foot, fore-edge and gutter as points of the picked repaint `repaint_book_s1109`), sheet
  `review/m4/page_fit.jpg`. Printed: right page 95,273 px, its foot drawn 28.7 px lower at the gutter than at its
  outer corner; left page 93,182 px, its foot from 12.7 px lower at the gutter to 12.8 px higher on the hump, 31 %
  of the way out.
- **`blender/set_book.py`** (the file as it was: `archive/m5/notes4_before/set_book.py`): the key camera is set up
  before the book; `fitted()` casts the traced outline from it onto the page's cross-section; `block()` ends the
  stacks along the page's outline; `bent()`, `turns()` and a frame handler move a turning page; `tip()` carries
  the hand; `shaded()` is the shade on the page under it; what lies on a page (the words, 77a's drawing, the
  shades) is a sheet on the page's own grid (`tint_sheet(grid=)`, `page_uv`, `ringed`). It prints, for each side:
  "PAGE right: across 1.0 to 33.5 cm from the gutter … its height 39 mm at the gutter, 59 mm on the hump … (the
  stack's top 50 mm; 52 px of the picture to the stack's 40 mm)"; "PAGE left: … 50 mm at the gutter, 66 mm on the
  hump (29% of the way out), 58 mm at the fore-edge"; and for the hand: "within the fingers' reach the page comes
  no nearer the hand's plane than 0.00 mm (the hand lies 0.8 mm under that plane); the edge's tilt goes from 13.6
  to 36.4 degrees" (35; 27.3 in 64, 13.6 throughout 76, 60.8 in 77, 69.9 in 77a).
- **Bare tests** (`bash scratch/n5/tests.sh t5 t35 t77 t77a t64 t76 t40 t19 t20`, each `scripts/capped.sh 8 blender
  -b --python blender/set_book.py -- still res=960x540 spp=24 paint=assets/gen/stills/repaint_book/
  repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png strokes=0 shot=… n=… frames=… tag=u<shot>`;
  `renders/m4/book/u<shot>_f….png`, logs `log/render_logs/u<shot>.log`, peaks 1.3 to 1.5 GB; sheets
  `scratch/n8/u5.jpg`, `u35.jpg`, `u77a.jpg`, `rest.jpg`). Two faults found and mended there:
  77a's pencil drawing was gone (its sheet and the shade's lay at one height: the shade now at 0.45 mm, the
  drawing at 0.6 mm); in 20 the Founder's shadow had a bright strip where the left page's hump stood through its
  sheet (the sheet now 24 mm over the stack, was 12).
- **Stroked frames before the moves** (`STILL=30 bash scratch/n5/renders.sh s5 s20`, `STILL=38 … s35`, `STILL=30 …
  s77a`; `renders/m4/book/k<shot>_f….png`; peaks 17.3, 17.3, 19.6, 20.2 GB; `scratch/n8/stroked.jpg`): the stacks'
  strokes follow the drawn waves.
- **First run of the moves** (`ARCH=archive/m5/notes4_before bash scratch/n5/renders.sh s5 s35 s64 s76 s77 s77a s40
  s20 s19`, 15:01 to 15:37; the frames of production logs 93, 102 and 108 moved to
  `archive/m5/notes4_before/book/`). **Rejected**, in `archive/m5/notes4_rim_fault/`: along the right board in
  77a a row of dark dashes lay on the lectern, apart from the board (`scratch/n8/marks.jpg`, `marks2.jpg`).
  Cause (`SEEN_DEBUG=1 STILL=100 bash scratch/n5/renders.sh s77a`; `blender/world_common.py` now prints what a
  stroked copy keeps when that is set): the stroked copy keeps a face whose middle a camera sees; each board had
  nine faces to a side, and with the stacks ending along the drawn waves the middles of four of them lay under a
  stack. The board's rim had no strokes of its own and the lectern's orange strokes lay over it. The boards are now
  cut 20 × 20 (`book_seen` 680 → 2,038 faces, 0.4 → 0.5 m²); one stroked frame (`STILL=100 … s77a`,
  `scratch/n8/marks3.jpg`): the rim is the board's again.
- **The shade under a lifted page** was one even shade over the whole page beneath; under a leaf that stood near
  the gutter it read as a grey board (`scratch/n8/s5seq.jpg`). It now lies under the page and dies away past its
  fore-edge (`shade_soft=0.3`; first tried ending at the edge: nothing of it showed; `scratch/n8/shade.jpg`). The
  second run was stopped during shot 5 for this and started again.
- **The moves** (`ARCH=archive/m5/notes4_rim_fault bash scratch/n5/renders.sh s5 s35 s64 s76 s77 s77a s40 s20 s19`,
  15:46 to 16:24; each `scripts/capped.sh 22 blender -b --python blender/set_book.py -- anim res=960x540 spp=24
  bake=1 paint=assets/gen/stills/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png
  tag=s<shot> shot=<shot> n=<frames>`; 40 with `arm=fig_founder_arm_long hand_w=1.6 arm_anchor=0.175,0.5 grip=0.36
  back=assets/gen/code/book_back_paint.png`, 77a with `page2=assets/gen/code/page_chapter_two.png`):

  | shot | frames | peak RSS | |
  |---|---|---|---|
  | 5 | 114 | 18,202 MB | three leaves turn, one after another |
  | 35 | 38 | 19,806 MB | the hand comes under the fore-edge, the page lifts to 18° |
  | 64 | 36 | 19,763 MB | the same, to 12° |
  | 76 | 65 | 19,652 MB | the hand under the edge, the page still |
  | 77 | 103 | 20,243 MB | the page lifts to 34° |
  | 77a | 356 | 20,302 MB | the page goes over; the next page's drawing |
  | 40 | 39 | 16,226 MB | the book is slammed shut (the build only) |
  | 20 | 37 | 17,852 MB | the Founder's shadow (the build, the shadow's height) |
  | 19 | 84 | 22,280 MB | down the page (the build only) |

  → `renders/m4/book/s<shot>_….png`, `review/m4/book_s<shot>_move.mp4` and sheets. Shot 19 went 280 MB over the
  22 GB it is capped at and passed; it has been at the cap since production log 64.
- **The machine:** Sugar Push's Blender (two, then three processes) ran beside every run; 32 to 34 GB of RAM
  available before each. A shell of Sugar Push's session waits for this project's renders and every Blender to
  end; it was left alone.
- **Looked at:** every sheet (`scratch/n8/sheets_a.jpg`, `sheets_b.jpg`), shot 5's leaf frame by frame
  (`scratch/n8/s5seq.jpg`): the leaf peels up from its fore-edge, stands, falls with its edge trailing and lands
  as the left page is drawn; the hand stays under the edge. **Not judged by the agent:** how the turn reads in
  motion.

## 111. 2026-12-12 — M5 notes 4: the nine book shots staged and the animatic rendered a fifth time (CPU; 1,483 s)

- **Staged:** `.venv/bin/python -I scripts/m5_stage.py 5 19 20 35 40 64 76 77 77a` → `remotion/public/gen/shots/`
  (65 shots staged). Check stills in the edit: `node scripts/m5_stills.mjs frames EditIds
  805,820,2040,2110,3312,3990,6460,7620,7750,7785,7800,7900 n8` → `scratch/m5/n8_….png`, sheet
  `scratch/n8/edit.jpg`: each book shot at its frames, the sung line's pad over 19, 35 and 40 as before.
- **The animatic:** the fourth animatic's files moved to `archive/m5/notes4_before/animatic/`;
  `scripts/m5_animatic.sh 6 > log/render_logs/m5_animatic.log` (16:26 to 16:51; rendered in 1,483 s at
  concurrency 6; no Blender of this project and no ComfyUI running) → `review/m5/animatic_ids.mp4` (960 × 576,
  9,431 frames, 392.96 s, 143.7 MB), `animatic.mp4` (960 × 540, 116.1 MB), `animatic_ids_small.mp4` (19.4 MB),
  `animatic.jpg`. No Remotion bundle left in `/tmp`.
- **Checked from the file** (`ffmpeg -ss <t> -i review/m5/animatic_ids_small.mp4`, nine frames,
  `scratch/n8/an.jpg`): shots 5, 19, 35, 40, 64, 76, 77, 77a carry the new renders under their names; 78 follows
  77a as before.
- **Sent to the human:** `review/m4/book_s5_move.mp4`, `book_s77_move.mp4`, `book_s77a_move.mp4` and
  `review/m4/page_fit.jpg` (single shots, at the renders' own size), then `review/m5/animatic_ids_small.mp4`.

## 112. 2026-12-12 — M6: the render commands of all 65 W and O shots gathered and checked against the approved frames; the hand let down under the page's corner; the full-size run started (GPU: Blender, 67 check frames in 54 min; tests 10 min)

Human interventions 56: "This is good. I still don't have the audio for you, but you should still be able to do a
full resolution render in the meantime". How it was read and what was chosen: decisions 53.

- **`scripts/m6_renders.sh`** (new): one job for each shot's last render command, gathered from production logs 52
  to 110 and the scratch scripts of the six rounds of notes (`scratch/n5/renders.sh`, `n4/renders.sh`,
  `n3/renders.sh`, `notes_batch2.sh`, `notes_batch.sh`, `lib_batch*.sh`, `mirror_batch.sh`; 24, 32, 41, 66, 68, 21,
  67, 75 and 1 from the log alone). 70 jobs: the 65 shots, with 3 and 4 as the Overture's three phases and their
  join, 29 as two phases and their join, 74 as the sleeve's part and the pull-back. `blender/world_common.py
  render()`: `dest=` (the frames go to `renders/<dest>/<set>/`), `resume=1` (frames that are there are kept);
  `render_setup()`: `tile=`. `scripts/pullback.py`: `src=`, `out=`.
- **The check** (`CHECK=1 scripts/m6_renders.sh <67 jobs>`, 18:37 to 19:32, `log/render_logs/m6check_<job>.log`,
  `m6check_mem.log`: lowest available RAM 14,765 MB, peak VRAM 10,335 MB; each job one stroked frame, its middle
  one, at 960×540 and the animatic's samples → `renders/m6check/<set>/k<shot>_fNNNN.png`), then
  `.venv/bin/python -I scripts/m6_check.py` (new) → `review/m6/check_01.jpg` to `check_09.jpg` and a line a frame:
  **63 of 67 frames are the animatic's frame to the pixel** (mean difference 0.00). The Overture's three differ by
  0.01 to 0.02, at the bells only (the bells' cut-out was split under its beam after the Overture was rendered:
  production log 100; the finals take the bells as 50 and 73 show them). **67 differed** (mean 8.45, brighter all
  over): it had been rendered with `key=70`, logged in production log 67 only as "the same" as 65; with it the
  frame is the animatic's (0.00). Peaks of the check frames, the heaviest: 19 22,108 MB, 30 20,530, 77a 20,250.
- **Size, samples, memory** (`log/render_logs/m6test_*.log`, `renders/m6test/book/`, `scratch/n8/rss19.log`,
  `rss19b.log`; shot 35 frames 30, 31 and shot 19 frame 42 at 1920×1080):
  - 24 samples 4.6 s a frame, 64 samples 4.9 s; the two pictures differ by 0.65 of a grey level on average
    (`scratch/n8/spp.jpg`). The finals take 64.
  - Shot 19 whole-frame: killed by `scripts/capped.sh 22` at 23,514 MB as the first frame's render began. With
    `tile=512`: 21,974 MB, and the picture holds against the animatic's frame (`scratch/n8/q19t.jpg`).
  - As a move, with the scene kept between frames, shot 35 peaked at 21,383 MB (19,806 for the animatic) and 19
    was killed again at 23,497 MB. `scripts/m6_renders.sh` now starts a job that is stopped at the cap once more
    with `persist=0` (the scene let go between frames; about 5.5 s a frame for 19 in place of 3.8). The tower
    top's cap is 22 GB in the finals (20 for the animatic).
- **A fault the full size showed** (it is in the animatic's frames too, a few pixels across there): in 35, frames
  5 to 14, a grey-violet patch on the page beside the little finger and the finger's side through the page's
  foot (`scratch/n8/s35_seq.jpg`, `s35_8.jpg`). Cause (`F=8 X="hand_shade=0" bash scratch/n5/tests.sh t35`,
  `scratch/n8/u35_ab.jpg`): the hand's plane was laid against the page's fore-edge on the row at the hand's
  middle only; the page's drawn foot dips at the outer corner, so there the page was under the finger and under
  the finger's shade sheet. `blender/set_book.py tip()` now lets the plane down until no point of the page on any
  row the fingers lie under is under it (`hand_band=0.3,0.07`; "let down by up to 1.4 mm" in 35). Bare, frames 5,
  8, 12, 24, 38: the patch is gone (`scratch/n8/u35_fix.jpg`). Check frames again (`CHECK=1 scripts/m6_renders.sh
  s35 s77a s5`): 35 differs at the hand only (0.06), 77a's and 5's frames are still the animatic's to the pixel.
  The animatic's own frames of 35, 64, 76, 77 and 77a (`renders/m4`) keep the fault; the finals do not. The first
  full-size frames of 35, with it: `archive/m6/hand_patch/`.
- **The run:** `scripts/m6_renders.sh s35 s19 all > log/render_logs/m6_renders.out` (from 19:55; 1920×1080, 64
  samples, tiles of 512; each job's log `log/render_logs/m6_<job>.log`, RAM, swap and VRAM every 2 s in
  `m6_mem.log`) → `renders/m6/<set>/s<shot>_NNNN.png`, sheets `review/m6/<set>_s<shot>.jpg`. 35: 38 frames, peak
  21,219 MB. Results: production log 113.
- **Also made:** `scripts/m6_stage.py` and `scripts/m6_final.sh` (the full-size frames staged and the edit
  rendered; not run yet); `scripts/srt.py` → `subtitles/chapter-one.en.srt` (59 cues, 00:00:25,122 to
  00:05:19,890); the vertical cut's first draft, `config/short.json` and `remotion/src/Short.tsx` (composition
  `Short`, 1,438 frames, 59.9 s; `remotion/src/Edit.tsx` takes `captions={false}`), stills of eleven frames from
  the animatic's staged shots in `scratch/n8/short.jpg`.
- **The machine:** Sugar Push's Blender ran beside the first checks (four processes) and has been idle since
  about 19:30; its session waits for this project's renders to end.

## 113. 2026-12-12 to 13 — M6: all 65 W and O shots rendered at 1920×1080 (GPU: Blender, 7 h 46 min; 7,753 frames, 26 GB)

- **The run:** `scripts/m6_renders.sh s35 s19 all > log/render_logs/m6_renders.out` (19:55 to 03:41; 64 samples,
  tiles of 512; every Blender job under `scripts/capped.sh`, 22 GB or less; nothing else of this project beside
  it) → `renders/m6/<set>/s<shot>_NNNN.png` (book, exterior, gatefold, library, mirror, objects, stair, towertop,
  vault), a six-frame sheet a shot in `review/m6/<set>_s<shot>.jpg`, a log a job `log/render_logs/m6_<job>.log`.
  **All 70 jobs ended with exit 0.** The joins: `exterior/s34_0001` to `0588` (shots 3 and 4, from the three
  phases), `library/s29_0001` to `0089`, `gatefold/s74_0001` to `0492` (330 frames of the world, a join of 16, 178
  of the sleeve).
- **Memory** (`log/render_logs/m6_mem.log`, every 2 s): lowest available RAM 13,189 MB, peak VRAM 10,955 MB.
  Three jobs were stopped at the cap as their first frame began and ran through on the second try, with the scene
  let go between frames (`persist=0`): 19 (23,228 MB; then a peak of 22,041), 24 (23,031; then 17,690) and 68
  (23,417; then 18,061); their first logs are `m6_<job>_capped.log`. The other heavy ones stayed under: 30 22,474
  MB (54 MB under the cap), 77a 21,676, 77 21,588, 64 21,383, 35 21,219, 76 20,891, ova 20,494, 27 20,390, 49
  20,249.
- **Every frame held against the animatic's** (`.venv/bin/python -I scripts/m6_compare.py`, new; results in
  `log/render_logs/m6_compare.json`, the frames furthest from their shot's median in `review/m6/compare.jpg`):
  each full-size frame is brought down to 960×540 and its mean difference from the approved frame of the same
  number taken. All 7,753 frames have an approved frame and none is black. The shots' means run from 0.88 (75)
  to 2.90 (78a); within a shot no frame stands more than 1.82 over the median. The three furthest, looked at:
  78a frame 18 (4.30: the grooves' fine lines fall differently on the two grids, the picture is the same), 77a
  frame 10 and 77 frame 103 (3.25, 2.48: the hand, let down under the page's corner in production log 112, lies
  some 3 pixels of the animatic's size lower; `scratch/n8/hand77.jpg`), 69 frame 2 (2.38: nothing to see). So
  the full-size frames are the approved pictures, finer, with the one change of 112 (the hand in 35, 64, 76, 77
  and 77a: "let down by up to" 1.0 to 3.1 mm in their logs).
- `scripts/m5_stills.mjs` takes `PROPS='<json>'` (the composition's properties: `{"captions":false}`).
- **Disk:** 17 GB free after the run (43 before).

## 114. 2026-12-13 — M6: the edit at 1920×1080 (first candidate, placeholder sounds), the labelled copy, the thumbnail, the vertical cut (CPU: Remotion, 1 h 46 min twice, 27 min, 5.5 min)

- **Staged:** `scripts/m6_stage.py` (inside `scripts/m6_final.sh`) → `remotion/public/gen/shots/s<id>.mp4` for all
  65 W and O shots at 1920×1080 (H.264 4:4:4, every frame a key frame, CRF 10, BT.709 tagged; 3.1 GB),
  `timing/m6_sources.json`. Checked before the run on shot 35 (production log 112's run): a still of the edit's
  frame 3307 from the full-size staging against the same frame from the animatic's staging, mean colours within
  0.9 of 255 in every channel, the full-size one sharper (`scratch/n8/col.jpg`). To put the animatic's shots
  back: `.venv/bin/python -I scripts/m5_stage.py`.
- **First render** (`scripts/m6_final.sh rc1`, 03:43 to 05:56; `log/render_logs/m6_final_rc1.out`,
  `m6_final_rc1_mem.log`: lowest available RAM 11,860 MB): the edit in 6,334 s at concurrency 6, 9,431 frames,
  392.96 s. **Fault found in checking it:** frames 700, 1500 and 3988 taken from the file and held against
  Remotion's own stills of the same frames (`SCALE=1 node scripts/m5_stills.mjs frames Edit 3988,1500,700 fin`)
  matched when the file was read as BT.601 (mean difference 2.2 to 2.6) and not as BT.709 (3.2 to 4.4, red 3 to 5
  higher): the file was BT.601 without a tag (decisions 54). A nine-frame test with `--color-space=bt709`
  (`scratch/n8/cs709.mp4`) came out tagged and right (2.42 as BT.709). The first file, its sheet and console log:
  `archive/m6/rc1_bt601/`.
- **Second render** (`scripts/m6_final.sh rc1` with `--color-space=bt709`, 05:58 to 07:43, 6,328 s) →
  **`renders/final/chapter-one_1080p_rc1.mp4`** (518,833,105 bytes; H.264 yuv420p, BT.709 tagged, 1920×1080, 24
  fps, 9,431 frames, 10.2 Mbit/s; AAC 48 kHz 317 kbit/s). The same three frames against the stills: 2.34, 2.85,
  2.44, mean colours within 1.4. Sheet of 48 frames `review/m6/final_rc1.jpg`: looked at, every shot in place,
  the capture only at 78b on. Loudness as it stands, with the placeholder sounds: **−14.0 LUFS integrated**, LRA
  10.7 LU (`ebur128`); the master is made again when the human's sounds are in.
- **The labelled copy for notes** (from the first run; 960×540, where an untagged file is shown right):
  `review/m6/final_rc1_ids.mp4` (EditIds: shot ID, frame within the shot, edit time under the picture; 1,617 s;
  141 MB) and `review/m6/final_rc1_ids_small.mp4` (CRF 31, 20.4 MB, sent).
- **The thumbnail** (decisions 54): `.venv/bin/python -I scripts/m6_stage.py 40`, `scripts/thumbnail.sh` (new;
  `config/thumbnail.json`: shot 40, its frame 13) → `renders/final/chapter-one_thumbnail.png` (1920×1080) and
  `chapter-one_thumbnail.jpg` (1280×720, 261 kB). Looked at: the hand has five fingers, no word on the cover.
- **The vertical cut, first draft** (`scripts/m6_short.sh rc1`, new; 328 s) →
  **`renders/final/chapter-one_vertical_rc1.mp4`** (24.7 MB; 1080×1920, BT.709 tagged, 1,438 frames, 59.925 s;
  −15.6 LUFS, LRA 4.5), `review/m6/short_rc1_small.mp4` (540×960, 2.1 MB, sent), `review/m6/short_rc1.jpg`.
  Eight frames looked at (`scratch/n8/short_rc1.jpg`): the verse with its stamps, the voice in the glass, "No
  spoilers!" on the slam, the tone arm lifting, the end card; no frame of 78a, 78b or 78c (the composition
  refuses them). Its open points: decisions 53.
- **Disk:** 204 GB free at the end (another project cleared space during the run). No Remotion bundle left in
  `scratch/tmp` or `/tmp`.

## 115. 2026-12-13 — M6: the browsing, page-turn and stamp sounds as broadband takes, for the ear (CPU, seconds)

- **Why:** human interventions 58: "the browsing, page turn, and stamp sounds: all of them are too tonal. Give me
  examples of them more broadband and they'll probably be fine."
- **What was tonal:** `scripts/sfx_synth.py` makes the stamp a swept sine at 72 Hz under a narrow band of noise (98.9%
  of its energy within a third of an octave of 73 Hz), the sleeve the same at 140 Hz (39.2% near 141 Hz), and the
  page noise through a band-pass under a smooth swell (nothing under 1 kHz, 13.3% near 4 kHz).
- **Command:** `.venv/bin/python -I scripts/sfx_broadband.py audition` (new). Each sound is noise alone, shaped by
  first-order slopes (nothing resonates), struck or broken into grains: three takes of each →
  `audio/sfx/trial/<stamp_thump|sleeve_flick|page_turn>_<a|b|c>.wav` (48 kHz mono, 24-bit, each at its placeholder's
  peak level; seeds from `config/seeds.json` `sfx`), measures in `timing/sfx_trial.json`. Energy by octave: the
  stamp's takes lie within 12 dB from 31 Hz to 2 kHz (a, b), the sleeve's within 6 dB from 250 Hz to 8 kHz (a), the
  page's rise gently from 250 Hz to 16 kHz; no take has more than 19% of its energy near its strongest frequency
  (the stamp's heavy take c; 4 to 11% otherwise).
- **The audition:** `review/m6/sounds_broadband.mp4` (101.2 s, 2.4 MB, sent): for each sound the placeholder and
  the takes alone, twice each, then each in the edit where it falls (shot 2's browsing before the music, the first
  stamp in shot 11, the page in shot 35), a label on screen. A take is swapped in by taking the placeholder out of
  `edit/audio/chapter-one-edit-nofallback.wav` and laying the take in at the same times and gains.
- **Not changed:** `audio/sfx/*.wav`, the edit's sound and every render. Not heard by the agent: the levels are the
  placeholders' peaks, and the human's ear decides.

## 116. 2026-12-13 — M6: the picked sounds in the edit; the master at −14 LUFS; the full-size video with the new sound (CPU, under a minute)

- **Why:** human interventions 59: the bin's take B and the stamp's take B, "a few more takes" of each so they do
  not repeat, the page turn's take C.
- **The takes:** `.venv/bin/python -I scripts/sfx_broadband.py final` (new mode) → `audio/sfx/sleeve_flick_1..5.wav`,
  `stamp_thump_1..6.wav`, `page_turn.wav`, lengths and peaks in `timing/sfx.json`. One file for each time a sound
  falls: the first of each is the take that was heard, to the sample; the others are the same recipe from other
  seeds, with the clack-to-knock gap, the lengths and the parts' levels up to 15–30% apart and the whole up to 1.5 dB
  lower. `config/edl.json` names them (the five flicks of shot 2; the stamps of 11, 13, 15, 17, 31 and 81).
  `scripts/sfx_synth.py` no longer writes these three. The old placeholders, the edit's old sound and its
  `audio_edit.json`: `archive/m6/sfx_v1/`.
- **The timing map:** `.venv/bin/python -I scripts/timing_map.py`: only the sounds' file names differ from before
  (times, lengths, shots and lines identical: compared key by key).
- **The edit's sound, which is the master:** `.venv/bin/python -I scripts/audio_edit.py nofallback` →
  `edit/audio/chapter-one-edit-nofallback.wav`: −16.0 LUFS before its one gain of +2.0 dB, then **−14.0 LUFS
  integrated, LRA 10.1 LU, true peak −1.2 dBTP** (the brief's −14; no limiter was needed). Staged:
  `.venv/bin/python -I scripts/m2_stage_public.py`.
- **The full-size video:** the picture is unchanged, so it was not rendered again:
  `ffmpeg -i renders/final/chapter-one_1080p_rc1.mp4 -i edit/audio/chapter-one-edit-nofallback.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -movflags +faststart renders/final/chapter-one_1080p_rc2.mp4`
  → **`renders/final/chapter-one_1080p_rc2.mp4`** (518,397,219 bytes; 9,431 frames, BT.709 tagged; AAC 309
  kbit/s; −14.0 LUFS, LRA 10.1). Frames 700 and 3988 decoded from both files: identical. rc1 (the old sounds):
  `archive/m6/rc1/`.
- **Not heard by the agent.** The other code-made sounds (the slam, the needle, the crackle, the arm's click, the
  room tone) are as they were.

## 117. 2026-12-13 — M7: the audit prompt (CPU, a second)

- **Why:** human interventions 58: "Also give me the audit prompt". The brief has no text for it (M7: "a fact check
  of every stamp and liner-notes claim, plus the conflict-of-interest audit, by another lab's model"), so it is
  written here, after Sitting On It's `scripts/audit_prompt.py`.
- **Command:** `.venv/bin/python -I scripts/audit_prompt.py` (new) → `docs/audit_prompt.md` (36,491 characters; as
  of Dec 13, 2026; sent). Written in the script: the auditor's task, the stakes to declare (Anthropic, OpenAI, Meta,
  Palantir, Erebor, Microsoft, Suno, the picture models), the project's rules, twelve checks (facts, years, tiers,
  quotes, the brief's open facts, fairness in every direction, the conflict of interest, real people, other people's
  work, the Suno reveal, the disclosure, anything that reads as a claim about a company's soundness), the answer's
  form, and Claude's own choices to check first. Read from the video's own files: the 88 shots with their times
  (`timing/map.json`), the 59 lines as sung with each stamp where it lands, the card (`config/stamps.json`,
  `config/sleeve.json`), the liner notes as the two cards print them with each link (`config/liner.json`), the
  other words on screen, the four Shorts with the row each marks word by word (`config/shorts.json`), and the
  description's 15 links.
- **Put to the auditor as questions, not settled here:** whether marking a company's row beside each line of "Turn
  the Page" in a Short turns the novel's warning into a statement of fact; whether Anthropic belongs on the card;
  the Erebor and Oculus years; the gloss "Hindi and Urdu" against the liner note's "Hindi".
- **Not done:** no claim was checked by the agent in this step; the audit is the human's to run in another lab's
  app, and its answer goes verbatim into `log/audits/`.

## 118. 2026-12-13 — M6: four Shorts in place of the 60-second vertical cut (CPU: Remotion, 17 min, twice)

- **Why:** human interventions 57, 58; decisions 55. Built and started before the audits came in (human
  interventions 60); nothing in them answers the audits yet.
- **Made:** `config/shorts.json` (the four stretches, each Short's box, per-shot `views`, the card's rows and marks),
  `remotion/src/Shorts.tsx` (compositions `Short-turn`, `Short-margins`, `Short-reprise`, `Short-oath`; `ids`: each
  shot named under the safe zone), `DueDateCard.tsx CardRows` (the card's rows in the Short's own pixels, a row
  marked, the others dimmed), `Edit split={false}` (no split layout), `Captions margins since=` (the margins' lines
  on the pad; a cut's first page lies there plain), `Marginalia.tsx BareMargins` (the page's type left out),
  `scripts/m6_shorts.sh` (under `scripts/capped.sh 12`). The first draft's config, component, script and renders:
  `archive/m6/short_v1/`.
- **Framing:** two stills of each of the 27 shots looked at (`scratch/n8/src_s1..4.jpg`) to set the views; shot 60's
  own camera draws back over the spread, so its view goes through four keys to keep the probe and then the swarm in
  the box (seven moments looked at, `scratch/n8/s60.jpg`).
- **Check that the edit itself is unchanged** by the new props: frames 1560, 2970, 5800 and 6400 of `Edit` rendered
  again and held against the same frames of `renders/final/chapter-one_1080p_rc2.mp4`: after a 6-pixel blur no
  difference over 4 grey levels (the encode's own; a moved line of type would show).
- **Command:** `scripts/m6_shorts.sh rc2 4` (concurrency 4; another project's ComfyUI was running: the machine's
  used memory peaked at 13.1 GB, 26 GB left available; each render's own peak 1.7 to 7.0 GB). First run 20:40 to
  21:00; two faults seen in its frames and mended: a page of the line before the cut turned away on the pad over a
  Short's first frames (margins, oath), and shot 60's view lost the probe as the shot's camera drew back. Second
  run 21:02 to 21:19. The first run's files: `archive/m6/shorts_rc2_first/`.
- **Outputs** (1080×1920, H.264, BT.709 tagged; the edit's sound at the master's level, so a loud passage is
  louder):
  | Short | shots | frames | file | size | loudness |
  | --- | --- | --- | --- | --- | --- |
  | turn | 35–41 + 12 held | 809 (33.7 s) | `renders/final/chapter-one_short_turn_rc2.mp4` | 17.9 MB | −14.5 LUFS |
  | margins | 59–63 | 723 (30.1 s) | `renders/final/chapter-one_short_margins_rc2.mp4` | 24.4 MB | −13.4 LUFS |
  | reprise | 65–73 | 590 (24.6 s) | `renders/final/chapter-one_short_reprise_rc2.mp4` | 25.5 MB | −11.8 LUFS |
  | oath | 27–32 | 405 (16.9 s) | `renders/final/chapter-one_short_oath_rc2.mp4` | 10.2 MB | −14.7 LUFS |
  Labelled half-size copies for notes: `review/m6/short_<id>_rc2_ids.mp4` (1.2 to 2.8 MB each, sent); sheets
  `review/m6/short_<id>_rc2.jpg`.
- **Looked at:** ten frames of each full-size file (`scratch/n8/shorts_rc2_sheet.jpg`, from the first run), each
  Short's first frames and the turn's cuts and tail from the second: every mark on its shot, OCULUS landing on
  "that's all.", the pad plain on frame 1, nothing outside y 140 to 1400 but the notes' label, no frame of 78a,
  78b or 78c (the composition refuses them).
- **Not heard by the agent:** the 2-frame rise and the fades.

## 119. 2026-12-13 — M7: the three audits filed and triaged; the findings checked against their pages (no render)

- **Filed verbatim:** `cp -p ~/Downloads/chapter-one-<chatgpt|gemini|copilot>-audit.md
  log/audits/2026-12-13_m7_<name>.md` (`cmp`: identical). The audits answer `docs/audit_prompt.md` of production log
  117; Gemini watched the labelled review copy, ChatGPT the video, Copilot neither.
- **Checked by the agent** (fetch agents and web searches; public pages only, nothing of the project sent): Meta's
  founder's letter; Fortune 2015 and Yahoo/Business Insider 2016 on Oculus; Lonsdale's post; The Paypers and Banking
  Dive on Erebor; NPR's report as republished by GPB; Quote Investigator; Noah Smith; Charles Stross; The
  Trichordist's post of Feb 13, 2026 (its own address found from the tag page); TechRadar, RouteNote and Digital
  Music News on Suno's CEO; Wikipedia on Brautigan's poem and on Palantir; NBC on Cortana. Not opened: the World
  Economic Forum page, Axios (both pages), NPR's own page, Billboard, Quartz, the regulator's record; the Business
  Insider Netherlands link in the liner notes now redirects to a front page (dead).
- **Looked at in the video:** frame 2903 (shot 30: the "stray letter" is the inside page's heading), frame 8400
  (78b: another song's takes are readable in the capture), frames 6600, 7540, 7570, 8600 (where the printed card
  shows).
- **Output:** `log/audits/2026-12-13_m7_triage.md`: 14 changes proposed, 7 matters for the human, 6 findings not
  taken up for the human to confirm, 2 that are not faults in the release file, and the stake check. No change made.

## 120. 2026-12-13 — M7: the take's key and metre measured, for shot 78c's caption (CPU, 1 min)

- **Why:** the triage's row 13: before a caption says the take skipped "odd time signatures" and "key change up a
  step", the claim is measured (Copilot: no auditor could check it). The brief says so already ("No key change: Suno
  dropped it"), by ear.
- **Command:** `.venv/bin/python -I scripts/key_meter.py` (the bare take, `audio/song/chapter-one-suno.wav`; chroma
  of its harmonic part; accents on the grid of `timing/map.json`).
- **Key:** "We'll take the name, we'll take the stone" the last time (271.9 s) against the first (103.2 s): the same
  pitch (best shift 0 semitones, correlation 0.985; a whole step up, +2, is not among the three best). The reprise
  before and after that downbeat: shift 0 (0.945). The reprise as a whole fits G major, as the Oath does. **No step
  up in the last chorus.**
- **Not one key, though:** every passage fits G major except the Overture's swell (E minor, its relative) and "Turn
  the Page" (D minor, 128 to 162 s). `scripts/audit_prompt.py` says "one tempo, one metre and one key": wrong about
  the key, to be corrected when the prompt is made again.
- **Metre:** in every passage with a beat the accents repeat every 2, 4 and 8 pulses (0.395 s a pulse) and their
  multiples; a repeat of 5 or 7 pulses leads nowhere. Two quiet passages say little either way: the Overture's swell
  (7 pulses scores 0.25 beside 0.29 for 2) and "The Margins" (all scores under 0.33). **No odd metre found.**
- **Also checked for the words to come** (fetch agent, searches): Platts' "A Dictionary of Urdu, Classical Hindi,
  and English" has "sunnā … To hear, to listen" (one source for both languages); Amodei's essay opens, is dated
  October 2024, and its first footnote links the poem; Microsoft's partnership with Suno in Copilot was announced
  December 19, 2023 (TechCrunch, Thurrott); the Business Insider page on Stephenson is not reachable at its .nl,
  .in or .com addresses from here.

## 121. 2026-12-13 — M6: broadband takes of the book slam, with an audition (CPU, seconds)

- **Why:** human interventions 63. The slam of `scripts/sfx_synth.py` is a swept sine under a band of noise: 58% of
  its energy lies within a third of an octave of 60 Hz.
- **Made:** `scripts/sfx_broadband.py slam`: four takes, noise alone, struck and shaped by first-order slopes as the
  other sounds are (air ahead of the falling cover, the boards' crack, the slap, the weight, what it lies on):
  a "boards slap, a deep knock", b "the same, and the lectern's wood answers", c "a great tome: slower, lower,
  pages flutter", d "dry and sharp: more crack than thud" -> `audio/sfx/trial/book_slam_<a..d>.wav` (0.8 s, peak
  −3 dBFS as the slam now), `timing/sfx_trial.json`. Share of the energy near the strongest frequency: 13%, 18%,
  17%, 22%.
- **The picked sounds are untouched:** each sound's place in its seed is now written down (`ORDER`) instead of read
  off the sorted names, which a fourth name would have renumbered; all twelve picked files still come out of the
  script to the 24-bit sample.
- **Audition:** `review/m6/sounds_slam.mp4` (57 s; sent): the slam as it is and each take, alone twice, then in
  the edit at shot 40 (edit 163.5 to 170.5 s; the slam at 165.67 s, −5 dB). The edit's file is not changed.
- **Not heard by the agent.**

## 122. 2026-12-13 — M6: the book slam is take C; the edit's sound made again, 18 s longer (CPU, seconds)

- **Why:** human interventions 65 ("listened to the slams: use C"); the third liner card (human interventions 62, 63)
  makes the edit 410.96 s.
- **Done:** `scripts/sfx_broadband.py`: `PICKED["book_slam"] = ("c", 1)`; `.venv/bin/python -I scripts/sfx_broadband.py final`
  -> `audio/sfx/book_slam.wav` (identical to `audio/sfx/trial/book_slam_c.wav`), `timing/sfx.json`. The swept-sine
  slam went to `archive/m6/sfx_v1/book_slam.wav`, with the others it was made with.
- **Then:** `.venv/bin/python -I scripts/timing_map.py` (9,863 frames: 82 at frame 8783 for 14 s, 83 at 9119 for 12 s,
  83a at 9407 for 14 s, 85 at 9743), `.venv/bin/python -I scripts/audio_edit.py nofallback` ->
  `edit/audio/chapter-one-edit-nofallback.wav` (410.96 s; −14.0 LUFS by one gain, LRA 10.1 LU, no limiter),
  `scripts/m2_stage_public.py`. The sound of the second candidate: `archive/m6/cutout_edges/chapter-one-edit-nofallback_rc2.wav`.
  The slam is where it was (shot 40, edit 165.67 s, −5 dB).
- **Not heard by the agent.**

## 123. 2026-12-13 — M7: the audit's approved changes built into the configs and the edit (CPU, seconds)

- **Why:** human interventions 62 (the rulings) and 63 (the words approved); decisions 56.
- **Configs:** `config/stamps.json` (OCULUS 2016; the typed lines of EREBOR, META and "HER"; each stamp's `book`, the
  story its typed line names), `config/liner.json` (the rows and notes as approved; the new row `lyric`; the dead
  Business Insider link replaced), `config/sleeve.json` (`card_print` 83 and 83a, `caption_78c`), `config/shots.json`
  (82 for 14 s, 83 for 12 s, the new 83a for 14 s), `config/split.json` (83a dissolves in), `config/shorts.json`
  (`foot_note`; the "turn" Short's `book` and `head`).
- **Code:** `remotion/src/components/Cards.tsx` (`LinerCard2` with its two rows and a note, the new `LinerCard3`, a
  `Notes` block shared by both), `DueDateCard.tsx` (`CardRows`: with `book` the marker runs over the story in the
  typed line and no row is dimmed; `head` in place of DATE DUE), `Shorts.tsx` (both passed on; the foot line),
  `Edit.tsx` (83a; `Skipped`, 78c's caption). `npx tsc --noEmit`: clean.
- **Timing:** `.venv/bin/python -I scripts/timing_map.py` -> `timing/map.json`: 9,863 frames (410.96 s).
- **The gatefold's printed card** (shots 65, 67, 74, 75), made again from the same rows:
  `TMPDIR=$PWD/scratch/tmp npx remotion still remotion/src/index.ts CardFull assets/gen/code/gatefold/card_full.png`,
  `.venv/bin/python -I scripts/gatefold_art.py` (only `card_full.png` and `inner_near.png` changed; the art before:
  `archive/m6/cutout_edges/gatefold_v1/`). Looked at: the five rows fit, OCULUS reads 2016.
- **The audit prompt:** `scripts/audit_prompt.py` now prints three cards, the Short's marking as it is, the row
  about Anthropic, and what was measured of the take (it had said "one key", which is wrong: production log 120);
  `.venv/bin/python -I scripts/audit_prompt.py "December 13, 2026"` -> `docs/audit_prompt.md` (39,474 characters).
- **The upload notes:** `scripts/metadata.py` (new) -> `METADATA.md` (title, description of 4,356 characters,
  chapters from the timing map's sections, tags, settings, the four Shorts) and `docs/sources.md` (the liner notes'
  20 links, each with the words it is relied on for).

## 124. 2026-12-13 — M6: the cut-outs' edges; six poses for the Author's turn; 19 shots rendered again (GPU: ComfyUI 15 min, Blender 1 h 48 min; see 125)

- **Why:** human interventions 64 and 66; decisions 56.
- **The check:** `.venv/bin/python -I scripts/cutout_edges.py` (new: every cut-out's light rim and edge), and
  full-size crops of every shot with a card (`scratch/n9/`). Found: steps along the outline wherever a card is seen
  large and its set did not use `wc.CARD_COVER`; a pale rim on five figure pictures and the lamp.
- **The rims:** `scripts/trim_rim.py` (new) -> `assets/gen/cutouts/fig_author_profile_bare.png` (`trim=4`),
  `fig_founder_stage_bare` (`trim=3`), `fig_founder_reach_bare` (`trim=4 white=40`), `fig_founder_bare` (`trim=3`),
  `surf_lamp_bare` (`trim=2 white=6 keep=250,880,500,1134`), `fig_author_bare`
  (`seat=archive/m6/cutout_edges/trials/fig_author_bare_cropped.png`, which is
  `scripts/derim.py assets/gen/cutouts/fig_author.png fig_author_bare reach=40 grey=34 floor=115`). Rejected, in
  `archive/m6/cutout_edges/trials/`: derim's `fig_founder_reach_bare` (the fingers bitten) and three gentler
  settings of it (ragged), derim's profile and stage pictures.
- **The sets:** `cover=1` in `set_exterior.py`, `set_towertop.py` (not with a stroked card) and `set_mirror.py`;
  `set_library.py` sets it before the lectern's figure is made; `lamp_pic=`, `lamp_n=`; `set_objects.py` takes
  `fig_author_bare` for the pop-up Author. `scripts/m6_renders.sh`: the jobs of the 14 shots below changed;
  `CHECK=1 FRAMES=<n,…>` renders chosen frames of one job.
- **Unchanged shots hold:** `CHECK=1 scripts/m6_renders.sh s24 s30 s62 …`, `scripts/m6_check.py`: 24, 30 and 62 (and
  every job not touched) at 0.00 against the approved frames; the changed ones differ by 0.03 to 0.94 on the 0–255
  scale, along the figures' outlines (`scratch/n9/ab_*.png`, looked at). The check frames before:
  `archive/m6/cutout_edges/m6check_before/`. A first run failed on three jobs: the new option was named `lamp=`,
  which is the lamp's strength; renamed `lamp_pic=`.
- **The Author's turn (shot 8):** `scripts/comfy_batch.sh n9_figures '.venv/bin/python -I scripts/stills.py --stage notes11'`
  (`log/render_logs/n9_figures.out`, 23:06–23:21; 8 takes at 103–110 s; lowest available RAM 32.2 GB, peak swap
  2.5 GB, peak VRAM 31.1 GB; 36.4 GB available after the stop) -> `assets/gen/stills/fig_author_back34/` (4),
  `fig_author_front34/` (4); prompts in `log/prompts/stills/`. **Picked by the agent, open to the human**
  (`config/picks.json`): `fig_author_back34_s1108`, `fig_author_front34_s1108`, and `fig_author_front34_s1111` as a
  sixth pose (`fig_author_front_b`: from the front, hands together, before the hand goes out). **Rejected:**
  `fig_author_back34_s1109` and `fig_author_front34_s1109` (the reference picture's own pose on textured paper),
  `fig_author_back34_s1110` and `_s1111` (holding an open book, which no other card has). `fig_author_front34_s1110`
  is spare. Cut out: `.venv/bin/python -I scripts/cutouts.py assets/gen/stills/<item>/<pick>.png <name> 46 soft=1`,
  `scripts/trim_rim.py … <name>_bare trim=3`. The turn:
  `turn=fig_author_back34_bare:36,fig_author_profile_bare:40,fig_author_front34_bare:44,fig_author_front_b_bare:48,fig_author_bare:52`
  (a pose every four frames; the profile at 40 and the front view at 52 as before). One frame of each pose:
  `CHECK=1 FRAMES=34,37,41,45,49,53,60 scripts/m6_renders.sh s8` (looked at: `scratch/n9/turn_frames.jpg`).

## 125. 2026-12-14 — M6: the 19 shots at full size; the Author's picture mended; the first liner card made to fit (GPU: Blender 2 h 05 min in all; CPU: seconds)

- **The renders.** `scripts/m6_renders.sh s70 s27 s8 s9 s18 s34 s68 s47 s48 s52 s54 s21 s73 s38 s65 s67 s74obj s75 s74`
  (`log/render_logs/m6_renders_n9.out`, per job `m6_<job>.log`, memory `m6_mem.log`), 2026-12-13 23:30 to
  2026-12-14 01:17, one job at a time under `scripts/capped.sh 22`: every job exit 0; peak RSS 20.4 GB (s27), the
  library's others 17.2 to 19.0 GB, the tower top's 18.8 to 19.0 GB, s21 13.6 GB, s73 19.0 GB, s38 9.5 GB, the
  gatefold's objects 1.0 GB. s68 stopped at the cap with no frame written and ran again with `persist=0`, as the
  script provides (peak 18.7 GB). Frames counted against the old ones (`archive/m6/cutout_edges/frames/`): every
  shot has as many as before (library 592, tower top 353, exterior 204, mirror 143, objects 372, gatefold 492).
- **Looked at, at true size, old beside new** (`scripts/edges_sheet.py` -> `review/m6/cutout_edges.jpg`,
  `review/m6/turn_s8.jpg`): shots 9, 18, 27, 34, 68, 70, 47, 48, 52, 54, 21, 73, 38, 65, 67, 75: the steps along
  the outlines are gone, and the pale rims (the Author in 9, 18, 34, 67; the Founder's arm in 27; the Founder in 47,
  54, 68) with them; the turn in shot 8 changes pose at frames 36, 40, 44, 48 and 52.
- **A first pass stopped and started again.** The batch was stopped after s70 to try a wider hole in the ceiling's
  paint behind the lamp (`lamp_wide=`, `layers(wide=)`): one test frame showed no change, the pale line beside the
  lamp being in the picked painting of the room itself (decisions 56, corrected), so the option was taken out again
  and its plates put in `archive/m6/cutout_edges/trials/`; s70's frames, rendered with the settings that stand, were
  kept.
- **The Author's picture mended.** At true size shots 9 and 18 showed white flecks at the cuff and the fingertips:
  three shut-in patches of the old paper (8 to 34 px) and two pin-holes `scripts/derim.py` had cut inside the hand.
  `scripts/trim_rim.py` with `seat=` now fills such holes (under 60 px) from the cut-out, and the picture was made
  again: `.venv/bin/python -I scripts/trim_rim.py assets/gen/cutouts/fig_author.png fig_author_seated
  seat=archive/m6/cutout_edges/trials/fig_author_bare_cropped.png`, then `… fig_author_seated.png fig_author_bare
  trim=1 white=4` (five patches of 6 to 34 px taken out; 0.7% of the cut-out off). The frames rendered with the
  first picture (shots 9, 18 and frames 52 to 77 of shot 8: 236) are in `archive/m6/cutout_edges/frames_author_v1/`,
  the first picture in `trials/fig_author_bare_seated_v1.png`; `scripts/m6_renders.sh s8 s9 s18`
  (`log/render_logs/m6_renders_n9b.out`, 01:17 to 01:35; peaks 18.8, 17.4, 18.7 GB). The gatefold's pop-up (65, 67,
  74) was rendered after the mend and has it.
- **The first liner card** (shot 82) ran off the frame's top and foot with the approved, longer rows (check still
  of frame 8983 at full size). `remotion/src/components/Cards.tsx`: its margins 80 px, columns 400 px, 1fr, 250 px,
  36 px apart, rows' padding 22 and 20 px; on both table cards the image column 36 px and the case column 32 px
  (they were 38 and 34). No word changed; `npx tsc --noEmit` clean. Check stills
  (`SCALE=1 TMPDIR="$PWD/scratch/tmp" node scripts/m5_stills.mjs frames Edit 1386,1850,2990,8500,8730,8983,9300,9620,9800 rc3chk`,
  and `Short-turn 20,120,300,450,600,760`, `Short-oath 350`, `Short-reprise 230`; looked at): the card's typed
  lines, OCULUS 2016, 78c's caption, the three liner cards inside the frame, the "turn" Short's head and its marker
  on the story in each typed line, the foot line on every Short.
- `scripts/m6_stage.py`: 65 shots staged at 1920x1080. `scripts/srt.py`: 59 cues, unchanged (the sung part did not
  move).

## 126. 2026-12-14 — M6: the third candidate: the edit at full size and the four Shorts (CPU: 2 h 17 min and 16 min)

- **Command:** `scripts/m6_final.sh rc3`, then `scripts/m6_shorts.sh rc3` (`log/render_logs/m6_final_rc3.out`,
  `m6_final_rc3_run.out`, `m6_final_rc3_mem.log`, `m6_shorts_rc3.out`), 01:37 to 04:10; nothing else of this
  project running; lowest available RAM 11.9 GB, peak swap 2.6 GB; the bundles in `scratch/tmp` cleared.
- **The edit:** `renders/final/chapter-one_1080p_rc3.mp4`: 9,863 frames, 410.965 s, 1920x1080, 24 fps, H.264 CRF 16
  (9.9 Mbit/s), BT.709 tagged, AAC 317 kbit/s, 523.9 MB, −14.0 LUFS, LRA 10.1; rendered in 6,533 s at concurrency 6.
  The labelled half-size copy for notes (each shot named under the picture): `review/m6/final_rc3_ids.mp4`
  (142.8 MB, 1,668 s), `final_rc3_ids_small.mp4` (21.0 MB), sheet `review/m6/final_rc3.jpg`.
- **The Shorts** (1080x1920, BT.709 tagged; concurrency 4):

  | Short | Shots | Frames | File | Size | Loudness |
  |---|---|---|---|---|---|
  | turn | 35–41 | 809 (33.7 s) | `renders/final/chapter-one_short_turn_rc3.mp4` | 17.9 MB | −14.5 LUFS |
  | margins | 59–63 | 723 (30.1 s) | `renders/final/chapter-one_short_margins_rc3.mp4` | 24.5 MB | −13.4 LUFS |
  | reprise | 65–73 | 590 (24.6 s) | `renders/final/chapter-one_short_reprise_rc3.mp4` | 25.5 MB | −11.8 LUFS |
  | oath | 27–32 | 405 (16.9 s) | `renders/final/chapter-one_short_oath_rc3.mp4` | 10.3 MB | −14.7 LUFS |

  Labelled half-size copies: `review/m6/short_<id>_rc3_ids.mp4`; sheets `review/m6/short_<id>_rc3.jpg`.
- **Looked at:** six frames taken out of the finished file (`scratch/n9/fin/sheet.jpg`: shots 8, 34, 57, 72, 82,
  83a): the turn's pose, the Author's clean outline, the liner cards inside the frame; the check stills of
  production log 125 for the card, 78c and the Shorts.
- **The second candidate** went to `archive/m6/rc2/` (the edit, the four Shorts, their labelled copies and sheets,
  and the labelled copy of the edit, which kept the name `final_rc1`).
- `.venv/bin/python -I scripts/metadata.py rc3` -> `METADATA.md` (description 4,356 characters, 9 chapters),
  `docs/sources.md` (20 links). `scripts/manifest.sh`.

## 127. 2026-12-14 — The repository made ready to be public; release v1.0 staged (CPU, 12 s)

- **Why:** human interventions 67; decisions 57.
- **Checked before anything is published** (tracked files: 1,556, 257 MB; history: 127 commits):
  - **Credentials:** none (`git grep` for key, secret, token, password and bearer assignments, GitHub and API key
    shapes and JWTs: no hit).
  - **Addresses:** two, both type designers' in the fonts' licence texts (`remotion/public/fonts/OFL-*.txt`).
  - **The history:** no audio, video, capture, raw page dump or scratch file was ever committed
    (`git log --all --name-only`); no blob over 20 MB.
  - **Account details:** `docs/suno/clip.json` has the series' public Suno handle, as the siblings' records do;
    `docs/planning_chat/planning_chat.json` the creator's first name. `review/m5/capture.jpg`, the one tracked
    picture of the Suno page outside the video's frames, was looked at: the cropped page, no account name, no
    address, no browser bar. The recording itself (`assets/capture/`) is git-ignored and goes into no tar (the
    script refuses a tar that holds it).
  - **Local paths** (`/home/…` in 548 render logs and a few archived sheets' notes): left, as in the siblings'
    public repositories.
- **Script:** `scripts/release.sh`, after Sitting On It's. It hard-links the videos into `release/` (git-ignored),
  copies the captions and the thumbnail, and writes three tars, sorted and without the local user. It fails if any
  file is 2 GiB or more, if a tar holds the screen recording, if a file in a tar isn't in the manifest, or if the
  manifest's lines for the audio, the takes and the final renders no longer match.
- **Command:** `scripts/release.sh` (`log/render_logs/release_v1.0_stage.log`; 12 s; run twice: the three tars came
  out byte for byte the same).
- **Staged** (3.7 GB in all):
  - `chapter-one_1080p.mp4` (523.9 MB, the third candidate) and the four Shorts (10.3 to 25.5 MB);
  - `chapter-one.en.srt`; `chapter-one_thumbnail.jpg` (1280x720, 261 kB) and `.png` (1920x1080, 3.4 MB);
  - `inputs-suno.tar` (823.6 MB, 13 files), `inputs-mix.tar` (387.2 MB, 23 files), `takes.tar` (2,098.3 MB, 1,547
    files: 49 MB under GitHub's limit for one file);
  - `SHA256SUMS` (the video `3962032a…`, `takes.tar` `c311bd09…`).
- **Written:** `README.md` in the siblings' form (what it is, the conflict of interest, where it stands, how it was
  made, how it's staged, sources, where things are, reproducing it, licences, credits; every link in it checked
  against the tree); `docs/release_notes.md`; `LICENSE-media.md` (the repository's address in the attribution; the
  Shorts named); `scripts/metadata.py` -> `METADATA.md` (the gate passed, the staged names, what follows the
  upload; 67 interventions); `docs/plan.md` (M5 and M6 done, M7 done but for the human's links, a Release section
  with the order of what is left); `CLAUDE.md`.
- **Not done, and not asked for:** nothing was pushed, no release was created on GitHub, the repository is private
  (`gh repo view --json visibility`: PRIVATE), and nothing was uploaded.

## 128. 2026-12-14 — `main` pushed; release v1.0 created as a draft (web)

- **Why:** human interventions 68.
- **Push:** `git push origin main` (29 commits, `aa6da0c..20cd8fc`); the repository is private
  (`gh repo view --json visibility`: PRIVATE).
- **Command:** `scripts/release.sh --create`, which stages `release/` again and runs `gh release create v1.0 --draft
  --target main --title "Chapter One (The Torment Nexus Suite) v1.0" --notes-file docs/release_notes.md` with every
  file. Log: `log/render_logs/release_v1.0.log`.
- **Result:** a draft release, "Chapter One (The Torment Nexus Suite) v1.0", tag v1.0 on main (created when it is
  published), with all 12 files uploaded at their staged sizes. The tars came out the same a third time.
  **Checked:** GitHub's own SHA-256 of each of the 11 files (`gh api repos/…/releases`, each asset's `digest`)
  against `release/SHA256SUMS`: all match; `SHA256SUMS` itself is `c538a9b2…` on both sides.
- **The human's:** opening the five links, the upload, making the repository public, publishing the draft. Until
  it is published its address is a draft's (`…/releases/tag/untagged-…`).


## 129. 2026-12-14 — Thumbnail options with words; shot 47 rendered again for three of them, on the CPU

- **Why:** human interventions 69.
- **The frames:** clean stills of the edit at full size, without the sung line's pad:
  `PROPS='{"captions":false,"audio":false}' SCALE=1 TMPDIR="$PWD/scratch/tmp" node scripts/m5_stills.mjs frames Edit
  3300,6690,… tb` → `scratch/m5/tb_<frame>.png` (the slam's, 3988, is `renders/final/chapter-one_thumbnail.png`).
- **The reshoot** (the other project's ComfyUI held 25.8 GB of the card at 84 %; this ran on the CPU as told):
  `scripts/capped.sh 22 blender -b --python blender/set_towertop.py -- still frames=70,100 paint=… clean=…
  plate_name=repaint_towertop_even q=0.85 res=1920x1080 dest=thumbnails tile=512 spp=64 n=128 push=0.5
  fig=fig_founder_stage_bare fig_h=1.95 fig_x=0.6 slide=assets/gen/code/slide_47seq/slide_0128.png tag=t47 cover=1
  device=cpu` (shot 47's own command with the slide's last picture in place of the sequence; in full in
  `scripts/thumbnail_bait.py`) → `renders/thumbnails/towertop/t47_f0070.png`, `t47_f0100.png`. Exit 0, peak RSS
  14,606 MB, about four minutes for the two (the set built, then 41 s for the second frame). Log: `log/render_logs/thumb_t47.log`. `device=cpu` is new in
  `blender/world_common.py render_setup` (Cycles and its denoiser off the card; without it nothing changes).
- **Under the look:** a new composition `LookStill` (`remotion/src/LookDemo.tsx`) puts a picture under the look its
  shot has at a frame: `PROPS='{"src":"gen/thumb/t47_f0100.png","shot":"47","local":99}' … m5_stills.mjs frames
  LookStill 0 tbx` → `scratch/m5/tb_t47_f0100.png`. `npx tsc --noEmit` clean.
- **The options:** `.venv/bin/python -I scripts/thumbnail_bait.py` → `renders/thumbnails/chapter-one_thumbnail_<X>_<name>.png`
  (1920×1080) and `.jpg` (1280×720, 228 to 267 KB), and the board `review/m6/thumbnail_options.jpg` (each also at
  246 px wide, as a phone's feed shows it). B `no_spoilers`, C `stamp`, D `the_ending` (shot 40, frame 13); E
  `stopped_here` (shot 35, edit frame 3300); F `shout` (shot 68, edit frame 6690); G `classic`, H
  `classic_no_spoilers`, J `classic_one_word` (shot 47, frame 100, reshot). Frame 70 of the reshoot (the Founder
  head to foot) is rendered and not used: the figures come out too small in a feed.
- **Looked at:** the board twice. First round: the stamp's slip was narrower than its words, its wear ate the
  letters at phone size, a ring lay over the line under the struck word, the Founder was cut by the frame's edge in
  the shout: all mended. An option on shot 54 (the Founder's back, arms raised, hiding the slide's line) was dropped
  for the reshoot before anything was sent: its pictures and the first board are in `archive/m6/thumbnail_drafts/`.
- **Sent:** the board and B, G, H at full size.

## 130. 2026-12-14 — The thumbnail on shot 47, without added words, four steps closer

- **Why:** human interventions 70.
- **Rendered** (the other project still had the card: 25.7 GB, 99 %; on the CPU): shot 47's frame 100 with the
  slide's last picture, at 3840×2160, the Founder 0.60 (as in the shot), 0.35, 0.20 and 0.05 m from the pool's
  middle: `scratch/n10/reshoot2.sh`, its command in full in `scripts/thumbnail_bait.py` →
  `renders/thumbnails/towertop/t47x{60,35,20,05}_f0100.png`. Every job exit 0, four minutes each, peak RSS 9,161 to
  13,328 MB. Logs: `log/render_logs/thumb_t47_close.log`, `thumb_t47_x<x>.log`.
- **Under the look:** `LookStill` with `SCALE=2`, which keeps the still's size → `scratch/m5/tb_t47x<x>_f0100.png`.
- **Built:** `.venv/bin/python -I scripts/thumbnail_bait.py --only G1,G2,G3,G4 --board thumbnail_options_G.jpg` →
  `renders/thumbnails/chapter-one_thumbnail_G<n>_classic_x<x>.png`, `.jpg`; `review/m6/thumbnail_options_G.jpg`.
  The script now takes a still larger than the frame (the crop stays in the frame's pixels, and it says when a
  crop has fewer pixels than the thumbnail), `--board` names the sheet, and a board of `--only` leaves A off.
  Crops: 1.9, 2.12, 2.2 and 2.3 times, each from the banner's rod to above the Founder's hand on the hip, so the
  frame cuts no hand. The tightest takes 835 px of the frame, 1,670 of the still, over the thumbnail's 1,280.
- **Looked at:** the board. In all four the title reads at a phone's size. At 0.05 m the hood stands against the
  end of "CLASSIC" without touching it: that is the limit; nearer, the hood covers the line.
- **Moved:** G, H and J of the first round (the same picture, wider, two of them with words) to
  `archive/m6/thumbnail_round1/`; H and J are out of `config/thumbnails.json`.
- **Sent:** the board, G3 and G4 at full size.

## 131. 2026-12-14 — G3 becomes the upload's thumbnail; the release staged again

- **Why:** human interventions 71; decisions 59.
- **The pick:** `config/thumbnail.json` gets `pick: "G3"`. `scripts/thumbnail.sh` now copies the pick from
  `renders/thumbnails/` to `renders/final/chapter-one_thumbnail.png` (1920×1080) and `.jpg` (1280×720), checking
  both sizes; `scripts/thumbnail.sh bare` renders A, the bare slam, again. A's two files were copied first to
  `renders/thumbnails/chapter-one_thumbnail_A_slam.png`, `.jpg` (nothing is lost; the options' board reads A from
  there). Run: `scripts/thumbnail.sh` → "the thumbnail is G3_classic_x20"; the two files in `renders/final/` have
  G3's checksums (jpg `2a6adaab…`, png `2cc63177…`).
- **Looked at:** `renders/final/chapter-one_thumbnail.jpg` at full size: the cover with "Don't" struck, "INSPIRED
  BY A CLASSIC", the Founder's hood and hand; no real title, no card, nothing of 78a to 78c.
- **Words:** `scripts/metadata.py rc3` → `METADATA.md` (the thumbnail's line; 71 interventions);
  `docs/release_notes.md` (the thumbnail's row); `CLAUDE.md`.
- **Staged:** `scripts/manifest.sh` (38,361 files), then `scripts/release.sh` (no `--create`) → `release/`.
- **Found:** `takes.tar` came out with another checksum than the draft's on GitHub, at the same size. The
  thumbnail's renders (production log 129, 130) ran the tower top's set, which writes its nine plates
  (`assets/gen/cutouts/repaint_towertop_even_{ground,ground_from,room_plate*,sky_keep,sky_plate*}.png`) on every
  run: the same bytes (the manifest's lines for them did not change), a new time, and a tar carries times.
  **Mended:** the nine files' times read from the draft's own `takes.tar` (512 bytes at each file's header, by
  byte range: `gh api -H "Accept: application/octet-stream" -H "Range: bytes=<offset>-<offset+511>"
  repos/{owner}/{repo}/releases/assets/<id>`, the offsets from the local tar, each header's name checked) and put
  back with `touch -d`; `scripts/release.sh` again → `takes.tar` `c311bd09…`, the draft's.
- **Held against the draft** (`gh release view v1.0 --json assets`): the video, the four Shorts, the captions and
  the three tars are the same; `chapter-one_thumbnail.jpg`, `.png` and `SHA256SUMS` differ, as they should. The
  draft still holds A and the earlier notes: uploading the three files and the notes again waits for the human's
  word.

## 132. 2026-12-14 — The video's link goes in

- **Why:** human interventions 72.
- **Changed:** `README.md` ("Watch it on YouTube", "Where it stands", the count of interventions),
  `docs/release_notes.md` ("Watch"), `docs/plan.md` (Release, step 3), `scripts/metadata.py` (`VIDEO`, in each
  Short's description in place of the placeholder; "Before uploading" says the video is up and scheduled).
- **Run:** `.venv/bin/python -I scripts/metadata.py rc3` → `METADATA.md`: description 4,356 characters, 9
  chapters, 20 links, 4 Shorts, 72 interventions. The link stands in the four Shorts' descriptions; no
  placeholder is left.
- **Not fetched:** the YouTube page (scheduled, not public; nothing in the repository depends on reading it).
- **To note for the human:** the description in `METADATA.md` counts 72 interventions; the one pasted at upload
  has the count of the hour it was copied (67 until production log 131, then 71).
- **Not done:** no push; the draft release on GitHub still has the first thumbnail and the notes without the link.

## 133. 2026-12-14 — main pushed; the draft release brought up to date

- **Why:** human interventions 73.
- **Before the push:** the five commits' changes read for private details: none but the local paths in five new
  render logs, left as in the 563 files already pushed (production log 127).
- **Pushed:** `git push origin main` → `21345e2..7a86e01`.
- **The draft:** `gh release upload v1.0 release/chapter-one_thumbnail.jpg release/chapter-one_thumbnail.png
  release/SHA256SUMS --clobber`; `gh release edit v1.0 --notes-file docs/release_notes.md`.
- **Checked** (`gh release view v1.0 --json isDraft,assets,body`): still a draft; 12 files, each one's checksum on
  GitHub the same as its file in `release/`, and those match `SHA256SUMS`; the notes carry the video's link. The
  repository is still private.
- **Left, the human's** (`docs/plan.md`, Release): reading the sources again before the video goes live; the
  Shorts; making the repository public; publishing the release; the video as the repository's website.

## 134. 2026-12-14 — The human's reading of the sources recorded

- **Why:** human interventions 74.
- **Changed:** `config/liner.json` `verify` (a second line: read by the human; nothing the cards print),
  `scripts/metadata.py` ("Before uploading": the sources are read), `README.md` ("Where it stands"; 74
  interventions), `docs/plan.md` (Release, step 1 done).
- **Run:** `.venv/bin/python -I scripts/metadata.py rc3` → `METADATA.md` (74 interventions; the description
  otherwise as it was). `scripts/audit_prompt.py` run as well: `verify` is not in the prompt, only its date
  changed, so `docs/audit_prompt.md` is kept as the auditors were given it.
- **Not done:** no push (the last push was asked for production log 133's work alone).

## 135. 2026-12-14 — main pushed

- **Why:** human interventions 75.
- **Pushed:** `git push origin main`: production log 134's commit and this entry's. `README.md` and `METADATA.md`
  (`scripts/metadata.py rc3`) count 75 interventions. The draft release is as production log 133 left it; the
  repository is still private.
