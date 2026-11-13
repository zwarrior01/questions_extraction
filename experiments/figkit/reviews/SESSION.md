# Figkit session — 2026-11-13

Base: `claude/question-factory` at `dfea4aa5bf9312117b6e00dd6dd665deced57156`.
Work branch: `codex/figkit-2026-11-13`.

| Tool | Check rounds | Final official examples | Errors | Warnings |
|---|---:|---:|---:|---:|
| pulley_wire | 3 | 9 | 0 | 0 |
| rods_between_plates | 4 | 6 | 0 | 0 |
| torsion_shaft | 4 | 9 | 0 | 1 |

Each final sheet was opened and inspected at phone/laptop widths. Each tool's
review answers all fourteen REVIEW.md questions for every rendered example.
Each tool and its review has its own `figkit: <tool>` commit.

Made a continuous wire over a supported pulley with proportional original
lengths, two hanging loads, tension arrows and magnified end displacements;
parallel/series composite rods with fixed supports, proportional widths/series
lengths and compressive reactions; and a twisted circular shaft with original
and helical surface lines, curved torque, free-end φ view and surface θ detail.

Additional checks used copies of the original briefs outside the checkout,
adding cases without removing or weakening any original examples. Rod checks
covered one/three rods, unequal areas/lengths, optional Y/α, zero temperature rise
and series symbols. Torsion checks covered a tiny given angle, a small given
modulus and omitted angle/modulus. All supplemental checks had zero errors.

The one remaining warning is figkit failing to recognise `rad` as a unit; it is
explained in torsion_shaft.md. No warnings were suppressed. No known clipping or
overlapping labels remain in the inspected cases. The pulley extensions are
magnified separately and the shaft's radius/angles are illustrative enlargements,
as the drawings explicitly say; these pictures must not be used to measure the
numeric answer. Tiny/large inputs beyond the inspected cases still merit normal
review, particularly extreme nested rod dimensions, which figkit does not vary.

References inspected: kit_demo, hanging_wires, pulley_blocks, stress_body and
shear_slab. Existing reference-tool findings are noted in the individual reviews;
the reference tools and checking kit were left unchanged.

To reproduce on this machine, from experiments/figkit:

```bash
export PLAYWRIGHT_BROWSERS_PATH=/workspace/environment-setup/playwright
./run.sh check pulley_wire --brief briefs/pulley_wire.json
./run.sh check rods_between_plates --brief briefs/rods_between_plates.json
./run.sh check torsion_shaft --brief briefs/torsion_shaft.json
```

Playwright Chromium was installed in that writable external cache because the
default home cache is not writable. No run.sh or kit changes were needed.
Generated reports/sheets remain in ignored out/ directories. Only the three new
tool blocks in figures-lab.js and reviews/ were changed. Never ran promote;
the book packs remain untouched.
