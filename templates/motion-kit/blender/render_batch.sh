#!/bin/sh
# Render the iso scenes one after another (heat rule: one heavy job, 60 s cool-down), then encode each with NVENC.
# Usage: sh render_batch.sh <out_dir> <WxH> <scene...>
OUT="$1"; SIZE="$2"; shift 2
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT"
for s in "$@"; do
  echo "$(date +%H:%M:%S) start $s"
  "$B" -b --factory-startup -P "$HERE/iso_scenes.py" -- "$s" "$OUT/frames" 12 "$SIZE" > "$OUT/$s.blender.log" 2>&1 || { echo "FAILED $s"; continue; }
  ffmpeg -hide_banner -loglevel error -y -threads 4 -framerate 30 -i "$OUT/frames/$s/f_%04d.jpg" -c:v h264_nvenc -preset p5 -cq 18 -pix_fmt yuv420p -r 30 "$OUT/bl_$s.mp4" && rm -rf "$OUT/frames/$s"
  echo "$(date +%H:%M:%S) done $s"
  sleep 60
done
echo "$(date +%H:%M:%S) batch complete"
