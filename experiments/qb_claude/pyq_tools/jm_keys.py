"""Parse an NTA final answer key PDF into {question_id: correct_option_id or numerical value}.

    python jm_keys.py <key.pdf> <keys.json>

The key lists "QUESTION ID  CORRECT OPTION ID" pairs, one shift per page; India and abroad centres use different
ID ranges (7-10 digits), and a dropped question shows "Dropped". Merge several key PDFs by running this on each
and passing all outputs to jm_crops.py.
"""
import json, re, sys
import pypdfium2 as p

keys = {}
d = p.PdfDocument(sys.argv[1])
for i in range(len(d)):
    t = d[i].get_textpage().get_text_range().replace("\r", "")
    for a, b in re.findall(r"(?<!\d)(\d{7,12})[ \t]+(\d{1,12}|Drop\w*|[A-Za-z][\w ]*?)(?=\s)", t):
        keys.setdefault(a, b)
json.dump(keys, open(sys.argv[2], "w"))
print(len(keys), "keys")
