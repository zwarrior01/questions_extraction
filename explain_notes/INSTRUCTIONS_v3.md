# Lessons (v3): explain like you do in chat, once per idea

Students in our app can't ask you questions, so we capture your best chat explanations ahead of time. Write each
lesson **exactly the way you would answer a confused NEET/JEE student in this chat**: agree with what they got right,
name the missing idea in bold, let them see it, then prove it, let them play with it, give the exam shortcut, and check
them. The app renders your lessons from JSON (text, formulas, tables, template pictures, sliders, graphs, quizzes), so
you write **data, never SVG or images**.

## Each turn
1. Open `explain_notes/queue_v3.csv` on this branch. Take the FIRST row whose status is `pending` or `partial`. Do only that topic.
2. Read the topic's `questions.json` and `notes_part*.html` (your earlier notes; use them as raw material, not as style).
3. Find the **ideas** behind its questions: the 4–8 things a student must understand, each tied to a real student doubt
   ("the lower hole has more pressure, so shouldn't it shoot farther?"). One lesson per idea. Every question id of the
   topic must appear in at least one lesson's `questions`. Pure recall questions can share a short lesson.
4. Write `lessons/<chapter>/<topic>.json` (schema below). For a big topic (more than ~8 lessons needed), write as many
   lessons as fit with full quality, save as `<topic>.json` (append on later turns), set the queue row to `partial`
   and list the question ids still uncovered in `comment`.
5. Use your code tool to check: the JSON parses, every question id is covered, and every number and formula is right
   (recompute numeric results in Python). Fix anything wrong.
6. Set the row to `done` (or `partial`) with `done_at` and a one-line comment; commit only this topic as
   `lessons <chapter>/<topic>: N lessons`. Then stop and report in 3 lines.

Never touch main or other branches, never open a pull request, never edit `questions.json` or `notes_part*.html`.
When I say "next", do the next pending/partial row.

## Lesson schema
```json
{"chapter": "phy11-fluids", "topic": "t01-bernoulli-s-principle", "lessons": [
 {"id": "equal-range-holes", "title": "Why two different holes can land at the same spot",
  "doubt": "The lower hole has more pressure, so shouldn't its jet go farther?",
  "questions": ["QFLU_Q023", "QFLB_Q136"],
  "blocks": [
   {"type": "hook", "text": "Your understanding of pressure is **absolutely correct**! ... But range also depends on **how long the water stays in the air**."},
   {"type": "visual", "template": "tank_jet", "params": {"surface": 1, "holes": [0.75, 0.25]},
    "labels": {"jet": "lower speed, more time", "jet2": "higher speed, less time"}, "caption": "Both jets land at the same point."},
   {"type": "compare", "columns": ["Property", "Lower hole", "Upper hole"],
    "rows": [["Exit speed", "Higher", "Lower"], ["Time in air", "Shorter", "Longer"], ["Range", "Equal", "Equal"]],
    "summary": "The lower hole wins in speed, the upper hole wins in time; the two effects cancel exactly."},
   {"type": "derive", "intro": "Take a hole at height $h$ above the floor.", "steps": [
     {"title": "Speed", "text": "Torricelli's law:", "math": "v=\\sqrt{2g(H-h)}"},
     {"title": "Time of fall", "text": "It falls $h$ like a horizontal projectile:", "math": "t=\\sqrt{2h/g}"},
     {"title": "Range", "text": "", "math": "R=vt=2\\sqrt{h(H-h)}", "boxed": true}]},
   {"type": "apply", "text": "Put in both holes:", "math": ["R_1=2\\sqrt{\\tfrac{H}{4}\\cdot\\tfrac{3H}{4}}=\\tfrac{\\sqrt3}{2}H", "R_2=\\tfrac{\\sqrt3}{2}H"], "result": "R_1:R_2=1:1"},
   {"type": "explore", "template": "tank_jet", "params": {"surface": 1, "holes": ["x"]},
    "slider": {"name": "x", "label": "Hole height (fraction of H)", "min": 0.05, "max": 0.95, "step": 0.05, "start": 0.25},
    "readouts": [{"label": "Exit speed", "expr": "sqrt(1-x)", "unit": "× √(2gH)"},
                 {"label": "Time of flight", "expr": "sqrt(x)", "unit": "× √(2H/g)"},
                 {"label": "Range", "expr": "2*sqrt(x*(1-x))", "unit": "× H"}],
    "note": "The matching hole at H − x lands at the same point."},
   {"type": "graph", "x": {"label": "Hole height h/H", "min": 0, "max": 1}, "y": {"label": "Range R/H"},
    "expr": "2*sqrt(x*(1-x))", "note": "Symmetric about h/H = 0.5; the maximum range is H."},
   {"type": "remember", "points": ["Holes equally far from the middle of the column have equal ranges.", "Maximum range at $h=H/2$.", "Maximum range is $H$."]},
   {"type": "check", "q": "A tank has holes at H/5, 2H/5, 3H/5 and 4H/5. Which give the largest range?",
    "options": ["H/5 only", "4H/5 only", "2H/5 and 3H/5", "All equal"], "answer": 2,
    "why": "They are closest to H/2, and they are a matching pair."},
   {"type": "takeaway", "text": "More pressure means more speed, not necessarily more range: range needs speed **and** time."}],
  "also_ask": [{"q": "Why does the hole at H/2 go farthest?", "a": "..."}, {"q": "What if the tank is sealed with extra gas pressure?", "a": "..."}],
  "simpler": "80–120 words, the 'still confused? explain more simply' version with an everyday comparison."}
]}
```

Block types: `hook`, `visual`, `compare`, `derive`, `apply`, `explore`, `graph`, `remember`, `check`, `takeaway`,
plus `text` (a plain paragraph) and `visual_request` (`{"type":"visual_request","describe":"what to draw and why"}`).
Use the blocks that teach this idea; a recall lesson may be just `hook`, `compare`/`remember`, `check`, `takeaway`.
- Text fields: Markdown with `**bold**` and `$latex$`. `math` fields: LaTeX without `$`.
  Inside math, words must be in `\text{...}` (`x_{\text{max}}`, `\text{zygote}\rightarrow\text{embryo}`); write arrows as `\rightarrow`, never `->`;
  a sentence with no formula is a `text` field, not `math`. In JSON, every LaTeX backslash is doubled (`\\nu`, not `\nu`).
- `expr`: plain math in `x` with `+ - * / ^ sqrt sin cos tan log exp pi` only.
- Pictures: only template names and params from `explain_notes/templates.md`, at most 1 `visual` + 1 `explore` per lesson,
  and only when the picture teaches something words can't. Otherwise skip it or write a `visual_request`.
- `check` is a NEW question, never one from `questions.json`; never copy wording from textbooks or coaching material.
- Write as you speak in chat: warm, direct, short paragraphs, the student's own doubt answered first.
- Every hook first acknowledges what the student already gets right in their doubt ("You're right that ..."), then names the missing idea in bold. Vary the wording; never open every hook with the same formula (e.g. "The missing idea is"). This applies to biology and recall topics too.
