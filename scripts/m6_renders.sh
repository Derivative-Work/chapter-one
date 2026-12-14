#!/usr/bin/env bash
# M6: every W and O shot rendered at full size. One place for the command each shot was last rendered with (production
# logs 52 to 110; until now they lay in scratch scripts), with the frame's size and the samples set here. One Blender
# at a time, each under scripts/capped.sh, never beside ComfyUI. The frames go to renders/<OUT>/<set>/s<shot>_NNNN.png
# and leave renders/m4, the animatic's frames, as they are. A stopped job is taken up where it stopped (frames that
# are there are kept); a job whose frames are all there is skipped.
# Usage: [RES=1920x1080] [SPP=64] [TILE=512] [OUT=m6] [CHECK=1] scripts/m6_renders.sh <job> … | all
#   SPP: samples for the painted sets (the animatic had 16 or 24; at full size 64 costs 0.3 s a frame more than 24)
#   CHECK=1: no move; one stroked frame of each job, its middle one, at the animatic's size and samples
#            (960x540; 16 or 24) -> renders/m6check/<set>/k<shot>_fNNNN.png, to hold against the animatic's own frame
#            of the same number before the long render (scripts/m6_check.py); FRAMES=<n,…> with it: those frames
#            of one job instead of its middle one (a turn's poses, shot 8)
#   jobs: s1 s2 ova ovb ovc ovjoin (shots 3 and 4) s5 s6 s7 s8 s9 s10 s12 s14 s16 s18 s19 s20 s21 s22 s23 s24 s25 s26
#         s27 s28 s29a s29b s29join s30 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s46 s47 s48 s49 s50 s51 s52 s53
#         s54 s62 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74obj s74 s75 s76 s77 s77a s78 s78a s79
#   -> log/render_logs/m6_<job>.log (CHECK: m6check_<job>.log), log/render_logs/m6_mem.log (RAM, swap, VRAM every 2 s),
#      review/m6/<set>_s<shot>.jpg (six frames of each finished move)
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
ALL="s1 s2 ova ovb ovc ovjoin s5 s6 s7 s8 s9 s10 s12 s14 s16 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29a s29b s29join s30 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s46 s47 s48 s49 s50 s51 s52 s53 s54 s62 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74obj s74 s75 s76 s77 s77a s78 s78a s79"
set -- $(for a in "$@"; do [ "$a" = all ] && echo $ALL || echo "$a"; done)
CHECK=${CHECK:-}
if [ -n "$CHECK" ]; then RES=960x540; OUT=m6check; P=k; LP=m6check; s16=16; s24=24
else RES=${RES:-1920x1080}; OUT=${OUT:-m6}; P=s; LP=m6; s16=${SPP:-64}; s24=${SPP:-64}; fi
L=log/render_logs; D=renders/$OUT; mkdir -p "$L" review/m6
g=assets/gen/stills; c=assets/gen/cutouts
frames_of() { .venv/bin/python -I -c "import json,sys; print(next(x for x in json.load(open('timing/map.json'))['shots'] if str(x['id'])==sys.argv[1])['frames'])" "$1"; }
# mode <first> <last>: the words that make a job a move or, with CHECK, one still of its middle frame
mode() { if [ -n "$CHECK" ]; then echo "still frames=${FRAMES:-$(( ($1 + $2) / 2 ))}"; else echo "anim resume=1"; fi; }
# have <set> <tag> <first> <last>: are all the frames there?
have() { local f; for f in $(seq "$3" "$4"); do [ -f "$D/$1/${2}_$(printf %04d "$f").png" ] || return 1; done; return 0; }
sheet() { # <set> <tag> <first> <last> <name>: six frames across the move
  [ -n "$CHECK" ] && return 0
  local a=$3 b=$4
  .venv/bin/python -I scripts/frames_sheet.py "review/m6/$5.jpg" 3 960 $(for i in 0 1 2 3 4 5; do printf "$D/$1/${2}_%04d.png " $(( a + (b - a) * i / 5 )); done) > /dev/null
}
# job <name> <set> <tag> <first> <last> <command…>: the command gets the mode's words and the tag itself
job() { local n=$1 set=$2 tag=$3 a=$4 b=$5; shift 5
  if [ -z "$CHECK" ] && have "$set" "$tag" "$a" "$b"; then echo "$n: all of frames $a to $b are there, skipped"; return 0; fi
  if pgrep -f 'ComfyUI/[m]ain.py' > /dev/null; then echo "$n: ComfyUI is running, not started"; return 1; fi
  "$@" > "$L/${LP}_$n.log" 2>&1; local r=$?
  if [ $r = 137 ] && [ -z "$CHECK" ]; then
    # stopped at the cap: once more with the scene let go between frames (persist=0), which holds about 1.5 GB less
    # and syncs the scene again for every frame; the frames that are there are kept
    echo "$n: stopped at the cap ($(grep -c "Saved: '" "$L/${LP}_$n.log") frames in); again with persist=0"
    cp "$L/${LP}_$n.log" "$L/${LP}_${n}_capped.log"
    "$@" persist=0 > "$L/${LP}_$n.log" 2>&1; r=$?
  fi
  echo "$n exit $r $(grep 'peak RSS' "$L/${LP}_$n.log" | tail -n 1) $(date +%T)"
  [ $r = 0 ] || return $r
  if [ -z "$CHECK" ]; then have "$set" "$tag" "$a" "$b" || { echo "$n: frames are missing"; return 1; }; sheet "$set" "$tag" "$a" "$b" "${set}_$tag"; fi
}
# RAM, swap and VRAM every 2 s (memory plan 5)
( while true; do echo "$(date +%T) $(free -m | awk 'NR==2{print "avail",$7} NR==3{print "swap",$3}' | tr '\n' ' ') vram $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)"; sleep 2; done ) >> "$L/${LP}_mem.log" 2>&1 &
SP=$!; trap 'kill $SP 2>/dev/null' EXIT

X="res=$RES dest=$OUT"
# at full size a frame is rendered in tiles (blender/world_common.py tile=): its buffers, whole, took shot 19 past the
# cap (23.5 GB and rising; in tiles 21,974 MB). The check frames are untiled, as the animatic's were.
[ -z "$CHECK" ] && X="$X tile=${TILE:-512}"
LB="scripts/capped.sh 22 blender -b --python blender/set_library.py --"
LBA="$X spp=$s24 dens=40"                       # the library; bake=1 where the shot was rendered with it
PW="paint=$g/repaint_library_test/repaint_library_test_s1108.png clean=$g/repaint_library_clean/repaint_library_clean_s1109.png"
PC="key_view=0.05,-1.85,1.66,0.12,0.1,1.56,32 sl=0.7 sw=0.7 plate_name=repaint_library_close_plate cover=1 paint=$c/repaint_library_close_matched.png clean=$c/repaint_library_close_clean_matched.png"
V="view=0.05,-1.75,1.65,0.0,0.1,1.42/0.03,-1.45,1.62,0.0,0.1,1.42 lens=45"
HIRES="cards=fig_hire_tight2,-2.2,1.3,0,1.45/fig_hire_tight2,-1.7,1.3,0,1.45/fig_hire_tight2,-1.2,1.3,0,1.45/fig_hire_tight2,-0.7,1.3,0,1.45/fig_hire_tight2,0.7,1.3,0,1.45/fig_hire_tight2,1.2,1.3,0,1.45/fig_hire_tight2,1.7,1.3,0,1.45/fig_hire_tight2,2.2,1.3,0,1.45 books=3,0,-6,10/2,1,-2,14/1,2,2,18/0,3,6,22/3,4,-4,12/2,5,0,16/1,6,4,20/0,7,8,24 cover=1 book_gape=1.5 book_droop=0.14"
PATH29="path=1:0.1,-2.4,1.75,0,1.3,1.72,24/25:0.1,-2.4,1.75,0,1.3,1.72,25/26:0.1,-2.4,1.75,-1.95,1.3,1.06,95/89:0.1,-2.4,1.75,-1.2,1.3,1.06,95"
ST="scripts/capped.sh 22 blender -b --python blender/set_stair.py --"
STA="$X spp=$s24 paint=$g/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png clean=$g/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png"
BK="scripts/capped.sh 22 blender -b --python blender/set_book.py --"
BKA="$X spp=$s24 bake=1 paint=$g/repaint_book/repaint_book_s1109.png page=assets/gen/code/page_chapter_one.png"
EX="scripts/capped.sh 22 blender -b --python blender/set_exterior.py --"
EX20="scripts/capped.sh 20 blender -b --python blender/set_exterior.py --"
CA="paint=$g/concept_cover/concept_cover_v3_s1110.png clean=$g/ext_cover_clean/ext_cover_clean_s1108.png"
B6="shot=6 paint=$g/repaint_ext_s6/repaint_ext_s6_s1109.png q=0.85 $X spp=$s16"
TT="scripts/capped.sh 22 blender -b --python blender/set_towertop.py --"  # 20 for the animatic; a full-size move holds about 1.5 GB more
TTA="paint=$c/repaint_towertop_even.png clean=$c/repaint_towertop_even_clean.png plate_name=repaint_towertop_even q=0.85 $X spp=$s16"
S48=slide=assets/gen/code/slide_48.png
VA="scripts/capped.sh 20 blender -b --python blender/set_vault.py --"
VAA="paint=$g/repaint_vault/repaint_vault_s1108.png q=0.85 $X spp=$s24"
OB="scripts/capped.sh 6 blender -b --python blender/set_objects.py --"
OBA="$X spp=64"

for j in "$@"; do case $j in
# --- outside objects (Eevee): the LP bin, the gatefold, the deck
s1|s2|s75|s78|s78a|s79) k=${j#s}; n=$(frames_of $k); job $j objects $P$k 1 $n $OB $(mode 1 $n) $OBA shot=$k tag=$P$k;;
s65) job s65 objects ${P}65 1 63 $OB $(mode 1 63) $OBA shot=65 tag=${P}65 key=70;;
s67) job s67 objects ${P}67 1 92 $OB $(mode 1 92) $OBA shot=67 tag=${P}67 key=70;;
# 74: the sleeve's part (178 frames, 16 held square over the print), then the pull-back out of the Overture's frames
s74obj) job s74obj objects ${P}74 1 178 $OB $(mode 1 178) $OBA shot=74 n=178 still=16 tag=${P}74;;
s74) [ -n "$CHECK" ] && continue
  .venv/bin/python -I scripts/pullback.py src=$D/exterior/s34_%04d.png objects=$D/objects/s74_%04d.png from=$D/exterior/s73_0115.png out=$D/gatefold > $L/m6_s74.log 2>&1
  echo "s74 exit $? $(tail -n 1 $L/m6_s74.log)"; sheet gatefold s74 1 492 gatefold_s74;;
# --- the Overture (3 and 4): one move in three phases, each on its own key frame, dissolved at the joins
ova) job ova exterior ${P}34a 1 180 $EX $(mode 1 180) $CA q=0.85 seen=1,180 range=1,180 $X spp=$s16 grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 bell=prop_bell bell_swing=0 tag=${P}34a;;
ovb) job ovb exterior ${P}34b 150 400 $EX $(mode 150 400) key=150 paint=$c/repaint_ext_b_matched.png clean=renders/m4/exterior/srcB_tower_f0150.png q=0.85 seen=150,400 range=150,400 $X spp=$s16 bell=prop_bell bell_swing=0 tag=${P}34b;;
ovc) job ovc exterior ${P}34c 370 588 $EX $(mode 370 588) key=370 paint=$c/repaint_ext_c_nobell.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 seen=370,588 range=370,588 $X spp=$s16 bell=prop_bell bell_swing=0 tag=${P}34c;;
ovjoin) [ -n "$CHECK" ] && continue
  .venv/bin/python -I scripts/join_phases.py $D/exterior s34 s34a:1-180 s34b:150-400 s34c:370-588 > $L/m6_ovjoin.log 2>&1
  echo "ovjoin exit $? $(tail -n 1 $L/m6_ovjoin.log)"; sheet exterior s34 1 588 exterior_s34;;
# --- the tower from under the eaves (one key frame, six shots), the door, the queue, the bells
s6|s33|s42|s53|s69|s72) k=${j#s}; n=$(frames_of $k)
  case $k in 6) x="";; 33) x="n=76 extra=banners clouds=3";; 42) x="n=50 extra=stars clouds=0 star_dist=36";; 53) x="n=154 extra=build clouds=5 crane_order=assets/gen/code/crane_grow_order.png";; 69) x="n=39 extra=gold clouds=3";; 72) x="n=89 extra=books look=paperback";; esac
  job $j exterior $P$k 1 $n $EX20 $(mode 1 $n) $B6 $x tag=$P$k;;
s21) job s21 exterior ${P}21 1 89 $EX20 $(mode 1 89) shot=21 paint=$g/repaint_door_open/repaint_door_open_s1110.png leaf=$g/repaint_door_shut/repaint_door_shut_s1108.png q=0.85 $X spp=$s16 tag=${P}21 cover=1;;
s50) job s50 exterior ${P}50 1 153 $EX $(mode 1 153) $CA q=0.85 sub=100,170,153 $X spp=$s16 queue=60 swing=4.5 bends=4 heading=24 run=40 hide=fg grow_fg=16 mirror=0.006 under=0.05,0.05,0.02 bell=prop_bell bell_swing=0 tag=${P}50;;
s73) job s73 exterior ${P}73 1 115 $EX $(mode 1 115) key=370 paint=$c/repaint_ext_c_nobell.png clean=renders/m4/exterior/srcC_tower_f0370.png q=0.85 $X spp=$s16 sub=560,588,115 lens=60 bell=prop_bell lens_to=37,58,115 bell_rest=34 tag=${P}73 cover=1;;
# --- the stair
s7) job s7 stair ${P}7 1 76 $ST $(mode 1 76) $STA tag=${P}7;;
s22) job s22 stair ${P}22 1 95 $ST $(mode 1 95) $STA tag=${P}22 march=22 n=95 climb=90,98 lens=15 r_fig=1.05 gait=climbx angles=1 near=0.3;;
s46) job s46 stair ${P}46 1 128 $ST $(mode 1 128) $X spp=$s24 out=1 paint=$g/repaint_stair_s46/repaint_stair_s46_s1110.png letters=46 n=128 tag=${P}46;;
# --- the library on its wide key frame
s8) job s8 library ${P}8 1 77 $LB $(mode 1 77) $LBA bake=1 tag=${P}8 n=77 window=1 view=0,-2.5,1.75,0,0,2.0/0,-1.95,1.75,0,0.2,1.92 fig=fig_author_back_bare turn=fig_author_back34_bare:36,fig_author_profile_bare:40,fig_author_front34_bare:44,fig_author_front_b_bare:48,fig_author_bare:52 $PW cover=1 lamp_pic=surf_lamp_bare lamp_n=735;;
s9) job s9 library ${P}9 1 95 $LB $(mode 1 95) $LBA bake=1 tag=${P}9 n=95 shot=9 fig=fig_author_bare view=0,-1.95,1.75,0,0.2,1.92/0.4,-1.7,1.75,0,0.2,1.9 lens=18 $PW cover=1 lamp_pic=surf_lamp_bare lamp_n=735;;
s18) job s18 library ${P}18 1 115 $LB $(mode 1 115) $LBA bake=1 tag=${P}18 n=115 shot=18 close=1 fig=fig_author_bare $PW cover=1;;
s24) job s24 library ${P}24 1 76 $LB $(mode 1 76) $LBA tag=${P}24 n=76 shot=24 cast=24 $PW;;
s26) job s26 library ${P}26 1 72 $LB $(mode 1 72) $LBA bake=1 tag=${P}26 n=72 shot=26 close=1 cast=24 page=assets/gen/code/page_chapter_one.png $PW;;
s32) job s32 library ${P}32 1 72 $LB $(mode 1 72) $LBA bake=1 tag=${P}32 n=72 cast=32 close=1 lens=24 aim_z=1.72 $PW;;
s34) job s34 library ${P}34 1 128 $LB $(mode 1 128) $LBA bake=1 tag=${P}34 n=128 rev=1 fig=fig_author_profile_bare fig_x=0.75 fig_y=0.0 $PW cover=1 lamp_pic=surf_lamp_bare lamp_n=735;;
s41) job s41 library ${P}41 1 59 $LB $(mode 1 59) $LBA bake=1 tag=${P}41 n=59 shot=41 cast=24 close=1 lens=24 aim_z=1.72 $PW;;
s66) job s66 library ${P}66 1 33 $LB $(mode 1 33) $LBA tag=${P}66 n=33 shot=66 cast=24 persist=0 $PW;;
s68) job s68 library ${P}68 1 63 $LB $(mode 1 63) $LBA tag=${P}68 n=63 shot=68 cast=24 fig=fig_founder_stage_bare fig_h=1.95 fig_x=1.0 fig_y=0.45 $PW cover=1 lamp_pic=surf_lamp_bare lamp_n=735;;
s70) job s70 library ${P}70 1 38 $LB $(mode 1 38) $LBA bake=1 tag=${P}70 n=38 shot=70 fig=fig_founder_arms_bare fig_x=-0.4 fig_y=-0.75 fig_h=2.25 cards=popup_orb,-0.46,-0.76,2.1,0.24 glow=-0.46,-0.8,2.22,0.7,0.45 glow_to=0.9,1,30 glow_rgb=1.0,0.85,0.55 view=-0.15,-2.5,1.7,-0.3,0,1.95/-0.2,-2.2,1.7,-0.3,0,2.0 lens=24 $PW cover=1 lamp_pic=surf_lamp_bare lamp_n=735;;
# 29: wide while the books come down, then in on the row (its own key frame), cut between frames 25 and 26
s29a) job s29a library ${P}29a 1 25 $LB $(mode 1 25) $LBA bake=1 tag=${P}29a n=89 shot=29 $HIRES card_n=240 $PATH29 range=1,25 $PW;;
s29b) job s29b library ${P}29b 26 89 $LB $(mode 26 89) $LBA bake=1 tag=${P}29b n=89 shot=29 $HIRES card_n=480 $PATH29 range=26,89 key_view=0.1,-2.4,1.75,-1.45,1.3,1.1,55 sl=0.55 sw=0.55 plate_name=repaint_library_row_plate paint=$c/repaint_library_row_matched.png;;
s29join) [ -n "$CHECK" ] && continue
  .venv/bin/python -I scripts/join_phases.py $D/library s29 s29a:1-25 s29b:26-89 > $L/m6_s29join.log 2>&1
  echo "s29join exit $? $(tail -n 1 $L/m6_s29join.log)"; sheet library s29 1 89 library_s29;;
# --- the library's close shots, each on a key painting of its own (decisions 41)
s10) job s10 library ${P}10 1 127 $LB $(mode 1 127) $LBA bake=1 tag=${P}10 n=127 shot=10 cards=popup_crystal_tight,0.05,0.0,1.228,0.36 pop=0:10:34 glow=0.0,-0.06,1.478,0.4,0.0 glow_to=0.34,24,60 glow_rgb=1.0,0.82,0.5 $V $PC;;
s12) job s12 library ${P}12 1 42 $LB $(mode 1 42) $LBA bake=1 tag=${P}12 n=42 shot=12 cards=popup_gold_hall_bare,0.0,0.0,1.228,0.31 pop=0:4:22 $V $PC;;
s14) job s14 library ${P}14 1 31 $LB $(mode 1 31) $LBA bake=1 tag=${P}14 n=31 shot=14 cards=popup_mirror_bare,0.0,0.0,1.228,0.42 pop=0:3:18 $V $PC;;
s16) job s16 library ${P}16 1 138 $LB $(mode 1 138) $LBA bake=1 tag=${P}16 n=138 shot=16 cards=popup_glass,0.0,0.0,0.79,0.42,0,0.438,8,60 glow=0.0,-0.05,1.008,0.28,0.0 glow_rise=0.438,8,60 glow_to=0.22,36,70 glow_rgb=1.0,0.8,0.45 $V $PC;;
s23) job s23 library ${P}23 1 61 $LB $(mode 1 61) $LBA bake=1 tag=${P}23 n=61 shot=23 cards=fig_founder_bust_bare,-0.28,0.36,1.12,0.66/popup_crystal_tight,0.12,0.0,1.228,0.36 glow=0.12,-0.06,1.478,0.4,0.32 glow_rgb=1.0,0.82,0.5 view=0.05,-1.7,1.62,-0.08,0.2,1.52/0.02,-1.35,1.6,-0.08,0.2,1.52 lens=45 $PC;;
s25) job s25 library ${P}25 1 152 $LB $(mode 1 152) $LBA bake=1 tag=${P}25 n=152 shot=25 cards=popup_crystal_tight,-0.33,0.0,1.228,0.26/popup_gold_hall_bare,-0.11,0.0,1.228,0.2/popup_mirror_bare,0.11,0.0,1.228,0.26/popup_glass,0.33,0.0,1.228,0.26/prop_box_tag,-0.33,0.0,1.228,0.17/prop_box_tag,-0.11,0.0,1.228,0.17/prop_box_tag,0.11,0.0,1.228,0.17/prop_box_tag,0.33,0.0,1.228,0.17 pop=0:14:22:fold/1:33:41:fold/2:52:60:fold/3:70:78:fold/4:20:30/5:39:49/6:58:68/7:76:86 pop_hide=1 slide=4:0.03:99:117/5:0.01:99:117/6:-0.01:99:117/7:-0.03:99:117 view=0.05,-1.75,1.65,0.0,0.1,1.42/0.03,-1.45,1.62,0.0,0.1,1.42 lens=45 $PC;;
s27) job s27 library ${P}27 1 76 $LB $(mode 1 76) $LBA bake=1 tag=${P}27 n=76 shot=27 card_n=480 cards=popup_plinth,0.073,0.0,1.225,0.136/fig_founder_reach_bare,0.77,0.03,0.62,1.37,0,0.42,20,60/popup_orb,0.073,-0.01,1.3535,0.2025,0,0.42,20,60 glow=0.073,-0.06,1.455,0.4,0.32 glow_rise=0.42,20,60 glow_rgb=1.0,0.82,0.5 view=0.3,-1.6,1.6,0.45,0.1,1.42/0.3,-1.5,1.7,0.45,0.1,1.75 lens=40 $PC cover=1;;
s36) job s36 library ${P}36 1 172 $LB $(mode 1 172) $LBA bake=1 tag=${P}36 n=172 shot=36 cards=popup_plinth,0.0,0.0,1.225,0.136/popup_orb,0.0,-0.01,1.3535,0.2025/popup_orb_windows,0.0,-0.014,1.3535,0.2025 fill=2:8:150 glow=0.0,0.03,1.455,0.5,0.25 glow_to=0.7,8,160 glow_rgb=1.0,0.82,0.5 view=0.03,-1.3,1.62,0.0,0.0,1.44/0.02,-0.58,1.56,0.0,0.0,1.455 lens=45 $PC;;
s39) job s39 library ${P}39 1 184 $LB $(mode 1 184) $LBA bake=1 tag=${P}39 n=184 shot=39 cards=popup_glass_empty,0.0,0.0,1.228,0.42/popup_voice,-0.005,-0.01,1.3776,0.1374,0,0.9,16,150 dim=0:70:170:0.3 glow=-0.005,-0.05,1.446,0.28,0.22 glow_rise=0.9,16,150 glow_rgb=1.0,0.8,0.45 view=0.03,-1.45,1.62,0.0,0.1,1.42/0.03,-1.3,1.62,0.0,0.1,1.44 lens=45 $PC;;
s30) job s30 library ${P}30 1 57 $LB $(mode 1 57) $LBA bake=1 tag=${P}30 n=57 shot=30 cards=fig_hire_tight2,1.5,0.6,0,1.45 card_n=480 cover=1 books=3,0,-30,-10 book_turn=24 open=0,10,42 view=1.1,-1.0,1.25,1.26,0.6,1.08/1.15,-0.7,1.2,1.26,0.6,1.08 lens=50 key_view=1.08,-1.1,1.26,1.26,0.6,1.08,42 sl=0.45 sw=0.45 plate_name=repaint_library_s30s_plate paint=$c/repaint_library_s30_straight.png;;
s62) job s62 library ${P}62 1 107 $LB $(mode 1 107) $LBA bake=1 tag=${P}62 n=107 shot=62 cards=fig_author_bust_bare,0.05,0.42,1.08,0.7,0.6 cover=1 glow=0.0,0.3,2.0,0.55,0.3 path=1:0.27,-1.6,1.62,0.05,0.42,1.6,52.6/107:0.27,-1.6,1.62,0.05,0.42,1.61,62.3 key_view=0.27,-1.6,1.62,0.05,0.42,1.6,42 sl=0.5 sw=0.5 plate_name=repaint_library_s62_plate paint=$c/repaint_library_s62_matched.png;;
# --- the lectern book
s5|s19|s20|s35|s64|s76|s77) k=${j#s}; n=$(frames_of $k); job $j book $P$k 1 $n $BK $(mode 1 $n) $BKA tag=$P$k shot=$k n=$n;;
s40) job s40 book ${P}40 1 39 $BK $(mode 1 39) $BKA tag=${P}40 shot=40 n=39 arm=fig_founder_arm_long hand_w=1.6 arm_anchor=0.175,0.5 grip=0.36 back=assets/gen/code/book_back_paint.png;;
s77a) job s77a book ${P}77a 1 356 $BK $(mode 1 356) $BKA tag=${P}77a shot=77a n=356 page2=assets/gen/code/page_chapter_two.png;;
# --- the vault, the mirror hall
s28|s71) k=${j#s}; job $j vault $P$k 1 58 $VA $(mode 1 58) $VAA tag=$P$k shot=$k n=58;;
s37) job s37 vault ${P}37 1 162 $VA $(mode 1 162) $VAA tag=${P}37 shot=37 n=162 view=0,-3.4,1.5,0.9,4,1.35/0,-2.5,1.5,1.2,4,1.3 lens=24;;
s38) job s38 mirror ${P}38 1 143 scripts/capped.sh 20 blender -b --python blender/set_mirror.py -- $(mode 1 143) paint=$g/repaint_mirror/repaint_mirror_s1108.png q=0.85 $X spp=$s24 tag=${P}38 n=143 cards=fig_hire_bare,-1.7,-2.5,1.75/fig_hire_bare,1.6,-0.5,1.75,1/fig_hire_bare,-1.5,2.2,1.75/fig_engineer_salute_bare,1.3,3.6,1.8/fig_hire_bare,-1.2,5.6,1.75,1/fig_hire_bare,1.8,6.2,1.75,1 cover=1;;
# --- the tower top
s47) job s47 towertop ${P}47 1 128 $TT $(mode 1 128) $TTA n=128 push=0.5 fig=fig_founder_stage_bare fig_h=1.95 fig_x=0.6 slide_seq=assets/gen/code/slide_47seq tag=${P}47 cover=1;;
s48) job s48 towertop ${P}48 1 67 $TT $(mode 1 67) $TTA n=67 push=0.15 cast=48 sway=0 $S48 tag=${P}48 cover=1;;
s49) job s49 towertop ${P}49 1 154 $TT $(mode 1 154) $TTA n=154 push=0.3 fig=prop_synth_paint fig_h=1.75 fig_strokes=0.3 $S48 tag=${P}49;;
s51) job s51 towertop ${P}51 1 77 $TT $(mode 1 77) $TTA n=77 push=0.5 slide_seq=assets/gen/code/counter_51 tag=${P}51;;
s52) job s52 towertop ${P}52 1 77 $TT $(mode 1 77) $TTA n=77 push=0.07 fig=prop_conveyor fig_h=1.1 fig_x=-0.7 fig_y=-0.2 belt=popup_orb orb_h=0.42 box3d=1 shot=52 slide=assets/gen/code/counter_51/counter_0077.png tag=${P}52 cover=1;;
s54) job s54 towertop ${P}54 1 81 $TT $(mode 1 81) $TTA n=81 fig=fig_founder_arms_bare $S48 tag=${P}54 cover=1;;
*) echo "no job $j";;
esac; done
echo "renders done $(date +%T)"
