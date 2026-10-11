# Original chapter-calibrated Guided Solve pilot

This is a small, private-by-default experiment for Class 11 Physics Chapter 3,
Motion In A Plane. It generates original questions from a source-free abstract
chapter profile and compiles them directly to the existing
`qx-guided-plan/v2` application contract.

The stages are deliberately separate:

1. Question-only source records live outside Git and are used to write
   `chapter-profile.json`.
2. `generate.py` accepts the abstract profile and a built-in original case
   catalogue. It has no source-file argument. Each paid request contains only
   the profile, taxonomy labels, generated numerical tuples and presentation
   instructions.
3. `verify.py` independently recomputes stored numerical answers,
   intermediates and declared distractors. Conceptual truth and wording remain
   reviewer judgements.
4. `screen.py` is the only stage that accepts both generated items and the
   private source bundle. Closest-source IDs remain in its private output.

Raw provider requests, replies, source text and private screening records must
use an output directory outside the repository. Only accepted original plans
and source-free aggregate reports may be copied into Git. Everything remains
`in_review`; there are no database writes, migrations, publication or deploys.

Muse uses `muse-spark-1.3-contributor`. The default configurable cap is $0.10
at the recorded rates of $0.10/M input and $0.20/M output tokens. The runner
starts with a three-item schema trial, makes no automatic paid retry, logs
provider-reported usage and elapsed time, and refuses a call whose conservative
maximum could cross the cap.

```bash
python experiments/qb/original_generation/generate.py \
  --output /tmp/qx-mip-original-run --run-paid-muse --pilot-cap-usd 0.10
python experiments/qb/original_generation/verify.py \
  /tmp/qx-mip-original-run/accepted.json
python experiments/qb/original_generation/screen.py \
  --generated /tmp/qx-mip-original-run/accepted.json \
  --source /tmp/qx-mip-source/source-questions-only.json \
  --output /tmp/qx-mip-original-run/similarity-private.json
```

After review, `publish_review.py` copies only accepted original plans and
source-free reports to the checked-in review locations. The browser preview
uses the existing Guided Solve renderer; it does not calculate physics.

VPS preview after pulling this branch:

```bash
cd /home/san/projects/questions_extraction
python3 -m http.server 8015 --bind 127.0.0.1 --directory frontend
```

Tunnel from the reviewer machine with
`ssh -N -L 8015:127.0.0.1:8015 san@161.97.134.224`, then open
<http://localhost:8015/notes/original-generation.html>.
