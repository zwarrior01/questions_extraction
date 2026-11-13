# Figkit session 2 — 2026-11-13

Base: latest `claude/question-factory`, commit
`0b709daa550e582c05bbebe013abf332eb504b29`.
Branch: `codex/figkit-2026-11-13-2`.

Read the complete current FIGKIT.md and REVIEW.md and all three session-1
Reviewer sections before starting. Used bundled handwriting fonts throughout.
No prior session changes were reapplied; the reviewed/promoted book tools were
left untouched.

| Tool | Check rounds | Final sheet examples | Errors | Warnings |
|---|---:|---:|---:|---:|
| string_drop | 2 | 9 | 0 | 0 |
| wire_load_tests | 1 | 4 | 0 | 0 |
| rotating_rod | 2 | 9 | 0 | 0 |
| oblique_section | 4 | 9 | 0 | 0 |
| rod_end_load | 4 | 12 | 0 | 0 |
| columns_compare | 2 | 5 | 0 | 1 |
| mountain_pair | 2 | 3 | 0 | 0 |

Each tool has a separate `figkit: <tool>` commit containing only its lab block
and its review. Each final sheet was opened and inspected at 360 and 720 px,
including every example. Individual reviews answer all fourteen questions and
record corrections, warning dispositions and kit/check issues.

Made: release/taut/lowest states for string and floor spring; independent tests
of the same wire under different loads; rotating rod with centre/end axis and
material element; inclined cross-section and resolved forces; oblique end load
with optional deformation; qualitative column/end-profile comparisons; and
paired mountains with independent givens and unknown schematic heights.

All official brief checks were executed. Supplemental copies outside the
checkout added symbols-only deformed rod and pure axial/shear deformation
cases, and a three-column case at size limits with all end profiles. No original
example, assertion or check was removed. The final rod and column sheets include
these supplemental examples. Ten additional invalid-input cases confirmed
rejection of bad array sizes, ambiguous loads, negative lengths, invalid column
sizes/end types, missing/zero mountain data, impossible string geometry,
zero stiffness and zero bar area. `git diff --check` passed.

The only remaining warning is the missing-values flag on columns_compare:
its numeric params only set geometry, and it prints no numeric data. That is
explained in its review. No warnings were hidden. Reference-tool findings were
not changed; references were inspected for visual style, not treated as passing
examples to copy indiscriminately.

No known unresolved layout issue remains in the inspected examples. These are
question figures, not measurement drawings: string x and optional end-load
deformations are illustrative, wire length differences are magnified, very small
rod lengths retain a visible minimum, and mountain heights intentionally reveal
no answer ratio. Nested inputs outside the explicit examples still warrant the
usual review; figkit does not automatically vary nested arrays/objects.

Reproduction, from experiments/figkit on this environment:

```bash
export PLAYWRIGHT_BROWSERS_PATH=/workspace/environment-setup/playwright
./run.sh check string_drop --brief briefs/string_drop.json
./run.sh check wire_load_tests --brief briefs/wire_load_tests.json
./run.sh check rotating_rod --brief briefs/rotating_rod.json
./run.sh check oblique_section --brief briefs/oblique_section.json
./run.sh check rod_end_load --brief briefs/rod_end_load.json
./run.sh check columns_compare --brief briefs/columns_compare.json
./run.sh check mountain_pair --brief briefs/mountain_pair.json
```

Supplemental briefs are `/workspace/environment-setup/rod-end-extended.json`
and `/workspace/environment-setup/columns-extended.json`; pass their absolute
paths to --brief to reproduce the expanded final sheets. Generated reports and
screenshots stay in ignored out/ directories. Only the seven new lab blocks and
reviews/ changed. Never ran promote or edited the book packs, kit, fonts or checks.
