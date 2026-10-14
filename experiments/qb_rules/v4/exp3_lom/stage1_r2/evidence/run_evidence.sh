#!/usr/bin/env bash
# Re-run every Stage 1 probe and failure-mode reproduction; write each output to outputs/<name>.txt with a header
# (git commit, date, command). Usage: bash run_evidence.sh   (from anywhere; needs node and the project venv)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../../../.." && pwd)"
PY="$ROOT/.venv/bin/python"
SHA="$(git -C "$ROOT" rev-parse --short HEAD)"
mkdir -p "$HERE/outputs"
for f in "$HERE"/stage1_probes/* "$HERE"/coverage_audit_probes/* "$HERE"/failure_modes/*; do
  [ -f "$f" ] || continue
  case "$f" in *.js) cmd=(node "$f");; *.py) cmd=("$PY" -B "$f");; *) continue;; esac
  name="$(basename "$(dirname "$f")")__$(basename "$f")"
  { echo "# $name | commit $SHA | $(date -u +%Y-%m-%dT%H:%M:%SZ) | ${cmd[*]##*/}"; (cd "$ROOT" && PYTHONDONTWRITEBYTECODE=1 timeout 120 "${cmd[@]}" 2>&1); echo "# exit $?"; } > "$HERE/outputs/$name.txt"
  echo "$name: $(tail -1 "$HERE/outputs/$name.txt")"
done
