# Review of round 1 (Claude, 2026-11-01)

Checked from Git (`codex/mplane-recipes` @ 2c4bee2), not from Codex's report.

- `check_recipe.py`: **28 of 28 OK** (structure, parts, colours, links).
- Expander (Terra writes the working, node validates, Terra compares answers) on all 28: **27 built, 1 not (4.25)**. Cost of the whole run with reruns: about 250k tokens on gpt-5.6-terra.
- First pass was 16 of 28. The 12 failures were almost all **my expander**, not Codex's recipes: symbolic steps (no numbers) had no block to use, `\mathbf \vec \hat \quad \iff \approx < >` and `,` were not in the derive LaTeX subset, `\theta`/`\frac` in JSON were turned into tab/form-feed, the answer comparer saw no text for text-only recipes, a fraction squared could not be written. All fixed in the tools (commit after 5dfe3bb) and the expander.
- 4.25 still fails: the model writes a wrong exact value for 4π²R/T² (big numbers) three times and the value check refuses it. The check works; the step needs simpler intermediate numbers.
- Real catches by the checks: a wrong sign in a derive chain (planted), a wrong exact value (4.25), wrong colours, values not matching the variable table.
- Codex's holds look right on reading (4.12, 4.20, 4.22, 4.26, 4.29); not yet independently verified. Codex's two claims about the textbook answers (4.29 45 s, 4.30 minimum height) need a physics check before we rely on them.
- Not run by Codex (it has no API/Node): expander and rendering. That is why the first pass had failures.

Format limits found (Codex list plus mine): no matching step, no multipart answer, claims `verdict` meaning for "choose the incorrect one" (now documented: true = the option is one of the answers), no air-drag/incline/3D/moving-frame figure, vector_diagram links only broad parts.
