#!/usr/bin/env bash
# the question factory without an API: ./qf.sh <command> ...   (python qf.py for the list)
# Sets up .venv here once (sympy, pint, jsonschema, playwright + Chromium, pillow), then runs qf.py.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ ! -x "$HERE/.venv/bin/python" ]; then
    python3 -m venv "$HERE/.venv"
    "$HERE/.venv/bin/pip" install -q -r "$HERE/requirements.txt"
    "$HERE/.venv/bin/python" -m playwright install chromium >/dev/null 2>&1 || "$HERE/.venv/bin/python" -m playwright install --with-deps chromium
fi
# this server keeps Chromium's system libraries in the home folder
[ -d "$HOME/.local/opt/chrome-deps" ] && export LD_LIBRARY_PATH="$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
command -v node >/dev/null || { echo "the factory needs node (figures and checks run the app's own JavaScript)"; exit 1; }
cd "$HERE"
exec "$HERE/.venv/bin/python" qf.py "$@"
