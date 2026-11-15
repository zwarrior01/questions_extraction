"""Build the completed chapter notes; run from the repository root."""
import json
import os
from build import OUT
from t61 import NOTE as N61
from t62 import NOTE as N62
from t63 import NOTE as N63
from t64 import NOTE as N64
from t65 import NOTE as N65
from t66 import NOTE as N66
from t67 import NOTE as N67
from t68 import NOTE as N68
from t69 import NOTE as N69
from t610 import NOTE as N610
from t611 import NOTE as N611
from t612 import NOTE as N612

os.makedirs(OUT, exist_ok=True)
for note in [N61, N62, N63, N64, N65, N66, N67, N68, N69, N610, N611, N612]:
    with open(os.path.join(OUT, note['topic']['number'] + '.note.json'), 'w', encoding='utf-8') as f:
        json.dump(note, f, ensure_ascii=False, indent=1)
