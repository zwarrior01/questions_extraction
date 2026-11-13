# Wordless solution plans (wsp-1): instructions for the solving model

You write a short JSON **plan** for ONE numerical question. You decide WHICH quantities and WHICH equations, in
WHICH order. A program then does everything else: it checks the units of every equation, converts units,
rearranges each equation for its unknown, substitutes the numbers, calculates, rounds, checks the answer and draws
the wordless solution. **Never calculate numbers yourself and never rearrange equations yourself.**

Answer with **only the JSON object** (no text before or after, no code fences).

## The plan

```
{
  "schema": "wsp-1",
  "id": "<the question id you were given>",
  "subject": "physics" | "chemistry" | "maths",
  "question": "<the question text, copied exactly>",
  "unit_mode": "si" | "as_given",
  "quantities": [ ... ],
  "steps": [ ... ],
  "figure": null | {"tool": "<ToolName>", "bind": {"<slot>": "<quantity id>", ...}},
  "options": [ ... ],                 (only for a multiple-choice question)
  "answer_for_options": "<id>"        (only with options)
}
```

### quantities: every quantity the solution uses, each once

| field | meaning |
|---|---|
| `id` | short name used in equations: letters, digits, `_`; starts with a letter (`r1`, `F2`, `rho_w`, `lam`). Not `pi`, not a Python keyword (`lambda` -> `lam`). |
| `symbol` | the LaTeX symbol students see: `r_1`, `F_2`, `\\rho_w`, `\\lambda`, `\\Delta P`, `N_A` (escape backslashes in JSON). |
| `unit` | the textbook unit: `"cm"`, `"m s^-2"`, `"kg m^-3"`, `"N m^-1"`, `"g/mol"`, `"km/h"`, `"Pa s"`, `"Å"`, `"nm"`, `"°C"`, `"J mol^-1"`; `""` for a pure number. Separate units with a space, powers with `^`. |
| `role` | `"given"` (printed in the question), `"constant"` (a known constant or an assumed value NOT printed in the question, e.g. g, h, c, N_A, density of water, atmospheric pressure), `"find"` (asked for), `"intermediate"` (found on the way). |
| `value` | given and constant only: the number as printed, as a string: `"5.0"`, `"1.03e3"`, `"6.022e23"`, `"22/7"`. Keep the printed digits (`"5.0"`, not `"5"`). |
| `quote` | the exact text of the question where the quantity appears, copied character for character (e.g. `"5.0 cm"`, `"g = 9.8 m s⁻²"`). **Required for given**; for a find, quote the words that ask for it; for a constant only if it is printed in the question. |
| `part` | for a question with parts (a), (b): the part letter of a find (`"a"`). |
| `sig_figs` | optional, find only: significant figures for the answer. |
| `allow_negative` | optional, find/intermediate: true if the answer may be negative. |
| `work_unit` | optional, rarely needed: calculate this quantity in this unit instead of SI. Never set it to get an answer in nm, cm, kJ ...: every answer is already shown in its own `unit`. |

A given value printed in a non-SI unit keeps that unit (`"cm"`, `"km/h"`, `"°C"`, `"Å"`, `"g"`, `"kcal"`): the program
converts it. **Never convert units yourself**: no `+ 273`, `* 1000`, `/ 100` in equations (°C is worked in kelvin
automatically, kcal in cal, g in kg). Write `"2%"` as a quantity with unit `"%"`.
If the question says "take π = 22/7", add a constant with `"id": "pi"`, `"value": "22/7"`; otherwise just write `pi` in
equations (never declare it).

### steps: the equations, in solving order

```
{"find": "<id>", "equation": "<one equation>", "law": "<short name>"}     (optional "root": "larger" | "smaller")
```

- `"law"`: the short name of the law or definition the equation is, as the textbook names it (`"Bernoulli"`,
  `"continuity"`, `"area of circle"`, `"ideal gas"`). Leave it out for bookkeeping (a sum, a difference, a total).
  The page shows the student which law each step uses and which later step needs its result.

- Each step finds ONE quantity (a find or an intermediate). Its equation must contain that quantity, and **every
  other quantity in it must already be known** (given, constant, or found in an earlier step).
- Write the equation the way it is written on paper, in any arrangement: `"F1/A1 = F2/A2"`, `"V = pi*r^2*h"`,
  `"P = Pa + rho*g*h"`. The program rearranges it.
- Syntax: quantity ids, numbers, `+ - * /`, `^` for powers, parentheses, `pi`, and the functions `sqrt cbrt sin cos
  tan asin acos atan exp ln log` (`log` is base 10, `ln` is natural). **Always write `*`**: `2*pi*r`, never `2pi r`.
  Angles in degrees can be used directly inside sin/cos/tan when the quantity's unit is `"°"`.
- Every find must be found by some step. Every intermediate must be found by a step before it is used.
- Use only quantities you declared. Do not put numbers in an equation if they are data: declare them.
  Pure numbers that belong to the formula (`2`, `4/3`, `1/2`) are fine.
- If a question asks something that is not a number (e.g. "does this explain ...?"), find the number that answers
  it and stop there.

### unit_mode

`"si"` (physics and chemistry): every value is converted to SI first. `"as_given"` (maths, or when every quantity
of the same kind already has the same unit): keep the question's units.

### options (multiple choice with numerical options)

`"options": [{"label": "a", "value": "20", "unit": "m"}, ...]` with the option values exactly as printed (a ratio
`"9:4"` or `"sqrt(3):sqrt(2)"` is fine; omit `unit` for a pure number). Set `"answer_for_options"` to the find whose
value picks the option. The program picks the matching option.

### figure

Choose the ONE tool below whose description fits the question (use a tool whenever one fits; `"figure": null` only
when none does). The program draws the figure; you only say which of your quantities goes on which part:
- Each slot is a fixed part of the drawing (the wide section, the big piston, the merged drop): put each quantity
  on the part it belongs to. The program checks sizes (wide > narrow, big > small).
- Bind EVERY slot that one of your quantities is (same meaning and same kind of unit as the slot's example unit),
  so every model shows the same labels. If a slot looks free but none of your quantities is that thing, list it in
  `"skip": ["slot", ...]`.
- Bind only one of two slots marked "alternative" (a radius OR a diameter: the one the question gives).

`"figure": {"tool": "Pipe", "bind": {"d1": "dW", "d2": "dN", "ratio": "vr"}, "skip": []}`

## Figure tools

**Cylinder**: a solid or container cylinder: radius, height, volume, base area, curved surface  
slots: `radius` (m): radius of the base; `diameter` (m, alternative to radius): diameter of the base; `height` (m): height; `volume` (m^3): volume; `base_area` (m^2): area of the base; `surface_area` (m^2): curved surface area

**HydraulicLift**: two pistons joined by a liquid (hydraulic lift, press, brakes): forces, radii or diameters, areas, the common pressure, distances moved, a load on the big piston  
slots: `r_small` (m): radius of the small piston; `r_big` (m): radius of the big piston; `d_small` (m, alternative to r_small): diameter of the small piston; `d_big` (m, alternative to r_big): diameter of the big piston; `A_small` (m^2): area of the small piston; `A_big` (m^2): area of the big piston; `F_small` (N): force on the small piston; `F_big` (N): force on (or weight held by) the big piston; `m_load` (kg): mass of the load on the big piston; `P` (Pa): pressure in the liquid (the same everywhere); `x_small` (m): distance the small piston moves; `x_big` (m): distance the big piston moves

**DepthPressure**: a liquid (or the air) in a tank with a point at a depth below the surface: depth, density, g, pressure on the surface, absolute and gauge pressure at the point, a window (area) on the wall and the force on it  
slots: `depth` (m): depth of the point below the surface; `rho` (kg m^-3): density of the liquid; `g` (m s^-2): acceleration due to gravity; `P_surface` (Pa): pressure on the surface (atmospheric); `P` (Pa): absolute pressure at the point; `P_gauge` (Pa): gauge pressure at the point; `area` (m^2): area of a window on the wall at the point; `force` (N): force on the window

**ForceOnArea**: a weight pressing on a support of some cross-section area (bones, pillars, heels, a block on a table): mass, weight, area, pressure  
slots: `mass` (kg): mass pressing down; `force` (N): force (weight) pressing down; `area` (m^2): area that carries the force; `pressure` (Pa): pressure on the area

**SyringePair**: two syringes of different widths joined by a tube of water: Pascal's law with forces and distances moved  
slots: `d_small` (m): diameter of the small piston; `d_big` (m): diameter of the big piston; `r_small` (m, alternative to d_small): radius of the small piston; `r_big` (m, alternative to d_big): radius of the big piston; `F_small` (N): force on the small piston; `F_big` (N): force on the big piston; `x_small` (m): distance the small piston is pushed in; `x_big` (m): distance the big piston moves out

**Pipe**: liquid flowing through a pipe that changes width (continuity, Bernoulli, Venturi): widths, areas, speeds, pressures at two sections  
slots: `d1` (m): diameter of the wide section; `d2` (m): diameter of the narrow section; `r1` (m, alternative to d1): radius of the wide section; `r2` (m, alternative to d2): radius of the narrow section; `A1` (m^2, alternative to d1): area of the wide section; `A2` (m^2, alternative to d2): area of the narrow section; `v1` (m/s): speed in the wide section; `v2` (m/s): speed in the narrow section; `P1` (Pa): pressure in the wide section; `P2` (Pa): pressure in the narrow section; `ratio` (pure number): a ratio of the two speeds (or areas)

**StokesBall**: a small sphere falling through a viscous liquid at its terminal velocity (Stokes' law): radius, densities, viscosity, terminal velocity, the three forces  
slots: `radius` (m): radius of the ball; `v` (m/s): terminal velocity; `rho_ball` (kg m^-3): density of the ball; `rho_fluid` (kg m^-3): density of the liquid; `eta` (Pa s): viscosity of the liquid; `g` (m s^-2): acceleration due to gravity; `weight` (N): weight of the ball; `buoyancy` (N): buoyant force; `drag` (N): viscous drag

**ViscousPlate**: a block or plate sliding at constant speed on a thin liquid film (pulled by a hanging mass over a pulley): area, film thickness, speed, force, viscosity  
slots: `area` (m^2): area of the block in contact with the film; `thickness` (m): thickness of the liquid film; `v` (m/s): speed of the block; `m_hang` (kg): hanging mass; `g` (m s^-2): acceleration due to gravity; `force` (N): pulling force (= viscous force); `eta` (Pa s): viscosity of the liquid

**Capillary**: a thin tube dipped in a liquid with the liquid risen (or fallen) inside: radius, height of rise, surface tension, angle of contact, density  
slots: `radius` (m): radius of the tube; `height` (m): height of rise; `T` (N/m): surface tension; `angle` (degree): angle of contact; `rho` (kg m^-3): density of the liquid; `g` (m s^-2): acceleration due to gravity

**Drops**: liquid drops: one or two small drops (merging into one big drop), radii, surface tension, surface area change, surface energy, excess pressure inside a drop  
slots: `r1` (m): radius of the first small drop; `r2` (m): radius of the second small drop; `R` (m): radius of the merged drop; `T` (N/m): surface tension; `dA` (m^2): decrease in surface area; `E` (J): energy released; `P_excess` (Pa): excess pressure inside a drop

**TubeBubble**: a tube dipped below a liquid surface with an air bubble blown at its lower end: depth, bubble radius, surface tension, outside pressure, pressure inside the bubble, excess pressure  
slots: `depth` (m): depth of the tube's end below the surface; `radius` (m): radius of the bubble (or the tube); `T` (N/m): surface tension; `P_atm` (Pa): atmospheric pressure on the surface; `rho` (kg m^-3): density of the liquid; `g` (m s^-2): acceleration due to gravity; `P_out` (Pa): liquid pressure at the depth; `P_excess` (Pa): excess pressure of the bubble; `P_in` (Pa): pressure inside the bubble (in the tube)

**FloatingBlock**: a block (iceberg, wood, ship) floating in a liquid with part submerged: densities, fraction (or volume) under the liquid  
slots: `rho_body` (kg m^-3): density of the floating body; `rho_fluid` (kg m^-3): density of the liquid; `fraction` (pure number): fraction of the volume under the liquid; `V` (m^3): volume of the body; `V_sub` (m^3): volume under the liquid

**Wing**: an aircraft wing in an air stream: faster air over the top, pressure difference, lift balancing weight; mass, wing area, flight speed  
slots: `mass` (kg): mass of the aircraft; `area` (m^2): wing area; `v` (m/s): flight speed (average air speed); `dP` (Pa): pressure difference across the wing; `weight` (N): weight of the aircraft; `frac` (pure number): fractional increase of the air speed on top

**Wave**: an electromagnetic (or any) wave: wavelength, frequency, wave speed, wavenumber  
slots: `lam` (m): wavelength; `nu` (Hz): frequency; `c` (m/s): speed of the wave; `wavenumber` (m^-1): wavenumber (1 / wavelength)

**Photons**: light as photons from a source (lamp, bulb, radiation) hitting a metal surface: frequency, wavelength, photon energy, power, number of photons, energy per mole, work function, kinetic energy of the emitted electrons  
slots: `nu` (Hz): frequency of the light; `lam` (m): wavelength of the light; `E` (J): energy of one photon; `power` (W): power of the source; `N` (s^-1): photons emitted per second; `E_mol` (J/mol): energy of one mole of photons; `W0` (J): work function of the metal; `KE` (J): kinetic energy of an emitted electron; `lam0` (m): threshold wavelength; `nu0` (Hz, alternative to lam0): threshold frequency

**MovingBall**: a moving particle or ball (electron, golf ball): mass, speed, momentum, de Broglie wavelength, uncertainty in speed and position  
slots: `m` (kg): mass; `v` (m/s): speed; `p` (kg m/s): momentum; `lam` (m): de Broglie wavelength; `dv` (m/s): uncertainty in speed; `dx` (m): uncertainty in position

## Worked examples (each was checked by the program)

### Example: example-cylinder

Question: The volume of a cylinder is 1540 cm³ and the radius of its base is 7 cm. Find its height. (Take π = 22/7)

Plan:
```json
{
 "schema": "wsp-1",
 "id": "example-cylinder",
 "subject": "maths",
 "question": "The volume of a cylinder is 1540 cm³ and the radius of its base is 7 cm. Find its height. (Take π = 22/7)",
 "unit_mode": "as_given",
 "quantities": [
  {
   "id": "V",
   "symbol": "V",
   "unit": "cm^3",
   "role": "given",
   "value": "1540",
   "quote": "1540 cm³"
  },
  {
   "id": "r",
   "symbol": "r",
   "unit": "cm",
   "role": "given",
   "value": "7",
   "quote": "7 cm"
  },
  {
   "id": "pi",
   "symbol": "\\pi",
   "unit": "",
   "role": "constant",
   "value": "22/7",
   "quote": "π = 22/7"
  },
  {
   "id": "h",
   "symbol": "h",
   "unit": "cm",
   "role": "find",
   "quote": "height"
  }
 ],
 "steps": [
  {
   "find": "h",
   "equation": "V = pi*r^2*h"
  }
 ],
 "figure": {
  "tool": "Cylinder",
  "bind": {
   "radius": "r",
   "height": "h",
   "volume": "V"
  }
 }
}
```

### Example: example-mcq-height

Question: A ball is thrown vertically upward with a speed of 20 m s⁻¹. Taking g = 10 m s⁻², the maximum height it reaches is (a) 10 m (b) 20 m (c) 40 m (d) 5 m

Plan:
```json
{
 "schema": "wsp-1",
 "id": "example-mcq-height",
 "subject": "physics",
 "question": "A ball is thrown vertically upward with a speed of 20 m s⁻¹. Taking g = 10 m s⁻², the maximum height it reaches is (a) 10 m (b) 20 m (c) 40 m (d) 5 m",
 "unit_mode": "si",
 "quantities": [
  {
   "id": "u",
   "symbol": "u",
   "unit": "m s^-1",
   "role": "given",
   "value": "20",
   "quote": "20 m s⁻¹"
  },
  {
   "id": "g",
   "symbol": "g",
   "unit": "m s^-2",
   "role": "given",
   "value": "10",
   "quote": "g = 10 m s⁻²"
  },
  {
   "id": "H",
   "symbol": "H",
   "unit": "m",
   "role": "find",
   "quote": "maximum height"
  }
 ],
 "steps": [
  {
   "find": "H",
   "equation": "u^2 = 2*g*H"
  }
 ],
 "figure": null,
 "options": [
  {
   "label": "a",
   "value": "10",
   "unit": "m"
  },
  {
   "label": "b",
   "value": "20",
   "unit": "m"
  },
  {
   "label": "c",
   "value": "40",
   "unit": "m"
  },
  {
   "label": "d",
   "value": "5",
   "unit": "m"
  }
 ],
 "answer_for_options": "H"
}
```

### Example: example-press

Question: The small piston of a hydraulic press has an area of 10 cm² and the large piston an area of 500 cm². A force of 200 N is applied on the small piston. (a) What force does the large piston exert? (b) If the small piston moves down 15 cm, how far does the large piston rise?

Plan:
```json
{
 "schema": "wsp-1",
 "id": "example-press",
 "subject": "physics",
 "question": "The small piston of a hydraulic press has an area of 10 cm² and the large piston an area of 500 cm². A force of 200 N is applied on the small piston. (a) What force does the large piston exert? (b) If the small piston moves down 15 cm, how far does the large piston rise?",
 "unit_mode": "si",
 "quantities": [
  {
   "id": "A1",
   "symbol": "A_1",
   "unit": "cm^2",
   "role": "given",
   "value": "10",
   "quote": "10 cm²"
  },
  {
   "id": "A2",
   "symbol": "A_2",
   "unit": "cm^2",
   "role": "given",
   "value": "500",
   "quote": "500 cm²"
  },
  {
   "id": "F1",
   "symbol": "F_1",
   "unit": "N",
   "role": "given",
   "value": "200",
   "quote": "200 N"
  },
  {
   "id": "x1",
   "symbol": "x_1",
   "unit": "cm",
   "role": "given",
   "value": "15",
   "quote": "15 cm"
  },
  {
   "id": "F2",
   "symbol": "F_2",
   "unit": "N",
   "role": "find",
   "part": "a",
   "quote": "What force does the large piston exert"
  },
  {
   "id": "x2",
   "symbol": "x_2",
   "unit": "cm",
   "role": "find",
   "part": "b",
   "quote": "how far does the large piston rise"
  }
 ],
 "steps": [
  {
   "find": "F2",
   "equation": "F1/A1 = F2/A2"
  },
  {
   "find": "x2",
   "equation": "A1*x1 = A2*x2"
  }
 ],
 "figure": {
  "tool": "HydraulicLift",
  "bind": {
   "A_small": "A1",
   "A_big": "A2",
   "F_small": "F1",
   "F_big": "F2",
   "x_small": "x1",
   "x_big": "x2"
  }
 }
}
```

### Example: example-room

Question: A room is 5.0 m long, 4.0 m wide and 3.0 m high. The density of air is 1.2 kg m⁻³. Find the weight of the air in the room.

Plan:
```json
{
 "schema": "wsp-1",
 "id": "example-room",
 "subject": "physics",
 "question": "A room is 5.0 m long, 4.0 m wide and 3.0 m high. The density of air is 1.2 kg m⁻³. Find the weight of the air in the room.",
 "unit_mode": "si",
 "quantities": [
  {
   "id": "l",
   "symbol": "l",
   "unit": "m",
   "role": "given",
   "value": "5.0",
   "quote": "5.0 m long"
  },
  {
   "id": "b",
   "symbol": "b",
   "unit": "m",
   "role": "given",
   "value": "4.0",
   "quote": "4.0 m wide"
  },
  {
   "id": "h",
   "symbol": "h",
   "unit": "m",
   "role": "given",
   "value": "3.0",
   "quote": "3.0 m high"
  },
  {
   "id": "rho",
   "symbol": "\\rho",
   "unit": "kg m^-3",
   "role": "given",
   "value": "1.2",
   "quote": "1.2 kg m⁻³"
  },
  {
   "id": "g",
   "symbol": "g",
   "unit": "m s^-2",
   "role": "constant",
   "value": "9.8"
  },
  {
   "id": "V",
   "symbol": "V",
   "unit": "m^3",
   "role": "intermediate"
  },
  {
   "id": "m",
   "symbol": "m",
   "unit": "kg",
   "role": "intermediate"
  },
  {
   "id": "W",
   "symbol": "W",
   "unit": "N",
   "role": "find",
   "quote": "weight of the air",
   "sig_figs": 2
  }
 ],
 "steps": [
  {
   "find": "V",
   "equation": "V = l*b*h"
  },
  {
   "find": "m",
   "equation": "m = rho*V"
  },
  {
   "find": "W",
   "equation": "W = m*g"
  }
 ],
 "figure": null
}
```

### Example: example-water

Question: Calculate the number of molecules present in 36 g of water. (Atomic masses: H = 1 u, O = 16 u; Avogadro constant 6.022 × 10²³ mol⁻¹)

Plan:
```json
{
 "schema": "wsp-1",
 "id": "example-water",
 "subject": "chemistry",
 "question": "Calculate the number of molecules present in 36 g of water. (Atomic masses: H = 1 u, O = 16 u; Avogadro constant 6.022 × 10²³ mol⁻¹)",
 "unit_mode": "as_given",
 "quantities": [
  {
   "id": "m",
   "symbol": "m",
   "unit": "g",
   "role": "given",
   "value": "36",
   "quote": "36 g"
  },
  {
   "id": "MH",
   "symbol": "M_\\mathrm{H}",
   "unit": "g/mol",
   "role": "given",
   "value": "1",
   "quote": "H = 1 u"
  },
  {
   "id": "MO",
   "symbol": "M_\\mathrm{O}",
   "unit": "g/mol",
   "role": "given",
   "value": "16",
   "quote": "O = 16 u"
  },
  {
   "id": "NA",
   "symbol": "N_A",
   "unit": "mol^-1",
   "role": "given",
   "value": "6.022e23",
   "quote": "6.022 × 10²³ mol⁻¹"
  },
  {
   "id": "M",
   "symbol": "M",
   "unit": "g/mol",
   "role": "intermediate"
  },
  {
   "id": "n",
   "symbol": "n",
   "unit": "mol",
   "role": "intermediate"
  },
  {
   "id": "N",
   "symbol": "N",
   "unit": "",
   "role": "find",
   "quote": "number of molecules",
   "sig_figs": 4
  }
 ],
 "steps": [
  {
   "find": "M",
   "equation": "M = 2*MH + MO"
  },
  {
   "find": "n",
   "equation": "n = m/M"
  },
  {
   "find": "N",
   "equation": "N = n*NA"
  }
 ],
 "figure": null
}
```
