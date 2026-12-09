# AI changes

Append-only. Anything the generator changed: words sung differently, sections added or dropped, structure, tempo.
Song time throughout (the take's own timeline).

## 1. 2026-12-08 — Take, title, length, style prompt

- Suno's record titles the take "The Torment Nexus Suite: Chapter One"; the brief's title is "Chapter One (The
  Torment Nexus Suite)". The record doesn't say who typed the title.
- The take runs 329.96 s (5:30). The paste-ready settings asked for 420 s, and the brief's shot list is timed to a
  7:00 song.
- The style prompt in Suno's record is a rewording of the brief's (`log/prompts/m0_suno.md`): "odd-time passages" for
  "odd time signatures", and added "stacked hook harmonies and layered octave doubles". Who reworded it isn't recorded.

## 2. 2026-12-08 — Structure against the pasted lyrics

Every movement is there, in order. Differences:

- **The second chant is gone.** "Disruptio! Synergia! Velocitas! Scala!" is sung once (163.8–177.9 s, one word a
  bar), then the spoken "Available today. Inspired by a classic." (179.1–184.6 s), then the solo. The pasted lyrics
  repeat the chant after the spoken line.
- **"(That's all!)" isn't a separate answer.** The Founder's "that's all" (114.8–117.0 s) has the choir on it.
- **The Margins has no introduction.** The voice enters at 217.02 s, straight out of the solo's ring-out; the brief's
  shot list expects a flute introduction of about 6 s.
- **The Overture's riff is 13.7 s** (29.1–42.8 s); the brief planned to trim one to about 22 s. The take puts
  tubular bells at about 16 s and 24–28 s, between "It is usually read in one." and "Chapter One."
- **The choir doubles lines the lyrics gave to one voice:** "of a voice … like a friend", "The warnings come at the
  end", "We'll take the name … the golden hall", "the mirror-realm … burns away", "The monster … didn't have a face",
  "till the world was ground away" (backing stem).
- **A coda the lyrics never asked for.** The last chord holds from 286.0 s (a last drum fill at 296.5–298.5 s) and
  decays from about 306 s. "Chapter Two..." comes at 310.82 s, the band comes back in under "Two" (311.0 s) and plays
  18 s more, to a quick fade in the file's last second. The lyric tag asked for the last chord to ring out, then
  silence, then the whisper.

## 3. 2026-12-08 — Meter, tempo, key and stops

- **One tempo.** The pulse tracks at about 152 a minute from start to end (eighth notes at 76 bpm; 144–162 per 8
  pulses, no trend). The brief's table asked for 76, 140, 66, 150, 60 and 72 bpm by movement.
- **No odd meters measured, as the human heard** (planning chat 7): the harmony changes on a steady 8-pulse bar (and
  its half) in every passage where the phase is clear (`timing/bars.json`). The agent can't hear the take; this is a
  measurement, not a listen.
- **No key change** (planning chat 9): the Grand Reprise's "We'll take the name…" has the same pitch content as the
  Oath's (chroma correlation 0.98 unshifted, 0.89 shifted up a whole step). The take sits around G and D throughout;
  the brief's table asked for E minor, D major, B minor, G major and a step up from D to E.
- **No dead stops.** After "(No spoilers!)" the drums and keyboard drop out for about 1.5 s (160.0–161.7 s) while the
  bass holds, then Launch starts at 161.75 s: a break, not a stop. The solo doesn't stop dead: it rings out from
  216.5 s into the Author's first word.
- **No silences:** nothing in the take is below −60 dBFS for 0.3 s or more.

## 4. 2026-12-08 — Lyrics as sung (draft until the human's listen)

From the WhisperX passes (production log 4); `lyrics/as_sung.txt` marks what needs an ear, with clips in
`audio/check/`.

- "and hand **the** book" in the Oath: heard as "the" on the song and "a" on the lead stem.
- "**just** chapter one, that's all." in the Oath: no clear "just" in any pass.
- "and doesn't **stay**...": heard as "stare" in all three passes.
- "We **called** it a roadmap.": "call" on the lead stem, "called" on the song.
- The Grand Reprise's "(Chapter one!)" answer overlaps the end of the line before it; only the song pass heard it.
