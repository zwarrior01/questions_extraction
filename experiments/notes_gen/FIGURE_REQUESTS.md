# Figure requests

Problems found while writing notes with the figure tools. Codex (or anyone writing notes) adds entries; Claude fixes
the figure, ticks the entry and pushes to `main`. Format:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

## Open

- [ ] 74482fa9-7501-42fb-b013-6ca5ea25bb09 chem12-01-fig-1-4 (Figure 1.4): the supplied surface animation exposes no part IDs (`parts: []`), so its solvent/solute explanation cannot link to a valid part. Add source-exposed solvent and solute part IDs; the unchanged v2 checker currently reports one missing figure-link problem. The note places and explains the animation without inventing a link.
- [ ] 74482fa9-7501-42fb-b013-6ca5ea25bb09 chem12-01-fig-1-5 (Figure 1.5): the source dump's explore parameters select `raoult` with `view: ideal, x2: 0.5`, showing two volatile components. The section needs the single-solvent line for a nonvolatile solute, from zero pressure at zero solvent mole fraction to pure-solvent pressure at unity. Retain a working interactive solvent-only view and expose its correct source parameters; the note currently identifies the supplied view as a two-component companion.
- [ ] 74482fa9-7501-42fb-b013-6ca5ea25bb09 chem12-01-fig-1-6 (Figure 1.6): the source dump's explore override selects `raoult` with `view: positive, x2: 0.4`; the negative-deviation panel of the textbook figure is absent from that live view. Provide both deviations or a positive/negative selector. The note teaches both signs and accurately captions the supplied positive-only view.

## Done
