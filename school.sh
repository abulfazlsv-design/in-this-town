#!/bin/bash
# Återge skoltestet från projektets godkända Blender-fil.
set -euo pipefail
cd "$(dirname "$0")"
dir=local/school
name=School
source_scene=assets/School.blend
if [[ ${2:-} == v2 ]]; then
  dir=local/v2
  name=School-v2
  source_scene="$dir/$name.blend"
elif [[ -n ${2:-} ]]; then
  echo "Okänd version. Välj v2 eller utelämna versionen." >&2
  exit 2
fi
mkdir -p "$dir"
case "${1:-render}" in
  render)
    if [[ $name == School-v2 ]]; then
      blender -b assets/School.blend --python-exit-code 1 -P school_v2.py -- "$dir"
    fi
    blender -b "$source_scene" -o "$PWD/$dir/####" -a
    ;;
  encode) ;;
  *) echo "Använd render eller encode" >&2; exit 2 ;;
esac
for n in {1..150}; do
  printf -v path '%s/%04d.png' "$dir" "$n"
  test -s "$path" || { echo "Saknad bild $path" >&2; exit 1; }
done
ffmpeg -v error -n -framerate 30 -start_number 1 -i "$dir/%04d.png" -frames:v 150 \
  -vf "nlmeans=s=6:p=5:r=11,eq=saturation=1.09,setsar=1,format=yuv420p" \
  -an -c:v libx264 -preset fast -crf 15 -movflags +faststart "$dir/$name.mp4"
