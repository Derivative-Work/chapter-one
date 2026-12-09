# M0: Suno take (run by the human)

Clip `320986f5-d92b-4db6-a7f8-70fc4b7b7ec5` ("The Torment Nexus Suite: Chapter One" on Suno),
https://suno.com/s/gswKlQcRqul92lM8, created 2026-11-23T14:23:22.756Z, `batch_index` 0 (the first take of its batch).
Record: `docs/suno/clip.json`. Lyrics as pasted: `lyrics/as_pasted.txt`.

## Settings

Model v6 (`chirp-hawk`), task `gen`, not instrumental, 329.96 s (the brief asked for 420 s). Slider: `aug_creativity`
1; no `style_weight` and no exclude list in the record. No seed is exposed. Stems available (`has_stem`). Suno's
display tags: "symphonic progressive rock, pastoral, bombastic". Not public; ownership "subscribed".

## Style prompt as the record has it (verbatim, `metadata.tags`)

```
1970s symphonic progressive rock, analog tape warmth and wide stereo; Mellotron strings and choir, Hammond through a rotating speaker, featured Minimoog lead, twelve-string acoustic guitar, flute, melodic pick bass, tubular bells and glockenspiel; high clear male tenor and gritty male baritone with stacked hook harmonies and layered octave doubles, choral chants; dramatic tempo, key and meter shifts, odd-time passages, pastoral folk opening into bombastic ensemble peaks across a seven-part suite.
```

## The brief's paste-ready style prompt (rev 67), for comparison

```
1970s progressive rock, symphonic prog concept album suite, seven-part suite with tempo, key and meter changes, Mellotron strings and choir, Hammond organ through a rotating speaker, Minimoog lead synth, twelve-string acoustic guitar, flute, melodic pick bass, tubular bells, glockenspiel, odd time signatures, high clear male tenor lead, gritty male baritone, choir, analog tape warmth, wide stereo, dramatic shifts from pastoral folk to bombastic
```

## Against the brief and the planning chat

- The two prompts name the same ingredients in different words. The record doesn't say who reworded it (the human,
  or a Suno feature that rewrites prompts). The record's has "odd-time passages" where the brief's has "odd time
  signatures", and adds "stacked hook harmonies and layered octave doubles". This matters for shot 78c, which lights up
  "odd time signatures" in the style prompt on the real Suno page (plan, M1 gate question 6).
- No artist, album, band or song name appears in the prompt or the lyrics (brief, Style prompt).
- The take was made 17 minutes after the paste-ready version was added to the brief (planning chat 6, 14:06Z). The
  human reported on it three days later (planning chat 7 and 9: no odd meters, no key change, "more ELP than anything
  else").

## Lyrics as pasted

The brief's paste-ready lyrics block, character for character (`difflib`: no difference), with its section tags. The
tag for the final chorus carries "key change up a step", the other phrase shot 78c lights up.

## Added 2026-12-08 (human interventions 6)

The human: "Suno changes them during generation before saving them in the metadata." So the prompt typed was the
brief's paste-ready one, and the record's is Suno's rewording of it. This settles "who reworded it" above.
