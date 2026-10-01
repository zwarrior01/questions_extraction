from build import *

# ============================================================== 5.9 The potential energy of a spring
hooke = [
    P("sh-p1", r"The spring force is the standard example of a **variable force that is conservative**. Picture a block on a "
               r"**smooth** horizontal surface, tied to a light (massless) spring whose other end is fixed to a rigid wall. Measure "
               r"the block's displacement $x$ from the **equilibrium position** (spring neither stretched nor compressed).",
      c=["spring-setup"]),
    F("fig-spring", "spring_block", {"x": 0.3, "k": 200},
      r"Block on a spring (Fig. 5.7 a–c). Drag $x$ through zero: the spring force always points back towards $x = 0$.", c=["hookes-law"]),
    FX("sh-fx", "Hooke's law", r"F_s = -kx",
       quick=r"$F_s = -kx$: the spring force opposes the displacement.",
       where=[["F_s", "spring force on the block"], ["x", "displacement from equilibrium (+ stretched, − compressed)"],
              ["k", r"spring constant, N m$^{-1}$: large $k$ = **stiff** spring, small $k$ = **soft** spring"]],
       note="The minus sign: the force always acts towards the equilibrium position (a restoring force).", c=["hookes-law"]),
    P("sh-p2", r"Pull the {{fig-spring.block|block}} out and the {{fig-spring.spring-force|spring force}} points back towards the wall; "
               r"push it in and the force points away. In both cases it points back towards {{fig-spring.equilibrium|$x = 0$}}.",
      c=["hookes-law"]),
    T("sh-t1", ["State (Fig. 5.7)", r"Displacement $x$", r"Spring force $F_s$"], [
        ["(a) Equilibrium", "0", "0"], ["(b) Stretched", r"$x > 0$", r"$F_s < 0$ (towards the wall)"],
        ["(c) Compressed", r"$x < 0$", r"$F_s > 0$ (away from the wall)"],
    ], title="Signs of x and the spring force", quick=r"Stretched: $x > 0$, $F_s < 0$. Compressed: $x < 0$, $F_s > 0$.", c=["spring-signs"]),
    TRAP("sh-tr1", r"The minus sign in $F_s = -kx$ is about **direction**, not size. The magnitude is $k|x|$; the force always points "
                   r"towards equilibrium.", quick=r"$|F_s| = k|x|$, always towards $x = 0$.", c=["spring-signs"]),
    CHK("sh-chk", [
        ("A spring of constant 200 N/m is compressed by 0.1 m. The spring force on the block is:", ["20 N towards the wall", "20 N away from the wall",
                                                                                                     "2000 N away from the wall", "zero"], 1,
         r"$|F| = kx = 200\times0.1 = 20$ N; for a compression it pushes away from the wall."),
        ("A stiff spring has:", ["a small spring constant", "a large spring constant", "no spring constant", "a negative spring constant"], 1,
         "Large k: a large force for a small stretch."),
    ]),
]

spring_pe = [
    DER("sp5-der1", "Work done by the spring as the block is pulled out", r"block pulled slowly from $x = 0$ to $x = x_m$",
        [(r"W_s = \int_0^{x_m} F_s\,dx", "work of a variable force"), (r"= -\int_0^{x_m} kx\,dx", r"Hooke's law, $F_s = -kx$")],
        r"W_s = -\frac{kx_m^2}{2}", quick=r"Spring's work from 0 to $x_m$: $W_s = -\tfrac{1}{2}kx_m^2$ (the pulling force does $+\tfrac{1}{2}kx_m^2$).",
        c=["spring-work"]),
    F("fig-spring-graph", "spring_work_graph", {"k": 200, "xm": 0.4},
      r"$F_s$ against $x$ (Fig. 5.7 d): the spring's work is the shaded triangle, $-\tfrac{1}{2}kx_m^2$.", c=["spring-work"]),
    P("sp5-p1", r"The same result is the {{fig-spring-graph.area|area of the shaded triangle}} under {{fig-spring-graph.line|the line $F_s = -kx$}}: "
                r"base $x_m$, height $kx_m$, and it lies below the axis, so the work is negative. The **external** pulling force does "
                r"**positive** work $+\tfrac{1}{2}kx_m^2$ because it overcomes the spring force. Compressing the spring by $x_c$ also "
                r"gives $W_s = -\tfrac{1}{2}kx_c^2$.", c=["spring-work"]),
    DER("sp5-der2", "From any position to any other", r"block moved from $x_i$ to $x_f$",
        [(r"W_s = -\int_{x_i}^{x_f} kx\,dx", "integrate Hooke's law"),
         (r"= \frac{kx_i^2}{2} - \frac{kx_f^2}{2}", "depends only on the end points"),
         (r"x_f = x_i \Rightarrow W_s = 0", "a cyclic process (out and back)")],
        r"W_s = \frac{kx_i^2}{2} - \frac{kx_f^2}{2}", quick=r"$W_s = \tfrac{1}{2}kx_i^2 - \tfrac{1}{2}kx_f^2$; zero over a cycle: the spring force is conservative.",
        c=["spring-conservative"]),
    FX("sp5-fx", "Potential energy of a spring", r"V(x) = \frac{kx^2}{2}",
       quick=r"$V(x) = \tfrac{1}{2}kx^2$, zero at equilibrium; check: $-dV/dx = -kx = F_s$.",
       where=[["x", "extension or compression from equilibrium"], ["k", "spring constant"]],
       note=r"The zero of V is chosen at the equilibrium position. Check: $-dV/dx = -kx$, which is Hooke's law.", c=["spring-pe"]),
    CHK("sp5-chk", [
        ("A spring (k = 400 N/m) is stretched by 0.05 m. Its potential energy is:", ["0.5 J", "1 J", "10 J", "20 J"], 0,
         r"$V = \tfrac{1}{2}kx^2 = \tfrac{1}{2}\times400\times0.0025 = 0.5$ J."),
        ("The work done by a spring force when the block goes out to x and comes back to the start is:", ["positive", "negative", "zero", r"$kx^2$"], 2,
         r"$W = \tfrac{1}{2}kx_i^2 - \tfrac{1}{2}kx_f^2$ with $x_f = x_i$: a conservative force does zero work over a cycle."),
    ]),
]

oscillation = [
    P("so-p1", r"Pull the block to $x_m$ and release it. Only the spring force does work, so mechanical energy is conserved. At any "
               r"point $x$ between $-x_m$ and $+x_m$:", c=["spring-oscillation"]),
    FX("so-fx1", "Energy of the oscillating block", r"\tfrac{1}{2}kx_m^2 = \tfrac{1}{2}kx^2 + \tfrac{1}{2}mv^2",
       quick=r"$\tfrac{1}{2}kx_m^2 = \tfrac{1}{2}kx^2 + \tfrac{1}{2}mv^2$; fastest at $x = 0$: $v_m = x_m\sqrt{k/m}$.", c=["spring-oscillation"]),
    F("fig-spring-energy", "spring_energy", {"k": 200, "xm": 0.3, "x": 0.15, "m": 2},
      r"$V$ and $K$ against $x$ (Fig. 5.8): two parabolas that always add up to the same $E$. Move $x$ and read both.", c=["spring-oscillation"]),
    P("so-p2", r"The {{fig-spring-energy.potential|potential energy}} is largest at {{fig-spring-energy.turning|the turning points $\pm x_m$}}, "
               r"where the block stops; the {{fig-spring-energy.kinetic|kinetic energy}} is largest at $x = 0$. Their sum is the "
               r"{{fig-spring-energy.total|constant total $E$}}.", c=["spring-oscillation"]),
    DER("so-der", "Maximum speed", r"all energy kinetic at $x = 0$",
        [(r"\tfrac{1}{2}mv_m^2 = \tfrac{1}{2}kx_m^2", "at equilibrium V = 0"), (r"v_m = x_m\sqrt{\frac{k}{m}}", "solve for the speed")],
        r"v_m = x_m\sqrt{k/m}", quick=r"$v_m = x_m\sqrt{k/m}$; $k/m$ has dimensions $[T^{-2}]$.", c=["spring-max-speed"]),
    EX("so-ex1", r"**Example 5.8** A car of mass 1000 kg moving at 18.0 km/h on a smooth road hits a horizontally mounted spring of "
                 r"constant $6.25\times10^3$ N m$^{-1}$. What is the maximum compression of the spring?", [
        r"Speed: $18$ km/h $= 5$ m s$^{-1}$ (useful: 36 km/h = 10 m s$^{-1}$).",
        r"Kinetic energy: $K = \tfrac{1}{2}mv^2 = \tfrac{1}{2}\times10^3\times5\times5 = 1.25\times10^4$ J.",
        r"At maximum compression all of it is spring energy: $\tfrac{1}{2}kx_m^2 = 1.25\times10^4$ J.",
        r"$x_m = \sqrt{\dfrac{2\times1.25\times10^4}{6.25\times10^3}} = \sqrt{4} = 2.00$ m.",
    ], c=["spring-oscillation"]),
    TIP("so-tip", r"The current reprint prints this spring constant as $5.25\times10^3$ N m$^{-1}$, a misprint: the book's answers "
                  r"(2.00 m here, 1.35 m in Example 5.9) come from $6.25\times10^3$ N m$^{-1}$. With $5.25\times10^3$ they would be "
                  r"2.18 m and 1.43 m."),
    F("fig-turn", "potential_curve", {"fn": "0.25*x^2", "x_min": -3, "x_max": 3, "y_min": 0, "y_max": 2, "E": 1, "x_ticks": [-2, 2],
                                      "y_ticks": [1], "unit": "J", "x_label": "x (m)"},
      r"$V(x) = kx^2/2$ with $k = 0.5$ N m$^{-1}$ (Exercise 5.4, Fig. 5.12). Raise or lower $E$: the particle can only be where $V \le E$.",
      c=["turning-points"]),
    P("so-p3", r"A particle can be only where $K = E - V \ge 0$. Where the {{fig-turn.curve|curve}} rises above the "
               r"{{fig-turn.energy|energy level $E$}}, the particle cannot go ({{fig-turn.forbidden|shaded}}); it turns back at the "
               r"{{fig-turn.turning|points where $V = E$}}. For $E = 1$ J and $k = 0.5$ N m$^{-1}$: $\tfrac{1}{2}(0.5)x^2 = 1$ gives $x = \pm2$ m.",
      c=["turning-points"]),
    CHK("so-chk", [
        (r"A block on a spring oscillates between $-x_m$ and $+x_m$. Its speed is greatest at:", [r"$x = +x_m$", r"$x = -x_m$", r"$x = 0$", r"$x = x_m/2$"], 2,
         r"At $x = 0$ the spring energy is zero, so all the energy is kinetic."),
        (r"If the amplitude $x_m$ of a spring-block oscillation is doubled (same $k$, $m$), the maximum speed:", ["halves", "stays the same", "doubles", "quadruples"], 2,
         r"$v_m = x_m\sqrt{k/m} \propto x_m$."),
    ]),
]

remarks = [
    L("sr-l1", [
        "**Time is missing.** Energy methods give the compression of the spring, but not **how long** it takes; for that you need Newton's second law.",
        "**Not all forces are conservative.** Friction is non-conservative, and then mechanical energy is not conserved (Example 5.9).",
        "**The zero of potential energy is arbitrary.** Choose it for convenience, then keep it fixed for the whole problem.",
    ], style="number", title="Three remarks the textbook makes", c=["remarks"]),
    EX("sr-ex1", r"**Example 5.9** Repeat Example 5.8 with a coefficient of friction $\mu = 0.5$ between the car and the road. Find the "
                 r"maximum compression.", [
        "Friction and the spring force both oppose the compression (figure below), so use the work-energy theorem, not conservation of mechanical energy.",
        r"$\Delta K = 0 - \tfrac{1}{2}mv^2$; work by the net force $W = -\tfrac{1}{2}kx_m^2 - \mu mg\,x_m$.",
        r"Equate: $\tfrac{1}{2}mv^2 = \tfrac{1}{2}kx_m^2 + \mu mg\,x_m$, with $\mu mg = 0.5\times10^3\times10 = 5\times10^3$ N.",
        r"Quadratic: $kx_m^2 + 2\mu mg\,x_m - mv^2 = 0$, so $x_m = \dfrac{-\mu mg + \left[\mu^2m^2g^2 + mkv^2\right]^{1/2}}{k}$ (positive root).",
        r"With $k = 6.25\times10^3$ N m$^{-1}$: $x_m = 1.35$ m, less than the 2.00 m without friction, as expected.",
    ], c=["non-conservative"]),
    F("fig-car", "spring_block", {"x": -1.35, "k": 6250, "x_max": 2, "body": "car", "forces": ["spring", "normal", "weight", "friction"],
                                  "moving": "left", "m": 1000, "mu": 0.5, "g": 10},
      "The forces on the car as it compresses the spring (Fig. 5.9): the spring force and friction both oppose the compression.",
      c=["non-conservative"], controls=["x"]),
    P("sr-p1", r"On the car, the {{fig-car.spring-force|spring force}} and {{fig-car.friction|friction}} both point opposite to its "
               r"{{fig-car.velocity|motion}}, while {{fig-car.normal|the normal force}} and {{fig-car.weight|the weight}} do no work.",
      c=["non-conservative"]),
    DER("sr-der", "Energy with a non-conservative force", r"a conservative force $F_c$ and a non-conservative force $F_{nc}$",
        [(r"(F_c + F_{nc})\,\Delta x = \Delta K", "work-energy theorem"), (r"F_c\,\Delta x = -\Delta V", "the conservative part has a potential energy"),
         (r"\Delta(K + V) = F_{nc}\,\Delta x", "combine"), (r"\Delta E = F_{nc}\,\Delta x", "E = K + V")],
        r"E_f - E_i = W_{nc}", quick=r"$E_f - E_i = W_{nc}$: friction's work changes the mechanical energy; it depends on the path.",
        c=["non-conservative"]),
    T("sr-t1", ["Force", "Zero of potential energy usually chosen at"], [
        [r"Spring, $V = \tfrac{1}{2}kx^2$", r"the equilibrium position ($x = 0$)"],
        [r"Gravity near the earth, $V = mgh$", "the earth's surface (or any convenient level)"],
        ["Universal gravitation (Chapter 7)", "an infinite distance from the source"],
    ], title="Where to put V = 0", quick="Spring: equilibrium; gravity: ground; universal gravitation: infinity.", c=["zero-of-pe"]),
    TRAP("sr-tr1", r"Once you fix the zero of potential energy in a problem, **keep it fixed**: \"you cannot change horses in midstream\". "
                   r"Only differences of $V$ matter physically.", quick=r"Fix $V = 0$ once; only $\Delta V$ matters.", c=["zero-of-pe"]),
    CHK("sr-chk", [
        ("In Example 5.9, conservation of mechanical energy cannot be used directly because:", ["the spring is massless", "friction is non-conservative",
                                                                                                "the car is too heavy", "the road is horizontal"], 1,
         r"Friction does work, so $E$ changes by $W_{nc}$."),
        ("With friction present, the maximum compression of the spring is:", ["more than without friction", "the same", "less than without friction", "zero"], 2,
         "Part of the kinetic energy goes into friction's negative work: 1.35 m instead of 2.00 m."),
    ], explain=(r"Why does the energy equation in Example 5.9 have an extra $\mu mg\,x_m$ term?", [
        r"Friction $\mu mg$ acts opposite to the motion during the compression",
        r"Its work over the compression $x_m$ is $-\mu mg\,x_m$",
        r"WE theorem: $\tfrac{1}{2}mv^2 = \tfrac{1}{2}kx_m^2 + \mu mg\,x_m$",
        r"This gives a quadratic in $x_m$ with the positive root 1.35 m"])),
]

spring_concepts = {
    "spring-setup": con("sh-p1", "Block-spring system", "Smooth surface, light spring, x from equilibrium."),
    "hookes-law": con("sh-fx", "Hooke's law", "F_s = −kx; k in N/m; stiff vs soft."),
    "spring-signs": con("sh-t1", "Signs of x and F_s", "Always opposite: restoring force."),
    "spring-work": con("sp5-der1", "Work done by the spring", "W_s = −½kx_m² (triangle area)."),
    "spring-conservative": con("sp5-der2", "Spring force is conservative", "W_s = ½kxᵢ² − ½kx_f²; zero over a cycle."),
    "spring-pe": con("sp5-fx", "Spring potential energy", "V(x) = ½kx², zero at equilibrium."),
    "spring-oscillation": con("so-fx1", "Energy in spring oscillation", "½kx_m² = ½kx² + ½mv²."),
    "spring-max-speed": con("so-der", "Maximum speed", "v_m = x_m√(k/m) at x = 0."),
    "turning-points": con("blk-fig-turn", "Turning points", "K = E − V ≥ 0; turn back where V = E."),
    "remarks": con("sr-l1", "Remarks on energy methods", "No time info; friction non-conservative; zero of V arbitrary."),
    "non-conservative": con("sr-der", "Non-conservative forces", "E_f − E_i = W_nc."),
    "zero-of-pe": con("sr-t1", "Zero of potential energy", "Choose for convenience, keep it fixed."),
}

NOTE_59 = note("5.9", "f8ce1482-dbcc-4190-8f84-dfc83de105cd", "The potential energy of a spring", [
    sub("hookes-law", "78cc6990-67cd-454f-88cf-e2406c3a3446", "Hooke's law and the spring force", hooke),
    sub("spring-pe", "57b3a6d1-0bbd-4a81-ad69-f1196d0d5874", r"Potential energy of a spring, $V(x) = \tfrac{1}{2}kx^2$", spring_pe),
    sub("spring-oscillation", "b02cf9a3-d91b-4e5d-825e-b1d4e9d1491a", "Conservation of energy in spring-mass oscillations", oscillation),
    sub("spring-remarks", "b79bd26f-e7ce-443a-b768-88b1ec6d88db", "Remarks: non-conservative forces and the zero of potential", remarks),
], spring_concepts, [
    r"Hooke's law $F_s = -kx$: a restoring force; $k$ in N m$^{-1}$ (stiff = large $k$).",
    r"Spring's work from 0 to $x_m$: $-\tfrac{1}{2}kx_m^2$ (triangle area); from $x_i$ to $x_f$: $\tfrac{1}{2}kx_i^2 - \tfrac{1}{2}kx_f^2$.",
    r"Zero work over a cycle, so the spring force is conservative; $V(x) = \tfrac{1}{2}kx^2$.",
    r"Oscillation: $\tfrac{1}{2}kx_m^2 = \tfrac{1}{2}kx^2 + \tfrac{1}{2}mv^2$; $v_m = x_m\sqrt{k/m}$ at $x = 0$.",
    r"Turning points where $V = E$: $V = 0.25x^2 = 1$ J gives $x = \pm2$ m.",
    r"With friction: $E_f - E_i = W_{nc}$; Example 5.9 gives $x_m = 1.35$ m instead of 2.00 m.",
    "The zero of potential energy is arbitrary but must stay fixed within a problem.",
])

# ============================================================== 5.10 Power
power_def = [
    P("pw-p1", r"Two people can do the same work, one slowly and one quickly. **Power** measures the **rate** at which work is done or "
               r"energy is transferred: climbing four floors fast takes more power than climbing them slowly.", c=["power-idea"]),
    FX("pw-fx1", "Average power", r"P_{av} = \frac{W}{t}", quick=r"$P_{av} = W/t$: total work over total time.",
       where=[["W", "work done"], ["t", "total time taken"]], c=["power-avg"]),
    FX("pw-fx2", "Instantaneous power", r"P = \frac{dW}{dt}", quick=r"$P = dW/dt$: the limit of the average power as the interval → 0.", c=["power-inst"]),
    DER("pw-der", "Power in terms of force and velocity", r"a force $\mathbf{F}$ moving its point of application by $d\mathbf{r}$",
        [(r"dW = \mathbf{F}\cdot d\mathbf{r}", "work in a small displacement"), (r"P = \frac{dW}{dt} = \mathbf{F}\cdot\frac{d\mathbf{r}}{dt}", "divide by dt"),
         (r"\frac{d\mathbf{r}}{dt} = \mathbf{v}", "instantaneous velocity")],
        r"P = \mathbf{F}\cdot\mathbf{v}", quick=r"$P = \mathbf{F}\cdot\mathbf{v} = Fv\cos\theta$.", c=["power-fv"]),
    L("pw-l1", [
        "Power is a **scalar** (it is a dot product).",
        r"Dimensions: $[ML^2T^{-3}]$.",
        r"SI unit: the **watt** (W): $1\,\text{W} = 1\,\text{J s}^{-1}$, named after James Watt, an innovator of the steam engine.",
    ], title="Power at a glance", quick=r"Scalar; $[ML^2T^{-3}]$; watt = J/s.", c=["power-units"]),
    CHK("pw-chk", [
        ("A force of 10 N moves a body at a steady 3 m/s along the force. The power delivered is:", ["3.3 W", "13 W", "30 W", "0.3 W"], 2,
         r"$P = Fv = 10\times3 = 30$ W."),
        ("The dimensional formula of power is:", [r"$[ML^2T^{-2}]$", r"$[ML^2T^{-3}]$", r"$[MLT^{-3}]$", r"$[ML^2T^{-1}]$"], 1, r"Work per time: $[ML^2T^{-2}]/[T]$."),
    ]),
]

power_units = [
    T("pu-t1", ["Unit", "Value", "Where it is used"], [
        ["watt (W)", r"$1$ J s$^{-1}$", "SI unit of power"],
        ["horse-power (hp)", "1 hp = 746 W", "Output of automobiles, motorbikes"],
        ["kilowatt hour (kWh)", r"$3.6\times10^6$ J", "**Energy** on electricity bills: a unit of energy, not power"],
    ], title="Units around power", quick="1 hp = 746 W; 1 kWh = 3.6 × 10⁶ J (energy).", c=["power-units-table"]),
    DER("pu-der", "Why 1 kWh = 3.6 × 10⁶ J", "a 100 W bulb on for 10 hours",
        [(r"100\,\text{W}\times10\,\text{h} = 1000\,\text{W h}", "power × time = energy"), (r"= 1\,\text{kWh}", "1000 W h is one kilowatt hour"),
         (r"= 10^3\,\text{W}\times3600\,\text{s}", "convert to SI")],
        r"1\,\text{kWh} = 3.6\times10^6\,\text{J}", quick=r"$1$ kWh $= 10^3$ W $\times 3600$ s $= 3.6\times10^6$ J.", c=["kwh"]),
    EX("pu-ex1", r"**Example 5.10** A lift can carry a maximum load of 1800 kg (lift + passengers) and moves up at a constant 2 m s$^{-1}$. "
                 r"Friction opposing the motion is 4000 N. Find the minimum power the motor must deliver, in watts and in horse-power.", [
        r"Downward force on the lift: $F = mg + F_f = 1800\times10 + 4000 = 22000$ N.",
        "At constant speed the motor's pull must balance this force.",
        r"Power: $P = Fv = 22000\times2 = 44000$ W.",
        r"In horse-power: $44000/746 \approx 59$ hp.",
    ], c=["lift-power"]),
    F("fig-lift", "lift_power", {"m": 1800, "v": 2, "f": 4000, "g": 10},
      r"The lift of Example 5.10. Change the load, the speed or the friction and read the motor power $P = Fv$.", c=["lift-power"]),
    P("pu-p1", r"The {{fig-lift.cable|cable's pull}} must balance the {{fig-lift.weight|weight}} plus {{fig-lift.friction|friction}}, "
               r"because the {{fig-lift.velocity|velocity}} is constant. Power is that force times the speed.", c=["lift-power"]),
    TRAP("pu-tr1", r"Your electricity bill counts **energy** in kWh, not power. A 1 kW heater used for 3 hours uses 3 kWh $= 1.08\times10^7$ J.",
         quick="kWh is energy; kW is power.", c=["kwh"]),
    CHK("pu-chk", [
        ("A 60 W bulb runs for 50 hours. The energy used is:", ["3 kWh", "30 kWh", "0.3 kWh", "3000 kWh"], 0, r"$60$ W $\times$ $50$ h $= 3000$ W h $= 3$ kWh."),
        ("One horse-power is:", ["746 J", "746 W", "1000 W", r"$3.6\times10^{6}$ J"], 1, "1 hp = 746 W, a unit of power."),
    ], explain=(r"In Example 5.10, why is the motor's force $mg$ + friction, and not just $mg$?", [
        "The lift moves up at a constant speed: no acceleration, so net force is zero",
        r"Down: weight $mg$ and friction 4000 N (friction opposes the upward motion)",
        r"Up: the motor's pull must balance both: $F = mg + f = 22000$ N",
        r"Power $P = Fv = 22000\times2 = 44000$ W $\approx 59$ hp"])),
]

power_concepts = {
    "power-idea": con("pw-p1", "Power", "Rate of doing work or transferring energy."),
    "power-avg": con("pw-fx1", "Average power", "P_av = W/t."),
    "power-inst": con("pw-fx2", "Instantaneous power", "P = dW/dt."),
    "power-fv": con("pw-der", "Power as F·v", "P = F·v."),
    "power-units": con("pw-l1", "Unit and dimensions of power", "Watt = J/s; [ML²T⁻³]; scalar."),
    "power-units-table": con("pu-t1", "Units around power", "1 hp = 746 W; kWh is energy."),
    "kwh": con("pu-der", "The kilowatt hour", "1 kWh = 3.6 × 10⁶ J."),
    "lift-power": con("pu-ex1", "Lift example", "P = (mg + f)v = 44000 W ≈ 59 hp."),
}

NOTE_510 = note("5.10", "a9ef129e-7a2e-4ec7-ae97-e0d3228f9fb9", "Power", [
    sub("power-definition", "e98f25c1-6aa3-43ab-92c7-e27f68b772a1", "Average and instantaneous power", power_def),
    sub("power-units", "3590e101-4a84-4a15-8205-cf546246e1e2", "Units of power: watt, kilowatt hour, horse-power", power_units),
], power_concepts, [
    r"Power is the rate of doing work: $P_{av} = W/t$, $P = dW/dt$.",
    r"$P = \mathbf{F}\cdot\mathbf{v}$: a scalar; $[ML^2T^{-3}]$; watt $= 1$ J s$^{-1}$.",
    "1 hp = 746 W (engines, motorbikes).",
    r"1 kWh $= 10^3$ W $\times 3600$ s $= 3.6\times10^6$ J: a unit of **energy** on electricity bills.",
    r"Lift at constant speed: $P = (mg + f)v = 22000\times2 = 44000$ W $\approx 59$ hp.",
])

# ============================================================== 5.11 Collisions
coll_intro = [
    P("ci-p1", r"Billiards, marbles and carrom are all about **collisions**. Physics looks for quantities that stay the same through such "
               r"events. Here we apply the laws of **momentum** and **energy** to the idealised collision of two masses: $m_1$ moving "
               r"with speed $v_{1i}$ (i for *initial*) strikes $m_2$ at rest. Taking $m_2$ at rest loses no generality.", c=["collision-setup"]),
    L("ci-l1", [
        "**Momentum**: the total linear momentum is conserved in **every** collision.",
        "**Kinetic energy**: conserved only in **elastic** collisions.",
        "**Total energy**: always conserved; kinetic energy lost goes into heat, sound and deformation.",
    ], title="What is conserved in a collision", quick="Momentum: always. Kinetic energy: only if elastic. Total energy: always.", c=["collision-conserved"]),
    CHK("ci-chk", [
        ("In every collision of two bodies (no external force), which quantity is always conserved?", ["kinetic energy", "total linear momentum",
                                                                                                         "the speed of each body", "the momentum of each body"], 1,
         "Internal forces are equal and opposite, so the total momentum cannot change."),
        ("A collision in which some kinetic energy turns into heat and sound is:", ["elastic", "inelastic", "impossible", "a one-dimensional collision"], 1,
         "Kinetic energy is not conserved, so it is inelastic."),
    ]),
]

elastic = [
    DER("ce-der", "Why momentum is always conserved", r"mutual forces $\mathbf{F}_{12}$, $\mathbf{F}_{21}$ during the collision time $\Delta t$",
        [(r"\Delta\mathbf{p}_1 = \mathbf{F}_{12}\,\Delta t,\quad \Delta\mathbf{p}_2 = \mathbf{F}_{21}\,\Delta t", "impulse on each body"),
         (r"\mathbf{F}_{12} = -\mathbf{F}_{21}", "Newton's third law, true at every instant")],
        r"\Delta\mathbf{p}_1 + \Delta\mathbf{p}_2 = 0", quick=r"$\Delta\mathbf{p}_1 + \Delta\mathbf{p}_2 = 0$, even though the forces vary during the collision.",
        c=["momentum-conserved"]),
    T("ce-t1", ["Type", "Kinetic energy", "After the collision", "Picture: the 'spring' between them"], [
        ["**Elastic**", "conserved (initial = final)", "bodies separate", "regains its shape fully, no loss"],
        ["**Inelastic**", "partly lost (heat, sound)", "bodies separate", "partly relieved; some energy lost"],
        ["**Completely inelastic**", "maximum loss", "bodies **move together**", "deformation not relieved"],
    ], title="Elastic, inelastic and completely inelastic", quick="Elastic: K conserved. Inelastic: K lost. Completely inelastic: stick together.",
       c=["collision-types"]),
    TRAP("ce-tr1", r"In an elastic collision the kinetic energy is equal **before and after**, not **during**: while in contact the bodies "
                   r"are deformed and may even be momentarily at rest relative to each other. Momentum, though, is conserved at every instant.",
         quick="Elastic: K equal before and after, not during the contact.", c=["collision-types"]),
    CHK("ce-chk", [
        ("In a completely inelastic collision, the two bodies:", ["bounce apart with the same speeds", "move together after the collision",
                                                                   "both stop", "conserve kinetic energy"], 1, "They stick and move with a common velocity."),
        ("During an elastic collision (while the bodies are in contact), the total kinetic energy:", ["is conserved at every instant", "is zero",
                                                                                                        "may be less than its initial value", "is larger than its initial value"], 2,
         "Part is stored as deformation; it is returned by the end of the collision."),
    ]),
]

one_d = [
    DER("c1-der1", "Completely inelastic collision", r"$m_1$ at $v_{1i}$ hits $m_2$ at rest; they move off together at $v_f$",
        [(r"m_1v_{1i} = (m_1 + m_2)\,v_f", "momentum conservation"), (r"v_f = \frac{m_1}{m_1 + m_2}\,v_{1i}", "common velocity"),
         (r"\Delta K = \tfrac{1}{2}m_1v_{1i}^2 - \tfrac{1}{2}(m_1 + m_2)v_f^2", "kinetic energy lost")],
        r"\Delta K = \frac{1}{2}\frac{m_1m_2}{m_1 + m_2}\,v_{1i}^2", quick=r"$v_f = \dfrac{m_1v_{1i}}{m_1 + m_2}$; loss $\tfrac{1}{2}\dfrac{m_1m_2}{m_1 + m_2}v_{1i}^2 > 0$.",
        c=["inelastic-1d"]),
    F("fig-1d-stick", "collision_1d", {"m1": 2, "m2": 1, "u1": 3, "u2": 0, "type": "perfectly_inelastic"},
      "A completely inelastic collision: they stick. Momentum is kept; kinetic energy is lost.", c=["inelastic-1d"], controls=["m1", "m2", "u1"]),
    DER("c1-der2", "Elastic collision in one dimension", r"$\theta_1 = \theta_2 = 0$; momentum and kinetic energy both conserved",
        [(r"m_1v_{1i} = m_1v_{1f} + m_2v_{2f}", "momentum (5.23)"), (r"m_1v_{1i}^2 = m_1v_{1f}^2 + m_2v_{2f}^2", "kinetic energy (5.24)"),
         (r"v_{2f}(v_{1i} - v_{1f}) = v_{1i}^2 - v_{1f}^2", "divide one by the other after regrouping"),
         (r"v_{2f} = v_{1i} + v_{1f}", "cancel (v₁ᵢ − v₁f) (5.25)")],
        r"v_{1f} = \frac{m_1 - m_2}{m_1 + m_2}\,v_{1i},\qquad v_{2f} = \frac{2m_1}{m_1 + m_2}\,v_{1i}",
        quick=r"$v_{1f} = \dfrac{m_1 - m_2}{m_1 + m_2}v_{1i}$, $v_{2f} = \dfrac{2m_1}{m_1 + m_2}v_{1i}$.", c=["elastic-1d"]),
    F("fig-1d", "collision_1d", {"m1": 2, "m2": 1, "u1": 3, "u2": 0, "type": "elastic"},
      r"An elastic head-on collision with $m_2$ at rest. Set $m_1 = m_2$ and the first ball stops dead.", c=["elastic-1d"], controls=["m1", "m2", "u1"]),
    T("c1-t1", ["Case", "Result", "Meaning"], [
        [r"Equal masses, $m_1 = m_2$", r"$v_{1f} = 0$, $v_{2f} = v_{1i}$", "the first stops; the second moves off with its speed (they exchange velocities)"],
        [r"$m_2 \gg m_1$", r"$v_{1f} \simeq -v_{1i}$, $v_{2f} \simeq 0$", "the heavy one barely moves; the light one bounces back"],
    ], title="Two special cases", quick=r"Equal masses exchange velocities; a light ball bounces off a heavy one with reversed velocity.", c=["elastic-cases"]),
    EX("c1-ex1", r"**Example 5.11** In a nuclear reactor, fast neutrons ($\sim10^7$ m s$^{-1}$) must be slowed to $\sim10^3$ m s$^{-1}$. Show that "
                 r"a neutron loses most of its kinetic energy in an elastic collision with a light nucleus such as deuterium or carbon.", [
        r"Fraction the neutron keeps: $f_1 = \dfrac{K_{1f}}{K_{1i}} = \left(\dfrac{m_1 - m_2}{m_1 + m_2}\right)^2$.",
        r"Fraction passed on to the nucleus: $f_2 = 1 - f_1 = \dfrac{4m_1m_2}{(m_1 + m_2)^2}$.",
        r"Deuterium ($m_2 = 2m_1$): $f_1 = 1/9$, $f_2 = 8/9$: almost 90% is transferred.",
        r"Carbon: $f_1 = 71.6\%$, $f_2 = 28.4\%$ (in practice less, since head-on collisions are rare).",
        "A material of light nuclei that slows neutrons (heavy water, graphite) is called a **moderator**.",
    ], c=["moderator"]),
    F("fig-rows", "ball_rows", {"before": {"groups": [{"balls": [{"label": "1", "color": "v"}], "speed": "V", "moving": True},
                                                      {"balls": [{"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}]}]},
                                "rows": [{"tag": "(i)", "groups": [{"balls": [{"label": "1", "color": "v"}], "speed": "V = 0"},
                                                                   {"balls": [{"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}], "speed": "V/2", "moving": True}]},
                                         {"tag": "(ii)", "groups": [{"balls": [{"label": "1", "color": "v"}, {"label": "2", "color": "ink"}], "speed": "V = 0"},
                                                                    {"balls": [{"label": "3", "color": "sky"}], "speed": "V", "moving": True}]},
                                         {"tag": "(iii)", "groups": [{"balls": [{"label": "1", "color": "v"}, {"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}],
                                                                     "speed": "V/3", "moving": True}]}]},
      "Exercise 5.16: three identical ball bearings. Which result is possible if the collision is elastic?", c=["elastic-cases"]),
    P("c1-p1", r"Test each option with **both** conservation laws (each ball has mass $m$). All three keep the momentum $mV$. Kinetic "
               r"energy before is $\tfrac{1}{2}mV^2$. In {{fig-rows.row-1|(i)}} it is $\tfrac{1}{2}(2m)(V/2)^2 = \tfrac{1}{4}mV^2$; in "
               r"{{fig-rows.row-3|(iii)}} it is $\tfrac{1}{2}(3m)(V/3)^2 = \tfrac{1}{6}mV^2$. Only {{fig-rows.row-2|(ii)}} keeps "
               r"$\tfrac{1}{2}mV^2$: the velocity passes along the line, as equal masses exchange velocities.", c=["elastic-cases"]),
    F("fig-pendulum", "pendulum", {"L": 1.5, "theta": 30, "bob_b": True},
      "Exercise 5.17: bob A released from 30° hits an identical bob B at rest (elastic). Equal masses exchange velocities.", c=["elastic-cases"],
      controls=["theta", "L"]),
    TRAP("c1-tr1", r"Conserving momentum alone is not enough to pick the outcome of an elastic collision: (i), (ii) and (iii) all conserve "
                   r"momentum. Check the kinetic energy too.", quick="Elastic: check momentum and kinetic energy.", c=["elastic-cases"]),
    CHK("c1-chk", [
        ("A ball moving at 6 m/s hits an identical ball at rest, head-on and elastically. After the collision, the first ball:", ["moves at 3 m/s",
                                                                                                                                 "stops", "bounces back at 6 m/s", "moves at 6 m/s"], 1,
         r"Equal masses exchange velocities: $v_{1f} = 0$, $v_{2f} = 6$ m/s."),
        ("A 2 kg ball at 3 m/s sticks to a 1 kg ball at rest. Their common velocity is:", ["1 m/s", "1.5 m/s", "2 m/s", "3 m/s"], 2,
         r"$v = m_1v_{1i}/(m_1 + m_2) = 6/3 = 2$ m/s."),
    ], explain=("Explain why a neutron loses more energy colliding with deuterium than with carbon.", [
        r"In an elastic head-on collision the neutron keeps $f_1 = \left(\dfrac{m_1 - m_2}{m_1 + m_2}\right)^2$ of its energy",
        r"The closer the target mass is to the neutron's, the smaller $(m_1 - m_2)$ and so $f_1$",
        r"Deuterium ($2m_1$): $f_1 = 1/9$, so $8/9$ is transferred",
        r"Carbon (about $12m_1$): $f_1 = 71.6\%$, only 28.4% transferred"])),
]

two_d = [
    P("c2-p1", r"Fig. 5.10 shows $m_1$ striking $m_2$ at rest, after which they fly off at angles $\theta_1$ and $\theta_2$. Momentum is a "
               r"vector, so it is conserved along $x$, $y$ and $z$. The final velocities and the initial one lie in one plane; call it "
               r"the $x$–$y$ plane (the $z$-components then give nothing new).", c=["collision-2d"]),
    F("fig-2d", "collision_2d", {"m1": 1, "m2": 1, "v1i": 4, "theta1": 53},
      r"An oblique elastic collision with $m_2$ at rest (Fig. 5.10). With equal masses, $\theta_1 + \theta_2$ stays $90^\circ$ whatever $\theta_1$.",
      c=["collision-2d"]),
    FX("c2-fx1", "Momentum along x and y", r"m_1v_{1i} = m_1v_{1f}\cos\theta_1 + m_2v_{2f}\cos\theta_2,\qquad 0 = m_1v_{1f}\sin\theta_1 - m_2v_{2f}\sin\theta_2",
       quick=r"$x$: $m_1v_{1i} = m_1v_{1f}\cos\theta_1 + m_2v_{2f}\cos\theta_2$; $y$: $0 = m_1v_{1f}\sin\theta_1 - m_2v_{2f}\sin\theta_2$.",
       note="Before the collision there is no y-momentum, so the two y-components after must cancel.", c=["collision-2d"]),
    P("c2-p2", r"Read the figure: {{fig-2d.m1-after|$m_1$ goes up}} at {{fig-2d.angle-1|$\theta_1$}} and {{fig-2d.m2-after|$m_2$ goes down}} "
               r"at {{fig-2d.angle-2|$\theta_2$}}, so their $y$-momenta cancel.", c=["collision-2d"]),
    L("c2-l1", [
        r"Known usually: $m_1$, $m_2$, $v_{1i}$. Unknown: $v_{1f}$, $v_{2f}$, $\theta_1$, $\theta_2$ (**four**).",
        "Momentum gives **two** equations; an elastic collision adds a **third** (kinetic energy).",
        r"Still one short: one quantity, say $\theta_1$, must be **measured** (for example with a detector moved round from $x$ to $y$).",
    ], title="Counting unknowns", quick="4 unknowns, 3 equations (elastic): measure one angle.", c=["unknowns-2d"]),
    EX("c2-ex1", r"**Example 5.12** In billiards, the cue ball ($m_1$) strikes the target ball ($m_2 = m_1$) at rest. The player wants to "
                 r"sink the target in a pocket at $\theta_2 = 37^\circ$. Assuming an elastic collision (no friction or rotation), find $\theta_1$.", [
        r"Momentum with equal masses: $\mathbf{v}_{1i} = \mathbf{v}_{1f} + \mathbf{v}_{2f}$.",
        r"Square both sides: $v_{1i}^2 = v_{1f}^2 + v_{2f}^2 + 2v_{1f}v_{2f}\cos(\theta_1 + 37^\circ)$.",
        r"Kinetic energy with equal masses: $v_{1i}^2 = v_{1f}^2 + v_{2f}^2$.",
        r"Compare: $\cos(\theta_1 + 37^\circ) = 0$, so $\theta_1 + 37^\circ = 90^\circ$ and $\theta_1 = 53^\circ$.",
        "**Result:** in a glancing elastic collision of equal masses, one at rest, they move off **at right angles** to each other.",
    ], c=["equal-masses-90"]),
    TRAP("c2-tr1", r"The $90^\circ$ rule needs **all three**: equal masses, the target at rest, and an elastic collision. Change any one "
                   r"(try the masses in the figure) and the angle between them is no longer $90^\circ$.", quick="90° only for equal masses, one at rest, elastic.",
         c=["equal-masses-90"]),
    CHK("c2-chk", [
        ("Two equal masses collide elastically, one initially at rest, and fly off at angles. The angle between their final velocities is:", ["0°", "45°", "90°", "180°"], 2,
         r"Example 5.12: $\cos(\theta_1 + \theta_2) = 0$, so $\theta_1 + \theta_2 = 90^\circ$."),
        (r"In a two-dimensional collision with $m_2$ at rest, the $y$-momentum after the collision:", [r"equals $m_1v_{1i}$", "is zero in total",
                                                                                                   r"equals $m_2v_{2f}$", "cannot be found"], 1,
         r"There was no $y$-momentum before, so the $y$-components after cancel."),
    ]),
]

scattering = [
    P("cs-p1", r"In everyday collisions bodies **touch**. The matter is simplest for smooth spheres that interact only on contact, as in "
               r"marbles, carrom and billiards.", c=["contact-collision"]),
    D("cs-d1", "Scattering", r"A 'collision' in which the bodies **never touch**: they interact through forces acting **at a distance**. "
      r"A comet approaching the sun from far away, or an alpha particle approaching a nucleus and going off in another direction, are "
      r"examples.", quick="Scattering: collision through action at a distance (comet and sun, alpha particle and nucleus).", c=["scattering-def"]),
    L("cs-l1", ["the initial velocities", "the type of interaction between them", "their masses", "their shapes and sizes"],
      title="The directions in which the particles go away depend on", quick="Outcome depends on initial velocities, interaction, masses, shapes and sizes.",
      c=["scattering-depends"]),
    TRAP("cs-tr1", "A collision does not require contact: in scattering the momentum is still exchanged, through a force that acts across a distance.",
         quick="No contact needed: scattering is a collision too.", c=["scattering-def"]),
    CHK("cs-chk", [
        ("Which is an example of scattering?", ["two billiard balls hitting", "an alpha particle deflected by a nucleus", "a car hitting a wall", "marbles colliding"], 1,
         "The alpha particle and nucleus interact at a distance without touching."),
        ("In scattering, the bodies interact:", ["only on contact", "through forces acting at a distance", "only through friction", "not at all"], 1,
         "There is no contact; the force acts across the distance."),
    ]),
]

coll_concepts = {
    "collision-setup": con("ci-p1", "The idealised collision", "m₁ at v₁ᵢ strikes m₂ at rest."),
    "collision-conserved": con("ci-l1", "What is conserved", "Momentum always; kinetic energy only if elastic."),
    "momentum-conserved": con("ce-der", "Momentum in collisions", "Δp₁ + Δp₂ = 0 by Newton's third law."),
    "collision-types": con("ce-t1", "Types of collision", "Elastic, inelastic, completely inelastic."),
    "inelastic-1d": con("c1-der1", "Completely inelastic (1D)", "v_f = m₁v₁ᵢ/(m₁ + m₂); kinetic energy lost."),
    "elastic-1d": con("c1-der2", "Elastic (1D)", "v₁f = (m₁ − m₂)v₁ᵢ/(m₁ + m₂); v₂f = 2m₁v₁ᵢ/(m₁ + m₂)."),
    "elastic-cases": con("c1-t1", "Special cases", "Equal masses exchange velocities; m₂ ≫ m₁: bounce back."),
    "moderator": con("c1-ex1", "Neutron moderator", "Light nuclei take most of the neutron's energy."),
    "collision-2d": con("c2-fx1", "Two-dimensional collision", "Momentum conserved along x and y."),
    "unknowns-2d": con("c2-l1", "Unknowns in 2D", "Four unknowns, three equations: measure one angle."),
    "equal-masses-90": con("c2-ex1", "Equal masses at 90°", "Elastic, equal masses, one at rest: θ₁ + θ₂ = 90°."),
    "contact-collision": con("cs-p1", "Contact collisions", "Smooth spheres interact only on contact."),
    "scattering-def": con("cs-d1", "Scattering", "Collision through action at a distance."),
    "scattering-depends": con("cs-l1", "What scattering depends on", "Initial velocities, interaction, masses, shapes, sizes."),
}

NOTE_511 = note("5.11", "e4631825-e306-42b4-a874-6c3641db62a0", "Collisions", [
    sub("collision-intro", "bdb66f89-f995-4a43-8ac3-1edf02b09fa0", "Introduction to collisions", coll_intro),
    sub("elastic-inelastic", "99b4da6c-9c31-4da5-b4b6-ae5976580dcd", "Elastic and inelastic collisions", elastic),
    sub("collisions-1d", "c9a6d802-fe55-4e1a-bdb1-c5585a41df1a", "Collisions in one dimension", one_d),
    sub("collisions-2d", "072ac24f-50bd-4b47-8f74-c873b67bf2b1", "Collisions in two dimensions", two_d),
    sub("scattering", "37b18b73-3f96-43dd-b517-dadee21adeb0", "Scattering", scattering),
], coll_concepts, [
    "Momentum is conserved in every collision; kinetic energy only in elastic ones.",
    "Elastic: K before = K after (not during); inelastic: K lost; completely inelastic: bodies stick.",
    r"Stick together: $v_f = m_1v_{1i}/(m_1 + m_2)$; loss $\tfrac{1}{2}\dfrac{m_1m_2}{m_1 + m_2}v_{1i}^2$.",
    r"Elastic 1D: $v_{1f} = \dfrac{m_1 - m_2}{m_1 + m_2}v_{1i}$, $v_{2f} = \dfrac{2m_1}{m_1 + m_2}v_{1i}$; equal masses exchange velocities.",
    r"Moderator: deuterium takes $8/9$ of a neutron's energy, carbon 28.4%.",
    r"2D: momentum along $x$ and $y$; equal masses, elastic, one at rest: $\theta_1 + \theta_2 = 90^\circ$.",
    "Scattering: collision through action at a distance (comet and sun, alpha particle and nucleus).",
])
