# Chat-style NCERT Exemplar solution page (Physics XI)

This is the *application-facing*, one-page rendition of the 10 explanations that were designed in chat. It is deliberately **not** the slide/step player, and it does not change the normal `question_solutions` rendering.

## Where it lives

- `frontend/solution/exemplar-chat.html`
- `frontend/solution/exemplar-chat.css`
- `frontend/solution/exemplar-chat.js`

The existing `frontend/solution/index.html` recognizes **only** the explicit demo query `demo=exemplar-um` and redirects to the chat layout, preserving all query parameters. Other requests — e.g. the app's ordinary `?q=<UUID>&picked=...&theme=...` — retain the existing player flow.

## App / Flutter WebView URLs

- Continuous 10-question reading experience: `/solution/index.html?demo=exemplar-um`
- Question 2.7 only: `/solution/index.html?demo=exemplar-um&q=2.7`
- Dark mobile embed example: `/solution/index.html?demo=exemplar-um&q=2.8&embed=1&theme=dark`
- Light-theme full experience: `/solution/exemplar-chat.html?theme=light` (direct URL)

The `q` parameter for the demo is the **Exemplar exercise number** (2.1–2.10), **not** a production question UUID. Nothing maps database questions to this demo automatically: integration into a real question's "Check solution" click requires an explicit mapping once those records exist.

The page uses the existing Flutter WebView's `QXNotesHost` JavaScript channel, sends `qx-solution:ready` and `qx-solution:resize` messages, and also posts the same messages to a parent iframe. The existing player and its message contract are left intact.

## Design and interaction

One continuous chat-like explanation page, with original idea sequence, generous white space, subtle outline cards, responsive typography, mathematical workings, and interactive SVGs:
- 2.1 significant-digit strip; 2.2 aligned decimal calculation; 2.3 mass vs volume comparison.
- 2.4 half-even number line with a selectable case; 2.5 uncertainty-banded rectangle.
- 2.6 tension and surface-tension illustrations.
- 2.7 both propagation contributions, sliders, reset, and formula.
- 2.8 live equal-area rectangle/square with two sliders, error computation and reset.
- 2.9 precision unit conversion table.
- 2.10 live reading and absolute-deviation number line.
- Final precision-vs-accuracy target illustrations.

Icons are characters or directly authored SVG. No external font, JavaScript, CSS, API or image load is required by this page (the existing `index.html` redirect route may load its own assets if the browser does not redirect immediately).

## Theme and mobile

The page uses the existing `qx_theme` preference (`light`, `dark`, `system`) and respects `?theme=light|dark`. An explicit theme overrides local preference. All diagrams use scalable `viewBox` SVG and CSS supports 390px and narrower viewports. `?embed=1` hides the outer toolbar and footer for mobile WebView integration. Slider and choice controls are keyboard-focusable and support touch.

## Numerical invariants

| Q | Verified value |
|---|---|
| 2.1 | 4 significant figures |
| 2.2 | 436.32 + 227.2 + 0.301 = 663.821 → 663.8 |
| 2.3 | 4.237/2.5 = 1.6948 → 1.7 g cm⁻³ |
| 2.4 | ties to even: 2.745 → 2.74 and 2.735 → 2.74 |
| 2.5 | 16.2×10.1 = 163.62; ΔA ≈ 10.1(0.1)+16.2(0.1) = 2.63 → (164 ± 3) cm² |
| 2.6 | force: [MLT⁻²]; surface tension: [MT⁻²] |
| 2.7 | 2.5×0.10=0.25; Δ(AB)≈0.10×0.5+2.5×0.01=0.075→0.08 m |
| 2.8 | √2=1.41421356; fractional error=0.15; absolute error≈0.21213→0.2 m |
| 2.9 | last reported step: 0.01, 0.1, 10, 10000 mm |
| 2.10 | distances from 5 cm: 0.100, 0.195, 0.250, 0.400 cm |

Uncertainty uses the NCERT first-order worst-case convention. For 2.5, the ±0.1 cm precision represented by the last reported decimal place is assumed; no instrument tolerance is explicitly supplied.

## Verification boundary

Script-based checks cover the numerical calculations, routes, IDs, source references and CSS/mobile/theme dependencies. This does **not** constitute pixel-perfect browser screenshot comparison, production deployment, or a run on a physical iPhone. The page is ready for integration and a visual QA pass, but the commit alone does not put it live.
