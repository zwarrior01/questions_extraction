"""Parse NTA NEET (UG) final answer key PDFs -> {booklet code: {question number: answer}}.

    python neet_keys.py <key.pdf> <keys.json>

Handles the layouts seen so far: "BOOK : M1" (2021), "SET: X6" (2022), "Test Booklet Code : 45" (2025, 2026).
One booklet code per page (or run of pages). Answers are option numbers 1-4; several accepted options appear as
"1,2"; dropped or bonus questions keep their word. Check the counts it prints (180 or 200 per code).
"""
import json, re, sys
import pypdfium2 as p

CODE = re.compile(r"(?:BOOK|SET|Test Booklet Code)\s*:\s*([A-Z]?\d{1,2})")
PAIR = re.compile(r"(?<![\d.,])(\d{1,3})\s+(\d(?:\s*,\s*\d)*|Drop\w*|Bonus\w*|DROP\w*|BONUS\w*)(?![\d.])")
d = p.PdfDocument(sys.argv[1])
keys, code = {}, None
for i in range(len(d)):
    t = d[i].get_textpage().get_text_range().replace("\r", " ")
    m = CODE.search(t)
    if m:
        code = m.group(1)
        t = t[m.end():]
    t = re.sub(r"\d{2}\.\d{2}\.\d{4}|\d{2}-\d{2}-\d{4}|\b\d+ of \d+\b|Page \d+|\(UG\)\s*-?\s*\d{4}|20\d\d", " ", t)
    for q, a in PAIR.findall(t):
        q = int(q)
        if 1 <= q <= 200 and code:
            keys.setdefault(code, {}).setdefault(q, re.sub(r"\s", "", a))
json.dump(keys, open(sys.argv[2], "w"), indent=1)
for c, v in keys.items():
    print(c, len(v), "answers", "(gaps: %s)" % [q for q in range(1, max(v) + 1) if q not in v][:10] if len(v) != max(v) else "")
