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
