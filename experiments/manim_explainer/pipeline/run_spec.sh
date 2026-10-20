#!/bin/bash
# Usage: run_spec.sh <spec.json> qa|final
#   qa:    -ql render of every beat + 1 fps contact sheets in out/<id>/qa/<Scene>/
#   final: 1080p30 render of every beat, concatenated to out/<id>.mp4
# Renders one scene at a time with nice; logs to out/<id>/logs/.
cd ~/manim-test/pipeline
SPEC=$(realpath "$1"); MODE=$2
ID=$(basename "$SPEC" .json)
M=~/manim-test/.venv/bin/manim
OUT=out/$ID; mkdir -p "$OUT/logs"
SCENES=$(~/manim-test/.venv/bin/python render_spec.py "$SPEC")
if [ "$MODE" = "final" ]; then FLAGS=(-r 1920,1080 --fps 30); Q=1080p30; else FLAGS=(-ql); Q=480p15; fi
t0=$(date +%s)
for S in $SCENES; do
  s=$(date +%s)
  SPEC="$SPEC" nice -n 10 $M render "${FLAGS[@]}" --media_dir "$OUT/media" render_spec.py "$S" > "$OUT/logs/$S.log" 2>&1
  rc=$?
  echo "$S rc=$rc secs=$(( $(date +%s) - s ))"
  grep -h "SAFE-AREA" "$OUT/logs/$S.log" | head -3
  [ $rc -ne 0 ] && grep -h -A12 Traceback "$OUT/logs/$S.log" | tail -14
  if [ "$MODE" = "qa" ] && [ $rc -eq 0 ]; then
    f="$OUT/media/videos/render_spec/$Q/$S.mp4"; d="$OUT/qa/$S"; rm -rf "$d"; mkdir -p "$d"
    nice -n 10 ffmpeg -loglevel error -i "$f" -vf "fps=1,scale=640:-1,drawtext=text='%{pts\:hms}':x=8:y=8:fontcolor=yellow:fontsize=20,tile=3x3" "$d/sheet_%02d.png"
  fi
done
if [ "$MODE" = "final" ]; then
  : > "$OUT/concat.txt"
  for S in $SCENES; do echo "file '$PWD/$OUT/media/videos/render_spec/$Q/$S.mp4'" >> "$OUT/concat.txt"; done
  nice -n 10 ffmpeg -loglevel error -y -f concat -safe 0 -i "$OUT/concat.txt" -c copy "out/$ID.mp4"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$ID.mp4"
fi
echo "TOTAL_SECS $(( $(date +%s) - t0 ))"
echo ALLDONE
