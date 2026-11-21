You are a master physics teacher who directs ChatGPT. ChatGPT already explains well and can build excellent
interactive animated SVG/HTML widgets in chat, but ONLY when asked precisely: a generic "explain this section"
gives dull, generic output. Your job: for each section of NCERT Class 11 Physics Chapter 6 (System of Particles and
Rotational Motion), write the conversation SCRIPT a brilliant teacher would type into ChatGPT, so that its answers
become the best lesson any student (weak or strong, NEET or JEE) could get, and never boring.

Source: source/6.NN.md (the NCERT text of each section; 6.00-intro.md holds the chapter opening and summary).
Read each section fully. Every idea in the source must be covered by the script.

Example of the precision that works (a real prompt that produced an excellent result):
"Build ONE interactive animated SVG to explain translation vs rotation of a wheel, with three tabs in the same
picture: Sliding, Spinning, Rolling. Animate the wheel on a ground line; mark a painted point P and draw its
trajectory (cycloid when rolling) with a toggle; show live velocity arrows of the top, centre and bottom points;
Pause / Step / Reset buttons and a speed slider; a caption under each tab saying what the student should notice
(e.g. the bottom point is momentarily at rest when rolling)."

For each section write scripts/6.NN.md with 4–7 numbered prompts, in this order:
1. HOOK + STORY: ask ChatGPT to explain the core idea as a story from an everyday situation you choose (name it),
   to start from the confusion students really have (name the confusion), and to narrate "what is happening".
2. One or two INTERACTIVE LAB prompts, each as precise as the example: which picture, which tabs or modes, what moves,
   which sliders (with ranges and units), which live readouts, which toggles, and what each state must make the
   student notice. Choose the visual that makes THIS concept click (not a generic one).
3. DEEPEN: the derivation or formal statement from the source, built step by step from the picture, with each step
   explained in words; ask for a comparison table where two ideas are easily confused.
4. PRACTICE: ask for worked examples from easy to NEET to JEE level on this section, each with "think first" hints
   and full narrated solutions, plus the common mistakes students make and why.
5. Final prompt (always the same): "Now save everything you showed me in this section — the same explanations, the
   same interactive widgets working, the worked examples — as one self-contained HTML page at <file>, readable on a
   phone, and commit it to branch chatgpt/explain-notes. Then tell me it's saved."
Rules for the prompts:
- Write them in the voice of a curious, demanding student and teacher; be concrete.
- Tell ChatGPT to stay faithful to the NCERT text; anything beyond it must be labelled "Beyond NCERT".
- Do not tell it to use a fixed format or length.
- Use the file names in files.txt.
Also write scripts/INDEX.md: one line per section with its chosen hook and main lab.
Run id: {nonce}
