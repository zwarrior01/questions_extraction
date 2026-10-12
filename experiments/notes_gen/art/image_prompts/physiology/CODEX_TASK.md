# Codex task: generate the Human Physiology figure pictures

Work in `experiments/notes_gen/art/image_prompts/physiology/`. Everything you need is in this folder.

1. Read `manifest.json`. For every entry with `"status": "todo"`, generate ONE image from the text of its `prompt`
   file, sent as the image prompt exactly as written (do not shorten, rephrase or add to it). Use the entry's `size`
   (1024x1536 is portrait, 1536x1024 landscape), quality high, an opaque white background (not transparent), PNG.
   Start with `fig19_1` and finish it before the others.
2. Save it at the entry's `output` path (inside this folder, e.g. `generated/fig19_1.png`).
3. Check the picture yourself before accepting it. Regenerate (up to 3 tries) if any of these is true:
   - it has ANY text, letters, numbers, labels, leader lines, arrows or a watermark;
   - a structure listed in the prompt is missing, or two listed structures are merged into one blob;
   - the background is not plain white (the nephron's three pale bands in `fig16_5` are the only exception);
   - the drawing touches or is cut off at an image edge.
   Keep the best try. Earlier tries may be saved as `generated/<name>_try<N>.png`.
4. Update the entry in `manifest.json`: `"status": "done"` (or `"needs_review"` if no try passed all checks),
   `"tries": N`, `"notes"`: one line on anything that still looks wrong, `"model"`: the image model used.
5. Do not edit any file outside this folder. Do not change the prompt files. Do not read or write the database.
6. Work on the branch `figs/physiology-images`. When done, commit only this folder's `generated/` images and
   `manifest.json`, and push to `figs/physiology-images`. Do not push to any other branch and do not open a PR.
