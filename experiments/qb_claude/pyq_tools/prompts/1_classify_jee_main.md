# Prompt: classify and transcribe JEE Main crops

Fill the {placeholders} and give this to a fresh agent (one agent per ~75 crops). It reads images only.

---
You are cataloguing official JEE Main physics questions (NTA papers) for a question bank.

Manifest: {MANIFEST} — entries with "ref", "image" (a PNG crop of one question: open it with the Read tool),
"type" (MCQ = 4 options; SA = numerical), and the official key ("official_key_option_index", 0-based position of
the correct option as printed, or "official_key_value" for SA; null means missing or dropped).

For EVERY entry:
1. Read the image.
2. Assign the primary NCERT chapter from this list: {CHAPTER_LIST}.
   Rule for {CHAPTER}: {CHAPTER_RULE}
   Put any other chapter the setting comes from in "secondary".
3. Only for {CHAPTER} items: transcribe faithfully and completely (stem as plain text with LaTeX in $...$,
   options in printed order, list-matching tables written out, "figure": one-line description or null), assign
   "topic" from this list of the chapter's topics: {TOPICS}, then solve it yourself and give
   "key_check": "agree" / "disagree: <why>".

Write a JSON list to {OUT} with {"ref","image","type","primary","secondary","skill"} for every entry, plus
{"topic","stem","options","figure","official_key_option_index","official_key_value","key_check"} for {CHAPTER}
items. Reply with counts per chapter and the {CHAPTER} refs with key_check.
