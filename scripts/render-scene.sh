#!/usr/bin/env bash
# Render one scene and check the output.
#
#   scripts/render-scene.sh <episode-id> <scene-id> preview   # 960x540 review file
#   scripts/render-scene.sh <episode-id> <scene-id> stills    # start, middle, end PNGs
#   scripts/render-scene.sh <episode-id> <scene-id> final     # full-quality export
#
# An existing final render is never replaced unless --overwrite is added, which
# needs the creator's permission.
set -euo pipefail
cd "$(dirname "$0")/.."

usage() {
  echo "Usage: $0 <episode-id> <scene-id> <preview|stills|final> [--overwrite]" >&2
  exit 1
}
[ $# -ge 3 ] || usage
EP=$1
SCENE=$2
MODE=$3
OVERWRITE=${4:-}
[ -z "$OVERWRITE" ] || [ "$OVERWRITE" = "--overwrite" ] || usage

report() {
  local f=$1
  echo "--- $f"
  ffprobe -v error -select_streams v:0 -count_frames \
    -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames \
    -show_entries format=duration -of default=noprint_wrappers=1 "$f"
  echo "audio_streams=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f" | wc -l)"
  if ffmpeg -v error -i "$f" -f null - 2>&1 | grep -q .; then
    echo "decode=ERRORS"
    exit 1
  fi
  echo "decode=ok"
}

case $MODE in
  preview)
    out="renders/previews/$EP/${SCENE}_540p.mp4"
    mkdir -p "$(dirname "$out")"
    npx remotion render "$SCENE" "$out" --scale=0.5 --overwrite
    report "$out"
    ;;
  final)
    out="renders/final/$EP/${SCENE}.mp4"
    mkdir -p "$(dirname "$out")"
    if [ -e "$out" ] && [ "$OVERWRITE" != "--overwrite" ]; then
      echo "Refusing to replace $out. Add --overwrite only with the creator's permission." >&2
      exit 2
    fi
    npx remotion render "$SCENE" "$out" ${OVERWRITE:+--overwrite}
    report "$out"
    ;;
  stills)
    frames=$(npx remotion compositions 2>/dev/null | awk -v id="$SCENE" '$1 == id { print $4 }')
    [ -n "$frames" ] || { echo "Composition $SCENE not found" >&2; exit 1; }
    dir="renders/previews/$EP"
    mkdir -p "$dir"
    for f in 0 $((frames / 2)) $((frames - 1)); do
      npx remotion still "$SCENE" "$dir/${SCENE}_f$(printf %04d "$f").png" --frame="$f" --overwrite
    done
    ;;
  *)
    usage
    ;;
esac
