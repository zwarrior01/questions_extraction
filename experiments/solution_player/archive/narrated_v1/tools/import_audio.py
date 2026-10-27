"""Copy the narration clips one spec needs from pipeline2 and convert them to AAC (.m4a) plus an Opus (.webm) copy. No TTS, no network.

    python3 tools/import_audio.py SECA_Q003

For every 'say' in questions/<id>.json the clip key is md5(text)[:12] (same as pipeline2 kit.py). A clip that is
missing in ~/manim-test/pipeline2/audio/clips is reported and skipped: the step then shows 'no narration yet'.
Run tools/solspec.py build afterwards to attach the clips to the built spec.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.expanduser("~/manim-test/pipeline2/audio/clips")
OUT = os.path.join(ROOT, "player", "audio")


def says(spec):
    for b in spec["beats"]:
        if b.get("say"):
            yield b["id"], b["say"]
        if b.get("reveal"):
            yield b["id"] + ".reveal", b["reveal"]["say"]


def main(qid):
    with open(os.path.join(ROOT, "questions", qid + ".json")) as fh:
        spec = json.load(fh)
    os.makedirs(OUT, exist_ok=True)
    made = have = miss = 0
    for bid, text in says(spec):
        k = hashlib.md5(text.strip().encode()).hexdigest()[:12]
        src, dst, opus = os.path.join(CLIPS, k + ".wav"), os.path.join(OUT, k + ".m4a"), os.path.join(OUT, k + ".webm")
        if os.path.exists(dst) and os.path.exists(opus):
            have += 1
            continue
        if not os.path.exists(src):
            print(f"  missing clip for {bid} ({k}); it will show 'no narration yet'")
            miss += 1
            continue
        # speech, mono: AAC-LC 48 kb/s plays in iOS WKWebView and Android WebView alike
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-c:a", "aac", "-b:a", "48k",
                        "-movflags", "+faststart", dst], check=True)
        # Opus 24 kb/s copy for browsers without an AAC decoder (open-source Chromium, some desktop Linux)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-c:a", "libopus", "-b:a", "24k", opus], check=True)
        made += 1
    print(f"{qid}: {made} converted, {have} already there, {miss} missing -> {OUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
