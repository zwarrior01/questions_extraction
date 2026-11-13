#!/usr/bin/env bash
# figkit runner: ./run.sh <command> ...   (see figkit.py for the commands)
# Uses this server's ready Python (Playwright + Pillow + Chromium) when it exists; elsewhere sets up .venv once.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ -x "$HOME/manim-test/.venv-shot/bin/python" ]; then
    PY="$HOME/manim-test/.venv-shot/bin/python"
    export LD_LIBRARY_PATH="$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
else
    if [ ! -x "$HERE/.venv/bin/python" ]; then
        python3 -m venv "$HERE/.venv"
        "$HERE/.venv/bin/pip" install -q playwright pillow
        "$HERE/.venv/bin/python" -m playwright install --with-deps chromium || "$HERE/.venv/bin/python" -m playwright install chromium
    fi
    PY="$HERE/.venv/bin/python"
fi
command -v node >/dev/null || { echo "figkit needs node (the library is checked with it)"; exit 1; }
cd "$HERE"
exec "$PY" figkit.py "$@"
