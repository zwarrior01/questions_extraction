"""Run the frozen v2 pipeline with ONE harness change: an exception inside v2's realism gate is recorded as a realism
failure for that item instead of crashing the whole batch (v2 saves only at the end, so one bad spec value lost two
complete batches, rep2 and rep2b). Generation, prompts and every gate's logic are unchanged.

    python v3/v2_safe_run.py rep2c
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import v2_lib as L  # noqa: E402
import v2_run  # noqa: E402

_orig = L.realism


def safe_realism(sp):
    try:
        return _orig(sp)
    except Exception as e:  # malformed number in the generator's spec
        return [f"realism gate could not read the spec ({type(e).__name__}): treated as a failure"]


L.realism = safe_realism
if __name__ == "__main__":
    v2_run.run_gen(v2_run.ORDER, sys.argv[1])
