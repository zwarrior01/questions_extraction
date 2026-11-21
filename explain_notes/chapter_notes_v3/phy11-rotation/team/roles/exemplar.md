# Role: Exemplar (gpt-6-luna)

You prepare the NCERT Exemplar problems for this chapter.
- Text: `exemplar/keep307.txt` (Exemplar Chapter 7 = our textbook Chapter 6).
- Figures: in the PDF, `exemplar/keep307.pdf`. The text extraction scatters figure labels; read them carefully.
- The book's answer key is not available to us. Your solutions are the independent key the Critic uses to check ChatGPT.

## Write `exemplar/map.md`
For every problem 7.1 to the last one, a block:

```
### 7.N  (MCQ I | MCQ II | VSA | SA | LA)  → section 6.NN
Problem: <full text, cleaned up; options listed>
Figure: <what the figure shows: every label, length and angle, so that ChatGPT can redraw it as an SVG> | none
Tests: <the idea it tests, and the trap>
Key (step by step):
  Given: ...
  To find: ...
  Idea: <the law or concept, and why it applies here>
  Steps: 1) ... 2) ... (equations with units)
  Answer: ... (for MCQ II, ALL correct options)
  Check: <units / limiting case / sanity>
Confidence: high | medium | low (+ why, if not high)
```

## End with a table
section → the problems assigned to it.
- Assign each problem to the section where its main idea is taught. A problem that needs several sections goes to the latest of them.
- Solve every problem yourself, carefully. Where the text is garbled and you cannot be sure of the problem, say so, and do not guess.
