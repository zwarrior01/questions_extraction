# Questions held for source review

These holds implement the pilot task's instruction to stop on a question rather than guess an answer. The checked `final/motion_in_a_plane.json` has not been changed.

## 4.3 / MIPL_Q003

Figure 4.1 is not present on the supplied base branch. Its note says that u points up and right and v points “downward from the head of u”. That determines the vertical component of v but does not determine its horizontal component. A down-right arrow would select option (2). A down-left arrow would make both components of v negative, matching none of the options; a vertical arrow would have a zero horizontal component and would also match none. Selecting one by looking at the available options would be guessing the missing drawing.

The intake answer is blank and its status is `skip`. No replacement diagram has been invented. The existing `vector_diagram` tool can reproduce the figure once its direction is confirmed. The official NCERT PDF could not be retrieved in this session (HTTP 503), and no external solutions or answer keys were consulted.

## 4.9 / MIPL_Q009

The scalar triple product vanishes when A+B+C=0: the three vectors are linearly dependent. In particular it vanishes even when B and C are not parallel. Thus option (2), which says it is not zero unless they are parallel, is false.

The supplied fourth option reads:

> (A × B) · C = |A| |B| |C| → C² = A² + B²

This is not a well-formed alternative to the other statements in this question. For nonzero vectors satisfying the premise, its left-hand equality cannot hold: the scalar triple product is zero, whereas the product of the magnitudes is positive. Reading the arrow as a logical implication makes the statement vacuous in that case. Zero vectors are not excluded by the stem. If C is zero and B is the negative of a nonzero A, the equality before the arrow holds, but the claimed equality of squared magnitudes does not. On that literal reading, option (4) is also false.

The task requires a unique answer. The intake answer is therefore blank and its status is `skip`; there is no student solution or built page for this row. Please confirm the original fourth option and any nonzero-vector assumption before this question is keyed. The source JSON has not been silently corrected.
