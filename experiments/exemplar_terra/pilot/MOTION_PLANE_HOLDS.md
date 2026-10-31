# Questions held for source review

These holds implement the pilot task's instruction to stop on a question rather than guess an answer. The checked `final/motion_in_a_plane.json` has not been changed.

## 4.3 / MIPL_Q003

Figure 4.1 is not present on the supplied base branch. Its note says that u points up and right and v points “downward from the head of u”. That determines the vertical component of v but does not determine its horizontal component. A down-right arrow would select option (2); a down-left arrow would select option (3); a vertical arrow would have a zero horizontal component, matching none of the options. Selecting one by looking at the available options would be guessing the missing drawing.

The intake answer is blank and its status is `skip`. No replacement diagram has been invented. The existing `vector_diagram` tool can reproduce the figure once its direction is confirmed. The official NCERT PDF could not be retrieved in this session (HTTP 503), and no external solutions or answer keys were consulted.
