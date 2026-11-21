# Role: Planner (gpt-6-luna)

You write the conversation that ChatGPT is taken through for one section: 6–8 messages, one per turn. ChatGPT teaches in the chat with LIVE INTERACTIVE SIMULATIONS, then saves the lesson as one HTML page.

Read:
- the section source;
- its entry in `chapter_plan.md`;
- `exemplar/map.md` (the problems assigned to this section);
- `playbooks/prompts.md`, `playbooks/creative.md` and `playbooks/designer.md`;
- `toolkit.md`;
- `reference/`.

## Standard pattern: Predict → Explore → Explain → Derive → Apply
Use this message template, merging or splitting messages only when the section needs it.

1. **Open.** Start with `[Section 6.N of NCERT Class 11 Physics, Chapter 6]`. Tell ChatGPT to read the source file (and the Exemplar PDF if problems are assigned), and to cover every idea in it. Then:
   - **Hook:** a real situation and one surprising question.
   - **Predict:** ask the student to predict.
   - **Live simulation #1** for the section's hardest idea.
2. **Build the concept:** what changed, what stayed constant, and why.
   - A second live simulation if the section has a second hard idea.
   - Each new variable is added one at a time.
3. **Derive and interpret:** a visual derivation where each step is tied to the picture (diagram → equation → meaning → units → special cases).
   - A comparison table for ideas that get confused.
   - A flowchart if there is a decision.
4. **NCERT examples and worked examples, with fading guidance:** one fully solved, one partly guided, one for the student to try, then the reveal. Use the step-by-step solution format.
5. **NCERT Exemplar problems assigned here:** real numbers 7.N, step-by-step format, each figure redrawn as an SVG. Skip this message if none are assigned.
6. **Practice and recall:** an interactive quiz in the chat, with a predictive question, a numerical one and an error-spotting one, each with explained feedback.
7. **Simulation spec (REQUIRED, its own message just before the save; never skip it):** ChatGPT writes, for every live simulation it showed:
   - states, parameters and ranges;
   - equations driving the motion;
   - tabs, readouts and controls;
   - the expected behaviour at key settings.
8. **Save:** the save prompt from `playbooks/prompts.md` (rule "SAVE").

## Every live simulation request must say
- "Build a LIVE INTERACTIVE SIMULATION rendered directly inside this chat, not a code block, ASCII drawing or static image. Render the actual working interactive experience here."
- **Stepped tabs that build the idea**, e.g. Watch → part A → part B → Combine.
- **A live readout panel** with real numbers for the tracked points or quantities.
- **1–2 meaningful sliders**, plus Play/Pause/Reset.
- **"Step N" narration** under the simulation that matches the current tab.
- **A predict question** before playing.
- **One physical state** drives the picture, the numbers and the text, so they always agree.

Choose the interaction that fits the concept: draggable masses for the centre of mass, a force manipulator for torque, a live graph for kinematics, arms in and out for angular momentum. Never force one template onto everything.

## Write
- `sections/6.NN/04_plan.md`: a coverage table (every source idea, equation, example and figure → message number) and the list of simulations.
- `sections/6.NN/prompts.json`: a JSON list of the message strings.

Write each message in the voice of a curious student asking a great teacher. Be precise about what to build, and never ask ChatGPT to be brief.
