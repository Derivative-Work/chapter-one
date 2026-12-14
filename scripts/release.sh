#!/usr/bin/env bash
# The v1.0 release (human interventions 67: "prepare the repository for release"; decisions 57), the way the series'
# earlier videos made theirs (Sitting On It's scripts/release.sh, same author, MIT): the upload files with their
# captions and thumbnail, and the production archive git doesn't hold, in tars under GitHub's 2 GiB per-asset limit.
# Staged in release/ (git-ignored; the videos hard-linked), then a GitHub release of this repository with
# docs/release_notes.md.
#
#   chapter-one_1080p.mp4          the main video, the YouTube upload file (renders/final/, the third candidate)
#   chapter-one_short_<id>.mp4     the four Shorts, 1080x1920 (renders/final/): turn, margins, reprise, oath. Their
#                                  sung lines are in the picture; they have no caption files
#   chapter-one.en.srt             the main video's captions (subtitles/)
#   chapter-one_thumbnail.jpg      the thumbnail for the upload (1280x720), and chapter-one_thumbnail.png, the
#                                  1920x1080 picture it is made from
#   inputs-suno.tar  Suno's audio, which can't be regenerated: the take as downloaded (audio/song) and its twelve
#                    Suno Studio stems (audio/stems/suno)
#   inputs-mix.tar   the master and what it is made from (audio/mix): the take with its own bells added at two
#                    spots, before the post-filter and after it with and without the fallback; the take
#                    post-filtered alone (audio/song); and the non-musical sounds, made in code, as the human
#                    picked them (audio/sfx, without its trial takes)
#   takes.tar        every generated still, cut-out, pose, clip and code-made piece, used or not (assets/gen)
#   SHA256SUMS       for every file above; the files inside the tars are in MANIFEST.sha256
# Left out: the human's screen recording of the Suno page (assets/capture/: its browser bars carry what the video
# crops away; the part the video shows is in the video); the listening clips and trial sounds (audio/check,
# audio/sfx/trial), the edit's sound (edit/audio/), the frames of every shot (renders/m4, renders/m6), the staged
# copies (remotion/public/gen/), the earlier candidates and every reject (archive/), which regenerate from the
# logged commands and are listed in MANIFEST.sha256; and the Claude Code session transcript.
#
# Usage: scripts/release.sh [--create]   (stages release/; --create also creates the release v1.0 with gh, as a
#                                          draft: the human publishes it once the repository is public)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=v1.0
RC=rc3
R=release
P=chapter-one
SHORTS=(turn margins reprise oath)  # METADATA.md's order
mkdir -p "$R"
rm -f "$R"/*.mp4 "$R"/*.srt "$R"/*.png "$R"/*.jpg "$R"/*.tar "$R"/SHA256SUMS
FILES=("${P}_1080p.mp4")
ln "renders/final/${P}_1080p_$RC.mp4" "$R/${P}_1080p.mp4"
for s in "${SHORTS[@]}"; do
  ln "renders/final/${P}_short_${s}_$RC.mp4" "$R/${P}_short_$s.mp4"
  FILES+=("${P}_short_$s.mp4")
done
cp "subtitles/$P.en.srt" "$R/$P.en.srt"
cp "renders/final/${P}_thumbnail.jpg" "renders/final/${P}_thumbnail.png" "$R/"
FILES+=("$P.en.srt" "${P}_thumbnail.jpg" "${P}_thumbnail.png")
# Sorted, without the local user and group, so the same files give the same tar. A tar carries its files' times:
# a set rendered again writes its plates anew, the same bytes with a new time, and takes.tar then comes out with
# another checksum than the uploaded one. Put the times back as the release's tar has them (production log 131).
TAR=(tar --sort=name --owner=0 --group=0 --numeric-owner)
"${TAR[@]}" -cf "$R/inputs-suno.tar" audio/song/chapter-one-suno.wav audio/stems/suno
"${TAR[@]}" --exclude=audio/sfx/trial -cf "$R/inputs-mix.tar" audio/mix audio/song/chapter-one-deslopped-nofallback.wav audio/sfx
"${TAR[@]}" -cf "$R/takes.tar" assets/gen
FILES+=(inputs-suno.tar inputs-mix.tar takes.tar)
(cd "$R" && sha256sum "${FILES[@]}" > SHA256SUMS)
for f in "${FILES[@]}" SHA256SUMS; do
  (( $(stat -c %s "$R/$f") < 2147483648 )) || { echo "$f is over 2 GiB" >&2; exit 1; }
done
# nothing of the screen recording, and every file in the tars as the manifest lists it
for t in inputs-suno inputs-mix takes; do
  tar -tf "$R/$t.tar" | grep -q -e 'assets/capture' -e '\.mov$' && { echo "$t.tar holds the screen recording" >&2; exit 1; }
  tar -tf "$R/$t.tar" | grep -v '/$' | while IFS= read -r f; do
    grep -qF "  $f" MANIFEST.sha256 || { echo "$f: not in MANIFEST.sha256" >&2; exit 1; }
  done
  echo "$t.tar: $(tar -tf "$R/$t.tar" | grep -vc '/$') files"
done
# and the manifest still matching them, the videos and the thumbnail
(grep -F -e "  audio/song/" -e "  audio/stems/" -e "  audio/mix/" -e "  audio/sfx/" -e "  assets/gen/" \
  -e "  renders/final/${P}_" MANIFEST.sha256 | sha256sum -c --quiet) || { echo "MANIFEST.sha256 is stale" >&2; exit 1; }
ls -l "$R"
cat "$R/SHA256SUMS"
if [[ ${1:-} == --create ]]; then
  gh release create "$TAG" --draft --target main --title "Chapter One (The Torment Nexus Suite) v1.0" \
    --notes-file docs/release_notes.md "${FILES[@]/#/$R/}" "$R/SHA256SUMS"
fi
