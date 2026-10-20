#!/bin/bash
# Usage: render_qa.sh <video_dir> <quality flags...> -- <Scene> [Scene...]
# Renders scenes one at a time (nice), and for -ql renders extracts QA frames:
#   qa/<Scene>/sheet_NN.png  (1 fps frames tiled 3x3)   qa/<Scene>/last.png
cd ~/manim-test
VDIR=$1; shift
FLAGS=()
while [ "$1" != "--" ]; do FLAGS+=("$1"); shift; done; shift
M=~/manim-test/.venv/bin/manim
for S in "$@"; do
  s=$(date +%s.%N)
  ( cd "$VDIR" && nice -n 10 $M render "${FLAGS[@]}" scenes_*.py "$S" ) > "$VDIR/logs/$S.log" 2>&1
  rc=$?
  e=$(date +%s.%N)
  echo "$S rc=$rc secs=$(echo "$e - $s" | bc)"
  grep -h "SAFE-AREA" "$VDIR/logs/$S.log" | head -5
  if [ "${FLAGS[0]}" = "-ql" ] && [ $rc -eq 0 ]; then
    f=$(ls "$VDIR"/media/videos/scenes_*/480p15/$S.mp4)
    d="$VDIR/qa/$S"; rm -rf "$d"; mkdir -p "$d"
    nice -n 10 ffmpeg -loglevel error -i "$f" -vf "fps=1,scale=640:-1,drawtext=text='%{pts\:hms}':x=8:y=8:fontcolor=yellow:fontsize=20,tile=3x3" "$d/sheet_%02d.png"
    nice -n 10 ffmpeg -loglevel error -sseof -0.1 -i "$f" -update 1 -frames:v 1 "$d/last.png"
    echo "  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"
  fi
done
echo ALLDONE
