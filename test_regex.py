import re
import json

raw_json = r"""[
  {
    "question_number": "15",
    "question_type": "mcq",
    "question_text": "The dimensions of potential energy of an object in mass, length and time are respectively",
    "options": [
      {"label": "1", "text": "\(2, 2, 1\)"},
      {"label": "2", "text": "\(1, 2, -2\)"},
      {"label": "3", "text": "\(-2, 1, 2\)"},
      {"label": "4", "text": "\(1, -1, 2\)"}
    ]
  }
]"""

print("Original raw string:")
print(repr(raw_json))

fixed = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', raw_json)

print("\nFixed raw string:")
print(repr(fixed))

try:
    print("\nParsed JSON:")
    print(json.loads(fixed))
except Exception as e:
    print("\nError parsing JSON:", e)
