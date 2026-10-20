#!/bin/bash
# Usage: final.sh <video_dir> <out_name> <Scene...>
# Final 1080p30 render of each scene (one at a time, nice), then ffmpeg concat.
cd ~/manim-test
VDIR=$1; OUT=$2; shift 2
t0=$(date +%s)
./render_qa.sh "$VDIR" -r 1920,1080 --fps 30 -- "$@"
LIST="$VDIR/concat.txt"; : > "$LIST"
for S in "$@"; do
  f=$(ls "$VDIR"/media/videos/scenes_*/1080p30/$S.mp4) || { echo "MISSING $S"; exit 1; }
  echo "file '$PWD/$f'" >> "$LIST"
done
mkdir -p out
nice -n 10 ffmpeg -loglevel error -y -f concat -safe 0 -i "$LIST" -c copy "out/$OUT.mp4"
echo "TOTAL_SECS $(( $(date +%s) - t0 ))"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "out/$OUT.mp4"
echo FINALDONE
