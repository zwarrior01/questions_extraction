"""Subject knowledge for the v3 Units-and-Measurements item models: dimension algebra, a quantity library and a library
of physically real power-law relations. Written independently of any question source.

Every quantity carries its correct dimensions and the wrong dimensions students commonly give it. A wrong dimension is
a *computable misconception*: an item model re-solves the problem with it to obtain a distractor and its feedback.
Every relation is checked by `validate()` (unique exponents that match the stated law), so a typo in the library
cannot silently produce a wrong key.
"""
from fractions import Fraction as F

BASE = ("M", "L", "T", "K", "I", "N")


def dim(**k):
    return tuple(F(k.get(b, 0)) for b in BASE)


def dadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def dscale(a, n):
    return tuple(x * F(n) for x in a)


ZERO = dim()


def dim_tex(d):
    """[M^a L^b T^c]: zero powers omitted, [M^0 L^0 T^0] for a dimensionless result."""
    parts = []
    for b, e in zip(BASE, d):
        if e == 0:
            continue
        parts.append(b if e == 1 else f"{b}^{{{fmt_frac(e)}}}")
    return "[" + (" ".join(parts) if parts else "M^{0} L^{0} T^{0}") + "]"


def fmt_frac(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


# name: (symbol tex, dims, SI unit tex, familiarity, [(wrong dims, what the student did)])
# familiarity: 1 = met in every chapter (speed, force, energy), 2 = defined in Class 11 but less familiar.
Q = {
    "length": ("l", dim(L=1), r"\text{m}", 1, []),
    "radius": ("r", dim(L=1), r"\text{m}", 1, []),
    "diameter": ("D", dim(L=1), r"\text{m}", 1, []),
    "wavelength": (r"\lambda", dim(L=1), r"\text{m}", 1, []),
    "depth": ("h", dim(L=1), r"\text{m}", 1, []),
    "height": ("h", dim(L=1), r"\text{m}", 1, []),
    "mass": ("m", dim(M=1), r"\text{kg}", 1, []),
    "mass of the planet": ("M", dim(M=1), r"\text{kg}", 1, []),
    "time": ("t", dim(T=1), r"\text{s}", 1, []),
    "area": ("A", dim(L=2), r"\text{m}^2", 1, []),
    "volume": ("V", dim(L=3), r"\text{m}^3", 1, []),
    "speed": ("v", dim(L=1, T=-1), r"\text{m s}^{-1}", 1, []),
    "acceleration": ("a", dim(L=1, T=-2), r"\text{m s}^{-2}", 1, [(dim(L=1, T=-1), "used the dimensions of speed")]),
    "acceleration due to gravity": ("g", dim(L=1, T=-2), r"\text{m s}^{-2}", 1, [(dim(L=1, T=-1), "used the dimensions of speed for g")]),
    "force": ("F", dim(M=1, L=1, T=-2), r"\text{N}", 1, [(dim(M=1, L=1, T=-1), "used the dimensions of momentum for force")]),
    "tension": ("T", dim(M=1, L=1, T=-2), r"\text{N}", 1, [(dim(M=1, L=1, T=-1), "used the dimensions of momentum for tension")]),
    "momentum": ("p", dim(M=1, L=1, T=-1), r"\text{kg m s}^{-1}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for momentum")]),
    "impulse": ("J", dim(M=1, L=1, T=-1), r"\text{N s}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for impulse")]),
    "energy": ("E", dim(M=1, L=2, T=-2), r"\text{J}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for energy")]),
    "work": ("W", dim(M=1, L=2, T=-2), r"\text{J}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for work")]),
    "power": ("P", dim(M=1, L=2, T=-3), r"\text{W}", 1, [(dim(M=1, L=2, T=-2), "used the dimensions of energy for power (forgot 'per unit time')")]),
    "pressure": ("p", dim(M=1, L=-1, T=-2), r"\text{Pa}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for pressure (forgot 'per unit area')")]),
    "density": (r"\rho", dim(M=1, L=-3), r"\text{kg m}^{-3}", 1, [(dim(M=1, L=3), "multiplied mass by volume instead of dividing")]),
    "frequency": ("f", dim(T=-1), r"\text{Hz}", 1, [(dim(T=1), "used the dimensions of time period for frequency")]),
    "angular velocity": (r"\omega", dim(T=-1), r"\text{rad s}^{-1}", 1, [(dim(L=1, T=-1), "used the dimensions of linear speed for angular velocity")]),
    "torque": (r"\tau", dim(M=1, L=2, T=-2), r"\text{N m}", 1, [(dim(M=1, L=1, T=-2), "used the dimensions of force for torque")]),
    "angular momentum": ("L", dim(M=1, L=2, T=-1), r"\text{kg m}^2\text{ s}^{-1}", 2, [(dim(M=1, L=1, T=-1), "used the dimensions of linear momentum")]),
    "moment of inertia": ("I", dim(M=1, L=2), r"\text{kg m}^2", 2, [(dim(M=1), "used the dimensions of mass")]),
    "linear mass density": (r"\mu", dim(M=1, L=-1), r"\text{kg m}^{-1}", 2, [(dim(M=1, L=-3), "used the dimensions of (volume) density"), (dim(M=1, L=1), "multiplied mass by length instead of dividing")]),
    "areal mass density": (r"\sigma_A", dim(M=1, L=-2), r"\text{kg m}^{-2}", 2, [(dim(M=1, L=-3), "used the dimensions of (volume) density")]),
    "surface tension": (r"\sigma", dim(M=1, T=-2), r"\text{N m}^{-1}", 2, [(dim(M=1, L=1, T=-2), "used the dimensions of force for surface tension (forgot 'per unit length')"), (dim(M=1, L=2, T=-2), "used the dimensions of energy for surface tension")]),
    "spring constant": ("k", dim(M=1, T=-2), r"\text{N m}^{-1}", 2, [(dim(M=1, L=1, T=-2), "used the dimensions of force for the spring constant (forgot 'per unit extension')")]),
    "coefficient of viscosity": (r"\eta", dim(M=1, L=-1, T=-1), r"\text{Pa s}", 2, [(dim(M=1, L=-1, T=-2), "used the dimensions of pressure for viscosity (forgot the time factor)"), (dim(M=1, L=1, T=-1), "used the dimensions of momentum for viscosity")]),
    "Young's modulus": ("Y", dim(M=1, L=-1, T=-2), r"\text{Pa}", 2, [(dim(M=1, L=1, T=-2), "used the dimensions of force for Young's modulus")]),
    "energy density": ("u", dim(M=1, L=-1, T=-2), r"\text{J m}^{-3}", 2, [(dim(M=1, L=2, T=-2), "used the dimensions of energy (forgot 'per unit volume')")]),
    "pressure gradient": (r"\Delta p/l", dim(M=1, L=-2, T=-2), r"\text{Pa m}^{-1}", 2, [(dim(M=1, L=-1, T=-2), "used the dimensions of pressure (forgot 'per unit length')")]),
    "weight per unit volume": ("w", dim(M=1, L=-2, T=-2), r"\text{N m}^{-3}", 2, [(dim(M=1, L=-3), "used the dimensions of density for weight per unit volume")]),
    "gravitational constant": ("G", dim(M=-1, L=3, T=-2), r"\text{N m}^2\text{ kg}^{-2}", 2, [(dim(L=3, T=-2), "dropped one mass when deriving the dimensions of G from F = Gm_1m_2/r^2"), (dim(M=1, L=3, T=-2), "put the masses in the numerator when deriving the dimensions of G")]),
    "Planck constant": ("h", dim(M=1, L=2, T=-1), r"\text{J s}", 2, [(dim(M=1, L=2, T=-3), "multiplied energy by frequency instead of dividing")]),
    "velocity gradient": ("dv/dx", dim(T=-1), r"\text{s}^{-1}", 2, [(dim(L=1, T=-2), "used the dimensions of acceleration for a velocity gradient")]),
    "specific heat capacity": ("c", dim(L=2, T=-2, K=-1), r"\text{J kg}^{-1}\text{K}^{-1}", 2, [(dim(L=2, T=-2), "dropped the temperature dimension")]),
    "specific latent heat": ("L", dim(L=2, T=-2), r"\text{J kg}^{-1}", 2, [(dim(M=1, L=2, T=-2), "used the dimensions of energy (forgot 'per unit mass')")]),
    "gravitational potential": ("V_g", dim(L=2, T=-2), r"\text{J kg}^{-1}", 2, [(dim(M=1, L=2, T=-2), "used the dimensions of potential energy")]),
    "stress": ("S", dim(M=1, L=-1, T=-2), r"\text{Pa}", 2, [(dim(M=1, L=1, T=-2), "used the dimensions of force for stress")]),
    "strain": ("e", ZERO, "", 2, [(dim(L=1), "treated strain as a length")]),
    "angle": (r"\theta", ZERO, r"\text{rad}", 1, [(dim(L=1), "treated angle as a length")]),
}


def qdim(name):
    return Q[name][1]


def qsym(name):
    return Q[name][0]


# ------------------------------------------------------------------ exponent systems
def solve_exponents(target_dims, factor_dims):
    """Solve sum_i x_i * factor_dims[i] = target_dims exactly. Returns (status, tuple|None, block_sizes).

    block_sizes describes how coupled the system is: after peeling off equations that contain a single unsolved
    unknown, the remaining unknowns must be solved simultaneously. [1,1,1] = triangular; [3] = fully coupled.
    """
    n = len(factor_dims)
    rows = [[factor_dims[j][i] for j in range(n)] + [target_dims[i]] for i in range(len(BASE))]
    rows = [r for r in rows if any(x != 0 for x in r)]
    # Gauss-Jordan on a copy
    A = [list(r) for r in rows]
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in A):
        return "inconsistent", None, None
    if len(piv) < n:
        return "underdetermined", None, None
    sol = [F(0)] * n
    for i, c in enumerate(piv):
        sol[c] = A[i][-1]
    # coupling: peel equations with exactly one unsolved unknown
    solved, blocks, eqs = set(), [], [[j for j in range(n) if row[j] != 0] for row in rows]
    while len(solved) < n:
        single = [e for e in eqs if len(set(e) - solved) == 1]
        if single:
            solved |= set(single[0])
            blocks.append(1)
            continue
        rest = n - len(solved)
        blocks.append(rest)
        break
    return "unique", tuple(sol), blocks


# Physically real dependences (law named so a reviewer can check it). exps are the textbook exponents.
RELATIONS = [
    {"id": "string_wave_speed", "target": "speed", "factors": ["tension", "linear mass density"], "exps": ("1/2", "-1/2"),
     "law": "speed of a transverse wave on a stretched string", "context": "a wave travelling along a stretched string or wire"},
    {"id": "string_frequency", "target": "frequency", "factors": ["length", "tension", "linear mass density"], "exps": ("-1", "1/2", "-1/2"),
     "law": "fundamental frequency of a stretched string", "context": "a string instrument or a sonometer wire"},
    {"id": "gas_sound_speed", "target": "speed", "factors": ["pressure", "density"], "exps": ("1/2", "-1/2"),
     "law": "speed of sound in a gas (Newton)", "context": "sound travelling through a gas"},
    {"id": "rod_sound_speed", "target": "speed", "factors": ["Young's modulus", "density"], "exps": ("1/2", "-1/2"),
     "law": "speed of longitudinal waves in a thin rod", "context": "a sound pulse travelling along a metal rail or rod"},
    {"id": "stokes_drag", "target": "force", "factors": ["coefficient of viscosity", "radius", "speed"], "exps": ("1", "1", "1"),
     "law": "viscous drag on a small sphere (Stokes)", "context": "a small sphere moving slowly through a viscous liquid"},
    {"id": "drop_oscillation", "target": "frequency", "factors": ["surface tension", "density", "radius"], "exps": ("1/2", "-1/2", "-3/2"),
     "law": "oscillation frequency of a liquid drop (Rayleigh)", "context": "a small liquid drop wobbling in free fall"},
    {"id": "capillary_wave_speed", "target": "speed", "factors": ["surface tension", "density", "wavelength"], "exps": ("1/2", "-1/2", "-1/2"),
     "law": "speed of short capillary ripples", "context": "very short ripples on the surface of a liquid"},
    {"id": "deep_water_wave", "target": "speed", "factors": ["acceleration due to gravity", "wavelength", "density"], "exps": ("1/2", "1/2", "0"),
     "law": "speed of long gravity waves on deep water", "context": "long ocean swells on deep water"},
    {"id": "shallow_water_wave", "target": "speed", "factors": ["acceleration due to gravity", "depth", "density"], "exps": ("1/2", "1/2", "0"),
     "law": "speed of waves in shallow water", "context": "a long wave moving over shallow water"},
    {"id": "orbital_speed", "target": "speed", "factors": ["gravitational constant", "mass of the planet", "radius"], "exps": ("1/2", "1/2", "-1/2"),
     "law": "speed of a satellite in a circular orbit", "context": "a satellite in a circular orbit around a planet"},
    {"id": "orbital_period", "target": "time", "factors": ["gravitational constant", "mass of the planet", "radius"], "exps": ("-1/2", "-1/2", "3/2"),
     "law": "period of a circular orbit (Kepler's third law)", "context": "a moon going round a planet in a circular orbit"},
    {"id": "impeller_power", "target": "power", "factors": ["density", "angular velocity", "diameter"], "exps": ("1", "3", "5"),
     "law": "power drawn by a fan or impeller (affinity law)", "context": "a fan or a pump impeller spinning in a fluid"},
    {"id": "quadratic_drag", "target": "force", "factors": ["density", "speed", "area"], "exps": ("1", "2", "1"),
     "law": "air drag at high speed", "context": "a cyclist or a car moving fast through air"},
    {"id": "wind_power", "target": "power", "factors": ["density", "speed", "area"], "exps": ("1", "3", "1"),
     "law": "power carried by wind through an area", "context": "wind passing through the blades of a wind turbine"},
    {"id": "poiseuille", "target": "volume flow rate", "factors": ["pressure gradient", "radius", "coefficient of viscosity"], "exps": ("1", "4", "-1"),
     "law": "steady flow through a narrow tube (Poiseuille)", "context": "liquid flowing slowly through a narrow tube"},
    {"id": "blast_radius", "target": "radius", "factors": ["energy", "density", "time"], "exps": ("1/5", "-1/5", "2/5"),
     "law": "radius of a strong blast wave (Taylor)", "context": "the expanding fireball of a large explosion"},
    {"id": "spring_frequency", "target": "frequency", "factors": ["mass", "spring constant"], "exps": ("-1/2", "1/2"),
     "law": "frequency of a mass on a spring", "context": "a mass oscillating on a spring"},
    {"id": "terminal_speed", "target": "speed", "factors": ["radius", "weight per unit volume", "coefficient of viscosity"], "exps": ("2", "1", "-1"),
     "law": "terminal speed of a small sphere in a viscous liquid", "context": "a small ball bearing sinking through glycerine"},
    {"id": "membrane_frequency", "target": "frequency", "factors": ["tension per unit length of the membrane", "areal mass density", "radius"], "exps": ("1/2", "-1/2", "-1"),
     "law": "frequency of a stretched circular membrane", "context": "a drum skin stretched over a circular frame"},
    {"id": "free_fall_speed", "target": "speed", "factors": ["acceleration due to gravity", "height", "mass"], "exps": ("1/2", "1/2", "0"),
     "law": "speed after falling freely from rest", "context": "a stone dropped from a height"},
    {"id": "kinetic_pressure", "target": "pressure", "factors": ["density", "speed"], "exps": ("1", "2"),
     "law": "pressure of a gas from molecular motion (kinetic theory)", "context": "molecules of a gas striking the walls of a container"},
    {"id": "photon_energy", "target": "energy", "factors": ["Planck constant", "frequency"], "exps": ("1", "1"),
     "law": "energy of a photon", "context": "light of a single frequency"},
    {"id": "visco_capillary_time", "target": "time", "factors": ["coefficient of viscosity", "surface tension", "radius"], "exps": ("1", "-1", "1"),
     "law": "time for a viscous liquid thread of radius r to pinch off under surface tension (visco-capillary time)", "context": "a thread of honey or glycerine thinning and breaking into drops"},
    {"id": "film_flow_speed", "target": "speed", "factors": ["weight per unit volume", "depth", "coefficient of viscosity"], "exps": ("1", "2", "-1"),
     "law": "speed of a thin viscous film flowing down a slope (order of magnitude)", "context": "a thin layer of lava or syrup creeping down a slope"},
]
Q["volume flow rate"] = ("Q", dim(L=3, T=-1), r"\text{m}^3\text{ s}^{-1}", 2, [(dim(L=3), "used the dimensions of volume (forgot 'per unit time')")])
Q["tension per unit length of the membrane"] = ("T_m", dim(M=1, T=-2), r"\text{N m}^{-1}", 2, [(dim(M=1, L=1, T=-2), "used the dimensions of force (forgot 'per unit length')")])


def validate():
    """Every relation must have a unique dimensional solution equal to its textbook exponents."""
    bad = []
    for r in RELATIONS:
        st, sol, _ = solve_exponents(qdim(r["target"]), [qdim(f) for f in r["factors"]])
        want = tuple(F(e) for e in r["exps"])
        if st != "unique" or sol != want:
            bad.append((r["id"], st, sol, want))
    return bad


if __name__ == "__main__":
    print("relation problems:", validate() or "none")
    for r in RELATIONS:
        st, sol, blocks = solve_exponents(qdim(r["target"]), [qdim(f) for f in r["factors"]])
        print(f'{r["id"]:22s} {st:10s} {[fmt_frac(x) for x in sol]} blocks={blocks}')
