#!/bin/bash
# Sequential benchmark of the 5 s Bench scene at three settings.
cd ~/manim-test
M=.venv/bin/manim
run() {
  local label=$1; shift
  local s=$(date +%s.%N)
  nice -n 10 $M render --disable_caching "$@" smoke.py Bench > logs_bench_$label.txt 2>&1
  local e=$(date +%s.%N)
  echo "$label $(echo "$e - $s" | bc)"
}
run ql -ql
run qm -qm
run 1080p30 -r 1920,1080 --fps 30
echo DONE
