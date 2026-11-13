# Set 2 figure inspection

Inspected all twelve actual question figures at 360 px and 720 px in sheets 1–4. Re-inspected sheet 3 after changing C1.1’s strain tick spacing. These are existing tools; no library code or new tool was required.

| Question | Inspection |
|---|---|
| B1.2 | Separate trials of the same wire; symbols match the precise lengths and loads in the stem. Length differences are explicitly magnified. |
| B3.1 | Two end-to-end wires with one bottom force; segment lengths have the correct relative sizes. The diameter footer abbreviates the unequal diameters with an ellipsis; both diameters are explicit in the stem. |
| B3.2 | Two unequal segments, a junction tray and a bottom load; no computed tensions or extensions are printed. Upper and Lower labels identify repeated symbolic length/mass labels. |
| B3.3 | No figure required by map. |
| B4.1 | One brass rod between immovable supports, with opposed compressive reactions and a temperature-rise symbol. |
| B4.2 | Two rods in series, different length and area, fixed external supports and a movable internal joint. Given moduli and thermal coefficients match the stem. |
| B5.1 | Mass at the lowest point, upward tension and downward weight, with given speed and radius. The existing point label A touches the circle; it remains readable. No computed extension is shown. |
| C1.1 | Calibrated stress and strain axes and a straight elastic line. Removed the central tick at 6 because it overlapped the x-axis caption; revised ticks 4, 8, 12 pass the harness at both widths. |
| C1.2 | K has both the greater initial slope and greater peak stress, while M has greater fracture strain. Curve names are clear and separate. |
| C2.1 | Only letter landmarks on the standard metal curve; explanatory names and shaded region answers are hidden. A and B distinguish proportionality from recovery; D and E distinguish peak stress from fracture. |
| C4.1 | Four distinct force–extension lines on the same axes. B is least steep; D ends farther right but is steeper, supporting the intended endpoint misconception. |
| D1.1 | A square vertical slab fixed to a base, tangential top force, original dashed position, magnified shift and correct given geometry. Existing footer is 8.1 px at phone width. The stem states the floor constraint and small-shear assumption. |
| F2.1 | End-supported rectangular beam, central load, span and section directions, dashed undeformed beam and magnified sag. Existing inset/caption labels are 7.4–9.4 px at phone width, but the main span, depth, load and sag symbols are readable. The stem fully specifies the ratio changes. |

The small footer/inset typography in shear_slab and beam_bending and the point-label contact in vertical_circle are existing-library limitations retained without altering protected library files. All geometry required to answer is in the stems. The harness reports no drawing crashes. It reports no overlap in the revised C1.1. No drawing prints a computed answer.
