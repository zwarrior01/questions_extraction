# 05 · Elastic moduli

**Goal and question map.** Teach students to choose what is held equal before selecting a formula. Build the main page around a marked wire, a sheared block and a compressed sample. Use short follow-on problems for the less familiar bank questions.

| Student task | Bank items |
|---|---|
| Compare materials, infer tension, stiffness, extension or measurement error | B002–006, 009, 032, 038–048, 054, 056, 064, 066, 110 · S006–012, 018, 026 |
| Combine rods, weights and thermal constraints | B049–053, 055 · S013–017, 019 |
| Infer shear, twist, bulk response or gas-process stiffness | B010–012, 021–029, 068–069, 071–075, 080–081, 088–096 · S028, 030–032, 035–036 |
| Use lateral strain and isotropic identities | B013–020, 076–079, 082–087 · S033–034 |
| Track stored energy, motion and heating | B030–031, 097–104 · S037–042 |

## Teaching order and pictures

1. **Mark a wire.** Overlay original and stretched outlines with $L,A,d,F,x$. Build $x=FL/(YA)$. Draw straight rays from zero on $F$ (N) versus $x$ (m) axes for equal $Y,L$ and different areas. Ask which wire is thinnest (shallowest ray). Shade a triangle for work from zero and a trapezoid for added work. On stress–strain axes the rays coincide and the area gives energy per initial volume.
2. **Change the supports.** Draw a hanging pair with a weight at the joint, then a level bar on parallel wires under symmetric loading. Label the load below each cut and the displacement of each attachment. For heated rods between rigid walls, ghost the freely expanded lengths. Ask what displacement the walls prevent.
3. **Change the deformation.** Pair the fixed-base shear block with a clamped shaft. Draw a surface line before and after twisting, labelling end rotation $\phi$, arc $r\phi$ and length $L$. Show inward pressure arrows on a sample labelled $V_0,V$. Return to the wire and mark contraction in both transverse directions.
4. **Change the gas process.** Plot absolute $p$ vertically against $V$ horizontally. Draw decreasing, convex isothermal and reversible adiabatic curves through one state. Draw tangents there. The adiabat is steeper and lies higher on compression.

## Doubts and exam moves

- “Rubber stretches farther. Is its $Y$ bigger?” Compare at equal stress, then equal strain. At room temperature put steel near 200 GPa and aluminium near 70 GPa. Cutting changes $YA/L$. Heating usually lowers a metal’s effective bond stiffness as mean spacing increases in an asymmetric potential. Impurities and annealing can change properties. Hardness alone cannot predict the direction. A weakened spring balance extends farther, overreads its old scale and needs wider mark spacing.
- “Can I always use $mg$ for tension?” Resolve a midpoint load using $2T\sin\theta=mg$ ($\theta$ from horizontal). At the bottom of a vertical circle use $T=mg+mv^2/L$ to first order. In a uniform hanging wire with end mass use mean tension $mg+\rho ALg/2$. For two load readings use $Y=L\,\Delta F/(A\,\Delta x)$. Read a vernier from main scale plus coinciding division times least count. For worst-case fractional error add contributions from $L,\Delta F,d,\Delta x$, counting $d$ twice and adding both absolute reading errors in $\Delta x$.
- “Joined wires always carry equal forces?” Cut at the joint. In series add $F_iL_i/(Y_iA_i)$. On a level bar add $F_i=k_ix$ at common $x$. For equal tensions match $YA/L$. With rigid walls, free thermal growth equals elastic shortening. This gives compressive force $\sum_i\alpha_i L_i\Delta T_i/\sum_i[L_i/(Y_iA_i)]$, or $YA\alpha\Delta T$ for one rod.
- “Is the shear strain the angle I turned the end?” Follow the outer surface mark to get $r\phi/L$. For circular shafts use torque $T=C\phi$, $C=GJ/L$, $J=\pi(R^4-a^4)/2$ (solid if $a=0$). At a junction with remote ends fixed add stiffnesses. Compare failure torques with $T_{\max}=\tau_{\lim}J/R$ and equal metal areas for equal mass, length and material. A close-coiled spring’s wire mainly twists. A liquid supports pressure but has zero static shear modulus.
- “Is a larger $K$ easier to compress?” Rank by $\kappa=1/K$ in Pa⁻¹. Incompressibility means $K\to\infty$, $\kappa\to0$. For small compression $f=-\Delta V/V_0=\Delta p/K$. Conserve mass for $\rho_f=\rho_0/(1-f)$ and use $\Delta p=\rho_{\rm fluid}gh$ at depth. For an ideal gas, differentiate $pV^n=\mathrm{constant}$ for $K=-V\,dp/dV=np$. Set $n=1$ for an isotherm and $n=\gamma=C_p/C_v$ for a reversible adiabat. A rigid diatomic ideal gas gives $K_s/K_T=\gamma=7/5$ at equal pressure. For finite isothermal changes use $p_iV_i=p_fV_f$.
- “The diameter decrease is already positive. Another minus?” Use $\nu=-\epsilon_t/\epsilon_L$ for signed strains, magnitudes directly for ordinary contraction under tension. Expand $V\propto d^2L$ to obtain $\Delta V/V\simeq(1-2\nu)\epsilon_L$. For isotropic linear solids start from $Y=2G(1+\nu)=3K(1-2\nu)$. Eliminate $\nu$ for $Y=9KG/(3K+G)$ or solve for $\nu=(3K-2G)/[2(3K+G)]$. Finite positive $K,G$ require $-1<\nu<1/2$, hence $0<Y/G<3$. Negative $\nu$ gives $Y<2G$.

## Worked sequence

1. **Reuse one experiment.** A wire has $L=0.80$ m, $A=0.50$ mm², $Y=100$ GPa. Under a gradually applied 25 N obtain **0.40 mm**, stored energy $Fx/2=$ **5.0 mJ** and density $u=\sigma^2/(2Y)=Y\epsilon^2/2=$ **12.5 kJ/m³**. For the same force and material $u\propto d^{-4}$. For motion use $U=mv^2/2$ on a smooth horizontal track. For complete conversion to heat use $\Delta T=u/(\rho c)$.
2. **Change the support.** Use that wire above a second wire of the same material, length 0.40 m and area 1.0 mm². Hang 15 N at the joint and 10 N at the bottom. Upper and lower extensions are **0.40 and 0.040 mm**. The bottom moves **0.44 mm**.
3. **Use the same data twice.** If $G=40$ GPa for the isotropic wire in example 1, infer **$\nu=0.25$**, then **$K\approx66.7$ GPa**. At its 25 N load the predicted fractional volume increase is **0.00025**. For an independent gas comparison, start at 150 kPa and 0.90 L. The initial isothermal and diatomic adiabatic moduli are **150 and 210 kPa**. Slow isothermal compression to 0.60 L gives **225 kPa** final pressure.
4. **JEE energy accounting.** A 0.10 kg mass falls from rest through 0.075 m of slack before a light cord of stiffness 100 N/m stretches. With $g=10$ m/s² solve $mg(h+x)=kx^2/2$ for **$x=0.050$ m**. Compare the full gravitational drop to the length over which the cord does work.
5. **Transfer the energy graph to twist.** Join two solid shafts of radius 2.0 mm and $G=50$ GPa, lengths 0.40 and 0.80 m, with remote ends fixed. Apply $0.030\pi$ N m at the joint. Their combined stiffness is **$1.5\pi$ N m/rad**, joint rotation **0.020 rad**, energy $T\phi/2\approx$ **0.942 mJ**. Transfer the trapezoid rule to $T$ versus $\phi$. Added work is $C(\phi_f^2-\phi_i^2)/2$, as for a wire with $k,x$.

**Exit check.** (i) Same material and volume, double the length, same extension. Required force? **One-quarter** ($A=V/L$). (ii) Gauge difference 0.40 mm, each reading uncertain by 0.002 mm. Worst-case fractional extension error? **1%.** (iii) Which modulus equals tangential stress divided by small shear strain? **$G$.** (iv) At $\nu=0$, what is $Y/G$? **2.** (v) A linear wire goes from extension $x$ to $2x$. Added energy in units of the initial stored energy? **3.**

**Keep short.** Keep one visible route through stretch, shear, compression, lateral strain and work. Put gas paths, torsion, uncertainty and thermal constraints beside the corresponding examples as JEE extensions. Omit tensor elasticity, shell theory and full torsion or thermodynamics derivations.
