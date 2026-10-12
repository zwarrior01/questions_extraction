# Codex task 2: improved nephron picture (Figs 16.5 + 16.6)

Branch `figs/physiology-images`, folder `experiments/notes_gen/art/image_prompts/physiology/`. Same rules as
`CODEX_TASK.md`, for the ONE manifest entry with `"prompt": "fig16_5_v2.md"` and `"status": "todo"`. Do not
regenerate or change any other picture or entry.

1. Generate from `fig16_5_v2.md` exactly as written, portrait 1024x1536, quality high, opaque PNG.
   Save the model's output as it is. Do NOT shrink it, pad it or place it on a larger canvas; if the model returns a
   different size, keep that size and record it in the manifest.
2. Check it, and regenerate (up to 4 tries) if any of these is true:
   - any text, letters, numbers, labels, arrows or watermark;
   - the vasa recta are not ONE continuous hairpin loop (red down, blue up) that starts from the efferent arteriole;
   - the collecting duct has side branches or twigs;
   - the afferent arteriole is not clearly wider than the efferent arteriole;
   - the tubule order is wrong: capsule -> PCT -> descending limb -> thin ascending -> thick ascending -> DCT ->
     collecting duct;
   - the three background bands do not span the full width, or the drawing touches an edge.
   Keep the best try as `generated/fig16_5_v2.png`; others as `generated/fig16_5_v2_try<N>.png`.
3. Update that manifest entry: `status` ("done" or "needs_review"), `tries`, `model`, `size` actually produced,
   `notes` (one line on anything still wrong).
4. Do not read or write the database. Do not edit other files. Commit only `generated/fig16_5_v2*.png` and
   `manifest.json`, and push to `figs/physiology-images`. No PR, no other branch.
