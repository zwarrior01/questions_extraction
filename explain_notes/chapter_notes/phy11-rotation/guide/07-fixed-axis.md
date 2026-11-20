# 07 · Fixed-axis kinematics and dynamics
*NCERT 6.10–6.11*

**Goal and question types.** Have the student choose between a motion equation, torque balance and work–energy. Target revolutions before stopping, signed angular displacement, torque graphs, pulley tension and instantaneous power.

**Teaching order.** Start with a fan switched off. Watch a mark on a blade and ask whether equal time intervals still contain equal turns. Pick a positive rotation sense. On an ω–t graph, slope gives α and signed area gives Δθ. For constant α build `ω = ω₀ + αt`, `Δθ = ω₀t + αt²/2`, and `ω² = ω₀² + 2αΔθ`. Next pull a cord around a drum on a fixed bearing. Relate the *net axial torque* to the angular acceleration, `Στ_z = I_z α`, for a rigid body with constant I about that axis. From tangential displacement obtain `dW = τ_z dθ`, `W_net = Δ(Iω²/2)` and `P = τ_z ω` for the torque whose power is wanted. Use radians.

**Doubts to voice.**

- “If ω is zero, α must be zero?” Freeze the first frame of a drum pulled from rest. Torque can already be present.
- “Any slowing fan has constant α?” Ask for a straight ω–t segment or an explicit constant braking torque at fixed I before using the constant-α equations.
- “The hanging weight pulls the drum with mg?” Isolate the descending mass and the drum in two drawings. The cord exerts tension T on the rim. The difference mg − T accelerates the mass.

**Phone pictures.** Put a triangular braking graph above a second one that extends below the time axis. Shade signed areas separately to distinguish displacement from total angle travelled. Stack the drum and falling-mass free-body diagrams. Label radius R, rim tension, downward positive displacement, matching positive rotation sense, and the no-slip link `a = Rα`.

**Worked sequence for the writer.**

1. A wheel at +12 rad/s brakes uniformly at −3 rad/s². It first stops after 4 s. Use the graph area to get +24 rad, or `12/π ≈ 3.82` turns. If the *same signed torque continues* for 2 s beyond rest, that segment contributes −6 rad. Net displacement is +18 rad and total angle travelled is 30 rad.
2. A rotor of I = 2 kg m² starts from rest. Its net axial torque rises linearly from 2 to 6 N m over its first 4 rad. Area under the torque–angle graph is `(2 + 6)×4/2 = 16 J`. This gives final ω = 4 rad/s in the positive sense and final net power `6×4 = 24 W`. Ask why a single constant α would misdescribe the motion.
3. **JEE twist.** A 3 kg mass falls from rest on a light inextensible cord wound around a uniform disc that turns on a fixed frictionless axle (4 kg, R = 0.20 m). Take g = 10 m/s² and no slip. Use `30 − T = 3a`, `TR = Iα`, and `I/R² = 2 kg`. Solve for `a = 6 m/s²`, `T = 12 N`, `α = 30 rad/s²`. After a 0.75 m fall, check where the 22.5 J of gravitational potential energy went. The mass gains 13.5 J of kinetic energy and the disc gains 9 J.

**Exam move and quick check.** Read the horizontal axis before finding an area under a torque graph. An area against time gives angular impulse. An area against angle gives work. For an ideal cord and drum, I/R² enters the falling mass equation like an additional mass.

- A rotor with I = 0.50 kg m² has net torque +3 N m. α? **+6 rad/s².**
- A brake gives −2 N m at ω = +5 rad/s. Brake power? **−10 W.**
- At constant ω a motor balances bearing friction. Net power and motor power? **Zero net power. The motor supplies positive power equal to the frictional loss rate.**

**Scope.** Keep one pulley with one moving mass. Leave out bearing design and multi-stage transmissions.
