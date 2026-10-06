# Chemistry 11 Ch 1 notes: Muse contributor vs GPT-5.6 Terra (Oct 6, 2026)

## Setup

Both models got the same production prompt for §1.1–1.8 and §1.10:
- spec v2;
- Claude's §1.9 Percentage Composition note as the style example;
- the section's figure-bank figures (their Explore versions);
- the Terra textbook text.

Each model then ran the same checks with one repair round. Notes are in
`frontend/notes/data/chapters/cmp-63b0bfb0-{muse,terra}/`. Claude reviewed them without editing them.

## Numbers

| | Muse 1.3 contributor | GPT-5.6 Terra |
|---|---|---|
| Cost | $0.041 (≈ ₹3.6) | $0 (free offer; 2.5M tokens/day) |
| Input tokens | 187k | 181k |
| Output tokens | 113k | 85k (25% fewer) |
| Time per section | 68–959 s | 28–423 s |
| Problems found by checks, first drafts | 47 | 53 |
| Problems left after the one repair round | 5 | 13 |
| Jev coverage: covered / partly / missing | 405 / 4 / 2 | 397 / 8 / 6 |

Notes on these numbers:
- The time figures are for 6 sections running in parallel.
- Of the problems left after repair, Muse's are all pipeline problems; 4 of Terra's are recaps over 8 lines.

## Claude's review: edits each note would need

Counts are content edits a reviewer must make. "pipe" marks problems the pipeline caused for both models; these
are not counted against either model.

| § | Muse | Terra | Main points |
|---|---|---|---|
| 1.1 | 4 | 2 | **pipe:** the keyword list includes the chapter's Objectives box, so both models padded the section. Muse added an objectives list and a garbled "Significant figures / significant figures" preview table. Terra invented a whole third subtopic (sig figs, stoichiometry) and the line "the phrase *and accuracy* emphasises…". |
| 1.2 | 3 | 2 | **Muse:** a bad MCQ (two options don't answer the question); a filler line; glucose listed under "separation of mixtures". **Terra:** invented daily-life examples (soil, brass, steel); explains "viz." and puts it in the recap. **pipe:** both describe the book figure, not the Explore jar. |
| 1.3 | 3 | 2 | **Muse:** a duplicated MCQ option ("a volumetric flask" twice); links "analytical balance" to the beam; invents a glass box; garbled thermometer sentence. **Terra:** keeps the given subtopic order (density before volume and mass, **pipe**), which Muse fixed; thermometer narration. |
| 1.4 | 0 | 1 | Both excellent: scientific notation, sig figs, rounding, unit factors all correct. Terra leaves out the precision and accuracy definition sentences. |
| 1.5 | 3 | 1 | **Muse:** an invented "atomic vs molecular" gloss; gives Cannizaro credit for explaining Gay-Lussac's law; awkward figure links. **Terra:** mild repetition only; its Avogadro section is ordered well. |
| 1.6 | 2 | 1 | **Muse:** an invented definition of "atom"; filler. **Terra:** its trap only restates the text. |
| 1.7 | 0 | 1 | **Terra** puts Problem 1.1 (glucose) under formula mass, which is the book's order but weaker for teaching. |
| 1.8 | 0 | 1 | **Terra:** a derivation step whose "why" is meaningless. |
| 1.10 | 2 | 1 | All numbers correct in both (Problem 1.5: H₂ limiting, 56.1 kg NH₃; 2.79 m). **Muse:** nonsense memory hook; invented claim "molality is not used for dilution". **Terra:** leaves out "trial and error". |
| **Total** | **17** | **12** (+4 recap trims) | |

Style:
- **Terra** is closer to the reference voice. Its prose is precise and well ordered, units are written properly
  (`\mathrm{kg}`), and derivations have meaningful whys (for example, the explicit "4.96 × 10³ < 5.36 × 10³" step).
  It overruns the 8-line recap limit and sometimes adds unrequested material: the 1.1 subtopic and the 1.2 examples.
- **Muse** writes more extras (topper, hook, tip), which are sometimes useful and sometimes filler. It uses heavy
  bold, more often makes small invented glosses, and produced two broken MCQs. It follows the book's order better
  when the given order is wrong.
- **Facts:** neither model made an arithmetic error. Both copied two misprints from the source text: "paper … 17th
  century" (I-tsing was 7th century) and "minimum" (minium).

## Pipeline problems found (free code fixes, needed for either model)

1. **Figure params:** bank figure params were rewritten as LaTeX (`"formula": "$H_2O$"`). **Fixed:**
   `notes_core.restore_bank_figures`.
2. **Explore figures:** the model is not told what an Explore figure shows, so both described the book figure.
   Pass `why` in `figures_section`.
3. **Keyword check:** it takes words from the chapter Objectives box, and the coverage check demands the box.
   Exclude the box.
4. **Subtopic order:** `order_subtopics` gave a non-book order for §1.2 and §1.3. Order by the x.y.z section
   numbers (`subtopics.section_number`).
5. **Misprints:** source misprints should go on a list for the reviewer.

## Recommendation

Terra needs fewer content edits (12 vs 17), writes 25% fewer output tokens, is faster, and costs nothing under the
offer. Muse is ahead only on Jev coverage (2 vs 6 missing) and on extras. **Terra is recommended, with Muse as the
fallback**, after the pipeline fixes 2–4.

If the Terra offer ends, Muse at about $0.04 per chapter is still cheap. Either way, Claude reviews every note before
publishing.
