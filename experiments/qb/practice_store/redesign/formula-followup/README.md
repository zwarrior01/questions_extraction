# Formula-first worked steps

Owner correction after Phase 1: a worked step must show its symbolic formula, substituted numbers and result together. The preview now uses numerical family versions 4 in `phase1-bank.v3.json`; the committed `phase1-bank.v2.json` is unchanged. This is a Phase 1 correction, not Phase 2.

Examples:

- Vertical launch velocity: `u_y = u sin θ = 20 × 0.6 = 12`.
- Flight time: `T = 2u_y/g = 2 × 12/10 = 2.4`.
- Horizontal range: `R = u_x T = 16 × 2.4 = 38.4`.
- Height at the wall: `y = u_y t − ½gt² = …`.
- Clearance: `Δh = y − h = …`.

Every numerical worked line in the five-family preview follows this structure. The symbolic formula and each displayed equality are checked offline; the browser still presents supplied data without deriving physics. A small display correction removes the literal dimensionless unit `1` after sine/cosine chips in new versions. Original snapshots still reconstruct exactly, and existing local attempts reopen with their stored plan.

No extra questions, answer-entry actions or changed grading rules. The 15 numerical packages receive new identities. The seven decision packages and 102 deferred packages remain byte-equivalent. All 124 stay in review. Two dry runs are identical; no live migration or database write occurred. No paid model calls.

Relevant Python/Node suites pass, as do nine guided browser tests (including the exact vertical formula and reopening a prior version), with a final three-test display/reopen rerun after the unit-display adjustment. See `CHECKS.json` for counts. [Phone worked-step screenshot](worked-formula-phone.png).

On the VPS, pull `pilot/qb-database-practice`, keep the existing local preview server and SSH tunnel running, and refresh http://localhost:8015/notes/case-guided.html. Stop for owner review; Phase 2 remains paused.
