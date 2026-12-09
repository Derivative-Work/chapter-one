#!/usr/bin/env bash
# M0 timing: WhisperX (large-v3, word timestamps) on Suno's lead and backing vocal stems and the song
# -> timing/whisper_<name>.json + .log. All three share the song's timeline (329.96 s). From Sitting On It's
# scripts/m0_transcribe.sh (after Press Create's; same author, MIT).
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
export NLTK_DATA=$PWD/.venv/nltk_data OMP_NUM_THREADS=4
run() {  # name, path
  /usr/bin/time -f "elapsed %e s, peak RSS %M kB" nice -n 5 .venv/bin/python scripts/transcribe_vocals.py "$2" "timing/whisper_$1.json" \
    > "timing/whisper_$1.log" 2>&1
  echo "$1 exit $? $(tail -1 timing/whisper_$1.log)"
}
run lead "audio/stems/suno/0 Lead Vocals.wav"
run backing "audio/stems/suno/1 Backing Vocals.wav"
run song "audio/song/chapter-one-suno.wav"
