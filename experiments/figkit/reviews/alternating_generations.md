# alternating_generations — author visual review

Brief: `../briefs/alternating_generations.json`. Inspected final `out/alternating_generations/sheet.png` at 360 and 720 px after the last change. Automated result: **0 errors, 0 warnings**. Compared kit_demo and the attempted existing cycle rendition before drawing. This review is for the authoring handoff; promotion belongs to the reviewer.

The first sheet revealed black node fills: `--sticky-gray` was unset in the harness. Added the permitted neutral token fallback, reran the full check, and looked at the new sheet. The final boxes have light neutral fill and readable ink text in both examples.

## example / F2.1 spore formation gap

1. Yes — exactly five stages, with multicellular diploid sporophyte, haploid spores, multicellular haploid gametophyte, haploid gametes and diploid zygote, in the correct order. X sits on the sporophyte-to-spore transition.
2. Yes — qualitative process diagram, with no dimensional proportions claimed. Both multicellular generations are explicitly marked.
3. Yes — arrows show every transition and the returning growth path, with ploidy states on both sides of the missing division.
4. Yes — a coherent board schematic of a haplodiplontic cycle; no extra multicellular generation or reversed arrow.
5. Yes — all stage names, ploidy labels, X and Fusion remain readable in the phone column.
6. Yes — labels sit in separate boxes or beside arrows; none touch outlines or other labels.
7. Yes — no clipped stage, arrowhead, word or return path. The smallest annotation is 18 SVG units at W=420.
8. Yes — only structural ploidy symbols n and 2n are shown, with no computed chromosome counts.
9. Yes — n and 2n are symbols for relative ploidy, not replaceable data values; no values mode is needed.
10. Yes — the missing process is not named anywhere in this example. The printed Fusion label belongs to the other transition.
11. Yes — kit handwriting, ink structures, neutral fill and pencil annotation; line weights match the reference style.
12. Yes — a calm vertical sequence with a separate return path, adequate margins and no explanatory clutter.
13. Yes — enum endpoint is sound; no numerical extremes exist.
14. Yes — covers F2.1 exactly.

Verdict: OK.

## gamete fusion gap

1. Yes — same correct stages and directed loop; X moves to the gamete-to-zygote transition, while Meiosis labels sporophyte-to-spore formation.
2. Yes — the schematic makes no dimensional claims; multicellular stages remain explicit.
3. Yes — all changes of generation and ploidy remain indicated by arrows and labels.
4. Yes — biologically consistent haplodiplontic alternation.
5. Yes — stage names, Meiosis and X remain readable on a phone.
6. Yes — labels stay clear of arrows and box outlines.
7. Yes — nothing cut off or cramped at either tested width.
8. Yes — relative ploidy symbols only, no worked numbers.
9. Yes — the symbols n and 2n preserve the meaning of the diagram.
10. Yes — neither fusion nor syngamy is printed in this gap mode; the other process label does not answer its question.
11. Yes — same kit palette, neutral fills, line weights and handwriting.
12. Yes — balanced sequence and return path.
13. Yes — the second enum mode changes both X and the revealed process correctly.
14. Yes — covers the second brief example, and demonstrates reuse for the alternative missing transition.

Verdict: OK.

## Kit requests

None. The shared kit can draw the stages and directed transitions.

## Figkit issues

No errors or warnings remain for this tool. A neutral CSS token without a fallback can render black without an automated contrast warning; visual inspection caught and fixed this. The existing cycle tool at the attempted F2.1 params reported overlapping top labels and had text too small for this use. Its registration/parts failures were left unchanged, and the chapter uses the new tool instead.
