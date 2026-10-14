"""Throwaway probe: what v3 kb.py dimension algebra can do for UM-01, UM-17, UM-19, UM-20 and sigfig for UM-06."""
import sys
from decimal import Decimal
import pathlib; V3_=pathlib.Path(__file__).resolve().parents[5] / "v3"; sys.path.insert(0, str(V3_))
sys.path.insert(0, str(V3_ / "models"))
import kb
import sigfig
q = kb.qdim
# UM-17: express quantities in a nonstandard basis (force F, speed v, time T) and reject a singular basis
print("UM-17 energy in (force, speed, time):", kb.solve_exponents(q("energy"), [q("force"), q("speed"), q("time")]))
print("UM-17 mass in (force, speed, time):", kb.solve_exponents(q("mass"), [q("force"), q("speed"), q("time")]))
print("UM-17 singular basis (force, mass, acceleration):", kb.solve_exponents(q("energy"), [q("force"), q("mass"), q("acceleration")]))
print("UM-17 (G, Planck, c) -> length (Planck length):", kb.solve_exponents(q("length"), [q("gravitational constant"), q("Planck constant"), kb.qdim("speed")]))
# UM-20: cross-domain constants present?
for name in ["permittivity of free space", "permeability of free space", "Boltzmann constant", "charge", "resistance", "capacitance", "magnetic field", "electric field"]:
    print("UM-20 quantity in kb.Q:", name, name in kb.Q)
# UM-01 base vs derived: computable as 'dimension vector has exactly one nonzero base with exponent 1 AND is an SI base quantity'
base = [n for n, v in kb.Q.items() if sum(1 for x in v[1] if x != 0) == 1 and max(abs(x) for x in v[1]) == 1]
print("UM-01 single-base-dimension quantities in kb (not the same as SI base quantities):", base)
# UM-06: tie handling
print("sigfig functions:", [f for f in dir(sigfig) if not f.startswith('_')])
print("round_sf(2.45, 2) [model default]:", sigfig.round_sf(Decimal("2.45"), 2), " is_tie:", sigfig.is_tie(Decimal("2.45"), -1) if 'is_tie' in dir(sigfig) else None)
from decimal import ROUND_HALF_UP
print("half-up 2.45 -> ", Decimal("2.45").quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
