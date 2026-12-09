#!/usr/bin/env bash
# M1b: post-filter the premix (the take with its bell as the chime) with music-deslop M6f 10k, the release chain the
# human uses on every song (--source suno), twice: without the fallback (the model's change everywhere: the master,
# as on the human's own copy) and with it (where the model's output turns noisy, the input passes through), so the
# two can be compared (scripts/failure_map.py). music-deslop is run in place and not modified; its commit and the
# weights' sha256 are logged. GPU, about 25 s a run. Usage: scripts/postfilter.sh
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
MD=~/Code/music-deslop
CK=$MD/../music-deslop-data/release/m6f_10k.safetensors
LOG=$ROOT/log/render_logs/m1b_postfilter.log
{
  echo "music-deslop $(git -C $MD rev-parse --short HEAD) ($(git -C $MD status --short | wc -l) uncommitted files); weights sha256 $(sha256sum $CK | cut -c1-16)…; $(date -Is)"
  for mode in nofallback fallback; do
    flag=""; [ $mode = nofallback ] && flag="--no-fallback"
    echo "== $mode"
    (cd $MD && /usr/bin/time -f "elapsed %e s, peak RSS %M kB" uv run --frozen python -m postfilter.infer \
      --in "$ROOT/audio/mix/chapter-one-premix.wav" --out "$ROOT/audio/mix/chapter-one-premix-m6f10k-$mode.wav" \
      --ckpt "$CK" --source suno $flag 2>&1 | grep -v -i "warn" )
  done
} | tee "$LOG"
