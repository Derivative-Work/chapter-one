#!/usr/bin/env bash
# M4, shots 3-4: the cover from the world's camera, then the move into it in three phases (decisions 26), joined with
# dissolves and set to the master's first 24.5 s for review. One Blender at a time, each under the memory cap.
# Usage: scripts/m4_ext34.sh [res=960x540] [q=0.85]
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
RES=${1:-res=960x540}; Q=${2:-q=0.85}
B="scripts/capped.sh 22 blender -b --python blender/set_exterior.py --"
A="paint=assets/gen/stills/concept_cover/concept_cover_v3_s1110.png clean=assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png"
D=renders/m4/exterior; L=log/render_logs
# The roof's far half is built from the first frame (human interventions 31, 32): the cover's painter left it out, so
# the world's first frame differs from the cover under the eaves, to either side of the belfry (far=0 leaves it out).
$B still $A $Q seen=1,180 res=2160x2160 lens=35 spp=48 frames=1 tag=cover > $L/ext_cover.log 2>&1; echo "cover $?"
$B anim $A $Q seen=1,180 range=1,180 $RES spp=16 grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 tag=s34a > $L/ext_s34a.log 2>&1; echo "a $?"
$B anim key=150 paint=assets/gen/cutouts/repaint_ext_b_matched.png clean=$D/srcB_tower_f0150.png $Q seen=150,400 range=150,400 $RES spp=16 tag=s34b > $L/ext_s34b.log 2>&1; echo "b $?"
$B anim key=370 paint=assets/gen/cutouts/repaint_ext_c_matched.png clean=$D/srcC_tower_f0370.png $Q seen=370,588 range=370,588 $RES spp=16 tag=s34c > $L/ext_s34c.log 2>&1; echo "c $?"
mkdir -p $D/frames && mv $D/s34?_[0-9][0-9][0-9][0-9].png $D/frames/
.venv/bin/python -I scripts/join_phases.py $D/frames s34 s34a:1-180 s34b:150-400 s34c:370-588
ffmpeg -y -loglevel error -framerate 24 -start_number 1 -i $D/frames/s34_%04d.png -ss 0 -t 24.5 -i audio/mix/chapter-one-premix-m6f10k-nofallback.wav \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest review/m4/ext_s34_move.mp4
.venv/bin/python -I scripts/frames_sheet.py review/m4/ext_s34_move.jpg 4 480 $(for f in 0001 0080 0150 0165 0260 0370 0385 0588; do echo $D/frames/s34_$f.png; done)
