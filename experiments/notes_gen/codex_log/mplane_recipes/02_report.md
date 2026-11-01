365415630e4b33e6352c4537ca52e96a61d88f12

# Motion in a Plane — recipe round 1 report

Date: 2026-11-01. Repository: `zwarrior01/questions_extraction`, branch `codex/mplane-recipes`. First-line SHA is the **last recipe implementation commit**, before report/index updates.

## Delivery
- Source: `recipe/chapter/motion_in_a_plane_questions.json`, 37 questions.
- Existing and unchanged: 4.1, 4.5 (two recipes).
- Newly written: **28** `MIPL_Q0nn.json` recipes. Pre-existing holds: 4.3, 4.9. New holds: **4.12, 4.20, 4.22, 4.26, 4.29**. Total accounted: 2 + 28 + 7 = 37.
- Commits were made in groups of five, followed by the final group of three, plus correction commits. Nothing merged to main, uploaded to a database, or sent to an expander.
- Independent source-level structure and diagram-part checks were performed on all 28 author files using the checks mirrored from `check_recipe.py`. Corrections made to Q025 parts, Q030/Q036 variable symbols, and symbolic/illustrative givens in the final content pass. **Caveat:** This connector-based environment could not run the literal `python3 check_recipe.py ...` or the Node figure render/expander. The owner/Claude must run the repo command locally and review the rendered output before publishing. Do not treat these recipes as production-verified.

## Every question: derivation, figure, and hold status

| No. | File/status | Derived answer | Independent reasoning, figure decision, and concern |
|---|---|---|---|
| 4.1 | EXISTING | 90° (b) | A·B=1−1=0; existing q4_1.json; vector_diagram. |
| 4.2 | MIPL_Q002 | (d) | Scalar invariant under axis rotation; rotating-axis vector_diagram; old pilot agrees. |
| 4.3 | HELD | Not determined | Source u/v orientation insufficient; existing hold remains. |
| 4.4 | MIPL_Q004 | (b) | r_x=\|r\|cosθ largest at θ=0; rotating vector_diagram; old pilot agrees. |
| 4.5 | EXISTING | 100 m (c) | R∝sin2θ; sin90°/sin30°=2; existing q4_5.json. |
| 4.6 | MIPL_Q006 | (b) | Impulse Δp and *directed* area vector; pressure, energy, potential etc scalars; vector_diagram; old pilot agrees. |
| 4.7 | MIPL_Q007 | (d) | Constant speed → equal distances in equal times; circular-motion counterexamples for vector claims; old pilot agrees. |
| 4.8 | MIPL_Q008 | (c) | Planar r(t) gives planar a=d²r/dt²; constant speed permits curved and arbitrarily high-curvature motion; circular_motion; old pilot agrees. |
| 4.9 | HELD | Not determined | Source option (d) malformed; existing hold remains. |
| 4.10 | MIPL_Q010 | (d) | Square \|A+B\|=\|A\|: 2A·B=−\|B\|²; vector_add 120° counterexample; old pilot agrees. |
| 4.11 | MIPL_Q011 | (a),(b) | H=u²sin²θ/(2g) gives θ1>θ2 (acute), hence T1>T2; complementary angles can share R; projectile comparison. |
| 4.12 | HELD | (c) provisionally, not published | Energy conservation makes total mechanical energy equal at A/P, but source's Fig.4.2 description places A and C on same x-side despite A–B–C; need source-verified diagram before linked recipe. |
| 4.13 | MIPL_Q013 | Incorrect (a),(c) | Definitions fix (b),(d); x=t³ gives mean velocity 4 vs endpoint-mean 6 over t∈[0,2]; motion_plot. |
| 4.14 | MIPL_Q014 | (a),(b),(c) | v tangent, a radially inward; L normal to fixed circular plane, not rotating; circular_motion. |
| 4.15 | MIPL_Q015 | (b),(d) | \|A+B\|²−\|A−B\|²=4A·B=0; perpendicular or either zero; vector_add. |
| 4.16 | MIPL_Q016 | 0.10 m/s² inward | a=v²/R=100/1000; circular_motion points toward O at R. |
| 4.17 | MIPL_Q017 | v_A↗, v_B→, v_C↘; a↓ everywhere | Velocity tangent to parabola, g constant downward; vector_diagram with six linked arrows. |
| 4.18 | MIPL_Q018 | Fastest just before impact; slowest apex; a=g throughout | Energy and vy=0 at apex, constant gravity; projectile at stages. |
| 4.19 | MIPL_Q019 | v=0 and a=g downward at top | Gravity persists when instantaneous velocity vanishes; vertical vector_diagram. |
| 4.20 | HELD | In span(B,C), perpendicular B×C | A×(B×C)=B(A·C)−C(A·B); existing figure tools cannot depict 3D B,C plane and double cross correctly; request below. |
| 4.21 | MIPL_Q021 | Roadside observer sees parabola | Initial ball horizontal speed equals car's; gravity changes only vy; projectile. |
| 4.22 | HELD | Vertical only if car travels same way as ball | 10cos60°=5m/s matches 18km/h=5m/s, but source does not state car direction; no moving-frame split-view tool. |
| 4.23 | MIPL_Q023 | Shorter, asymmetric, non-parabolic air-drag path | Drag opposes both vx and vy; compare vacuum and dragged trajectories in vector_diagram (qualitative schematic). |
| 4.24 | MIPL_Q024 | ≈23.2° below horizontal | u=720/3.6=200m/s, t=√(2×1500/9.8)≈17.5s, x≈3500m, atan(1500/x); vector_diagram sightline; assumed g=9.8. |
| 4.25 | MIPL_Q025 | Equator ≈0.03385m/s², orbit ≈0.00595m/s² | a=4π²R/T². Spin at latitude θ has magnitude a_eq cosθ toward rotation axis; radial-to-Earth-centre projection a_eq cos²θ; ratios 0.00345g,0.000608g. Schematic vector_diagram; 365d assumed. |
| 4.26 | HELD | Cannot match (a)–(d) | Column II's four arrow-direction figures are not encoded; their labels alone are insufficient; restore source diagrams before authoring. |
| 4.27 | MIPL_Q027 | a→b,b→a,c→d,d→c | A·B=8cosθ; angles 90°,0°,60°,180° respectively; vector_diagram updates each match. |
| 4.28 | MIPL_Q028 | a→d,b→c,c→a,d→b | \|A×B\|=8sinθ; options 0°,90°,30°,45°; vector_diagram. |
| 4.29 | HELD | No defensible unique minimum from given hill shape | Published 45s construction assumes summit at trajectory apex and 50m cannon move. Independently, at d=800m a 53.31° launch has y(800)≈500m and reaches ground at ~1497m in ~20.05s. Without hill profile/crest position and landing definition, 45s is not demonstrated minimum; no recipe. |
| 4.30 | MIPL_Q030 | h=Δx(1+Δx/R) is sufficient at θ=45°, not necessary minimum | Set x=R+Δx in 45° projectile y=x−x²/R. Optimised height is Δx+Δx²/(2R), less than source's 'at least' formula; projectile. Flag textbook wording. |
| 4.31 | MIPL_Q031 | T=2u sinβ/(g cosα); L=2u²sinβcos(α+β)/(g cos²α); βmax=45°−α/2 | Resolve gravity parallel/perpendicular to incline, set normal displacement zero, maximise sinβ cos(α+β); inclined vector_diagram. |
| 4.32 | MIPL_Q032 | L=4v₀²sinθ/g | Elastic reflection reverses normal component, leaves tangential; T=2v₀/g then along-slope displacement; impact+rebound vector_diagram. |
| 4.33 | MIPL_Q033 | Rain =5√2m/s, northward and downward 45° from vertical | Vertical relative rain at rider 5 implies rain north speed5; at rider10 relative north component −5 and downward component5; vector_diagram. |
| 4.34 | MIPL_Q034 | (a)5m/s,36.87° E of N; (b)√7m/s due N, aim48.59° W of N; (c)case (a) faster | Add east 3 and north 4; cancel east via west swimming component −3; north 4>√7; vector_diagram. |
| 4.35 | MIPL_Q035 | φ=atan[v₀sinθ/(u+v₀cosθ)], T=2v₀sinθ/g, R=(u+v₀cosθ)T | Galilean add u to horizontal launch speed, then projectile motion; vector_diagram with resultant and arc. |
| 4.36 | MIPL_Q036 | Polar basis, unit/orthogonality, derivative and spiral formulas | Inverse basis: î=cosθ r̂−sinθ θ̂, ĵ=sinθ r̂+cosθ θ̂; ṙ̂=ω θ̂ and dθ̂/dt=−ωr̂; [a]=length; v=aω(r̂+θθ̂), a_vec=a[(ωdot−θω²)r̂+(2ω²+θωdot)θ̂]; vector_diagram spiral schematic. |
| 4.37 | MIPL_Q037 | v>(√5+1)/4≈0.8090m/s | Outside detour 50√10m; straight outside 50√2m plus sand 50√2m; compare times. Equality ties, hence no attained smallest *strictly faster* v; vector_diagram. |

## Holds and requested figure capability
- **4.3, 4.9**: leave existing holds intact; do not infer vector direction or repair malformed answer option from guesswork.
- **4.12**: figure-note coordinates contradict path A–B–C; the physics supports energy choice (c), but no diagram fidelity without the original.
- **4.20**: request interactive 3D triple-cross tool showing B,C plane, B×C normal, and A×(B×C) in that plane.
- **4.22**: car direction unspecified; request side-by-side ground/car frame visualization. If car goes along the throw direction, the relative path is vertical.
- **4.26**: source Column II arrow diagrams must be recovered; numeric labels i–iv alone don't determine matching.
- **4.29**: missing hill width/profile and summit position makes claimed fastest time underdetermined. The common 45-second construction is *a feasible worked scenario*, not proven optimal by the text.

## Format/tool limitations exposed
1. No first-class **matching** step. Q027–Q028 approximate it with four individually true `claims`; a matching-table UI should express the one-to-one pairing without looking like four MCQ truths.
2. No first-class **multipart written answer**. Q025 and Q036 use several `work`, `derive`, `text` steps. The final answer becomes long; use subpart headings and separate verified final outputs.
3. No **symbolic parameter / variable expression** type, especially `v`, `u`, angular rate, polar basis. For `derivation`, blank symbolic given values work structurally; expanding algebra must not hallucinate numbers.
4. The `vector_diagram` only exposes broad link parts `curves`, `points`, `axes`, `vector-n`. For Q023 and Q037, exact independent linking of labelled drag/vacuum and diagonal/detour curves isn't expressible through per-curve part IDs.
5. `projectile` cannot depict **air drag**, **inclined targets**, **terrain/cannon reposition**, or **moving-car observation**. Qualitative paths are hand-specified via `vector_diagram`; only add source-verified geometries.
6. No adequate **3D cross-product** tool for Q020, and the 3D position-vectors tool refers to gravitating masses, not arbitrary cross products.
7. No dynamic polar spiral/rotating `r̂, θ̂` basis figure with independently linked time derivatives for Q036; static `vector_diagram` is only schematic.
8. No direct diagram label for a point on **circular_motion** called R, and no automatic view switch for the two river-swimmer cases: Q016/Q034 use schematic/step-dependent parameters.
9. **Answer/statement issues**: Q030's 'at least' formula is not the true optimized least height; Q037 strict 'faster' has an infimum not an attained minimum; Q025 acceleration toward Earth axis differs from its radial-to-Earth-centre component.
10. **Check gap**: structural validation cannot verify hand-authored physical formulas, exact figure param rendering, colour mapping of all quantities, or whether each transition explains a visual. Native `check_recipe.py`, expander and phone-width rendering review remain mandatory.

## Pilot answer comparison
Read earlier pilot references for 4.2, 4.4, 4.6, 4.7, 4.8 and 4.10: the correct option numbers agree with independently derived new recipes. Earlier completed 4.1/4.5 were not modified. No old reference solution was used to invent answers for the later 25; all answers above include their derivation.
