# Study note spec v3 ("teacher")

v3 replaces v2's **voice and rules**. v2 stays in force for everything technical: inline markup, block fields,
figure placement and linking, quick lines, concepts, the JSON shape (`note_spec_v2.md` sections "Inline markup",
"Block types", "Figures", "Output JSON shape"). Where the two disagree, v3 wins.

**The model note is `claude_notes/phy11_ch6/t67.py` (6.7 Torque and angular momentum).** Read it before writing.
Match its method, depth and tone, not its wording.

## The goal

v2 notes were a compressed textbook. A v3 note is **a very good teacher explaining the topic to an average Class 11
student** (CBSE + NEET/JEE), so that the student understands it from the note alone and can solve exam questions on it.
Faithful to the textbook (every fact, definition, equation, example and figure of the section is there, and nothing
contradicts it), but it **teaches**: it adds the pictures, reasons, numbers, traps and practice a teacher adds.

## The teaching method (every subtopic)

1. **Picture first.** Open with an everyday situation or a contrast the student can see (a door, a spanner, two
   balls). Ask the student to **predict** before a figure plays or a case is shown.
2. **Then the exam definition**, in the book's wording (`definition` block).
3. **The formula with every symbol** (`formula` block with `where`), its unit and dimensions, and when it is zero
   or largest **only where exams ask it** (torque: yes; moment of inertia: no).
4. **The why.** Every formula and rule gets its reason in plain words ("only the part of the force across r turns").
   A derivation is a `derivation` block with a reason on every line.
5. **Numbers inside the explanation.** Right after a formula, put the topic's story numbers in: what doubles, what
   becomes zero. Students learn the formula by watching it work.
6. **Traps.** The real wrong answers students give (r⊥ is not OP; straight-line motion can have l; zero torque is not
   zero force). 1-3 per subtopic. The ones every student must see are `level: core` (as in t67's `CORE(TRAP(...))`).
7. **How to solve.** A `tip` with the steps (fix the origin, choose the formula, check). Every worked example starts
   with a **"Which rule?"** line, then the steps, then a check of the answer (units, a limiting case, perpendicularity).
8. **Practice that tests understanding.** The `check` MCQs test the idea, not recall; every wrong option is a real
   mistake, and its `why` says what that mistake is. Add a "your turn" `faded` example or a `spot_mistake` under a
   worked example where it helps (explainer chips, see below).

## One story per topic

Choose **one situation with fixed numbers** (6.7: a 0.8 m door and a 20 N push) and use it through the topic: the
contrast, the lab, the formula cards, the table, the first worked example. New numbers only for new situations
(the book's examples, a "your turn"). Colours follow the quantity, the same everywhere in the topic
(t67: force blue, distance green, torque red).

## Presentation tools (use them; they are what makes a v3 note)

| Tool | Use it when | How (see t67.py) |
|---|---|---|
| `contrast` block | two cases that differ in one thing (same force at two places; a path through O vs missing O; speed vs velocity) | `CONTRAST(id, title, figure, sides, verdict)`: one shared scene, two coloured columns of facts, one verdict sentence |
| `cards` block | two formulas or two methods side by side, each worked with the same numbers (τ = rF⊥ vs τ = r⊥F; F = dp/dt vs τ = dl/dt) | `CARDS(id, title, cards)`; each card: `title`, `tone`, `latex` (list of lines, no `$`), `result` |
| lab: a figure with `presets` and `cards: true` | a formula with 2-3 variables the student should explore | a `figure` block of a tool that has sliders, plus `presets` (named cases, 3-5) and `cards: true` (big coloured live numbers) |
| `faded` / `spot_mistake` chips | after a worked example: "your turn" with choices, or one wrong line to find | `SEE(EX(...), {...})`, data shapes in `frontend/notes/explainer-catalog.js` |
| `table` | every case of the story in one place; a summary of "when is it zero" | as v2 |
| `derivation` | any derivation | as v2, a reason on every line |

Tones: `blue`, `green`, `red`, `amber`. Scene tools available for ch6 include `door_torque`, `paths_about_point`,
`cross_product`, `line_angular_momentum`, `rod_forces`, `moment_of_inertia`, `axis_rotation`, `centre_of_mass`
(full list: `frontend/notes/figures-phys.js` header). **Never invent a tool name or a parameter**: read the tool's
`params` and `controls` in figures-phys.js first. If no tool can show what the lesson needs, write the need in
`FIGURE_REQUESTS.md` (what it must show, its sliders and cases) and teach without it; Claude builds new tools.

## Voice

- Talk to the student the way a good teacher does: short sentences, plain words, direct ("Push at the edge.",
  "Predict first:"). No filler openers ("Let's", "Now here's the catch", "Imagine", "Now the payoff").
- **Hard words**: every technical word the book does not define is explained in plain words the first time, or
  avoided. Never "inertial frame", "to first order", "central force" without a plain explanation.
- Exam definitions keep the book's wording; everything else is your own plain wording.
- **No pedantic caveats.** Never write what no student would ask: "no maximum without a bound on distance", "for
  nonnegative masses", "this does not claim that…", "these are two separately prepared rotations". A caveat belongs
  in the note only if it prevents a real exam mistake.
- **Say each thing once.** One table per set of values (never a figure of a table and the same table again); no
  paragraph that only lists names already in a table.
- **The opening picture shows the thing itself** (the rod spinning, the door turning), not a chart of numbers about it.
- Never mention "the textbook" or "the book" except in a worked example title ("(Example 6.5)").

## Order

Teach in the order that builds understanding (each idea uses only what came before). Keep the given subtopic `key`,
`id` and `name` exactly, but you may order the subtopics differently from the list you are given (the database list
is sometimes scrambled; t67 teaches torque → l of a particle → dl/dt = τ → system → conservation).

## Must-haves per topic (the reviewer checks each)

- every textbook fact, definition, equation, worked example and figure of the section (as v2);
- each subtopic: picture first, formula with symbols, the why, numbers in, at least one trap, a `check` at the end
  (2 MCQs + explain), and at least one `list` or `table`;
- the topic: one story; at least one `contrast`, one `cards` and one lab (a figure with `presets` + `cards`) where the
  content has a formula with variables; every worked example starts with "Which rule?" and ends with a check;
- every number correct (recompute every calculation; the reviewer will);
- `python experiments/notes_gen/claude_notes/check_chapter.py <chapter_id> --fix` reports 0 problems.
