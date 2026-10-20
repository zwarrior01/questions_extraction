"""Verified data block for Video A. Every number shown on screen comes from DATA.

Run `python data_a.py` to print and self-check.
"""
from fractions import Fraction as F
import sympy as sp

x = sp.symbols("x")

# ---- Concept example: x^2 + 6x = 16, solved by completing the square ----
P, RHS = 6, 16
half = sp.Rational(P, 2)                      # strip width
corner = half**2                              # missing corner area
total = RHS + corner                          # area of completed square
side = sp.sqrt(total)                         # side of completed square
ex_root = side - half                         # positive root
ex_roots = sorted(sp.solve(x**2 + P * x - RHS, x))
assert ex_root in ex_roots and side.is_integer

# ---- Word problem: two taps ----
# Together: 9 3/8 h. Larger tap takes 10 h less than smaller.
T_tog = sp.Rational(75, 8)                    # 9 3/8
DIFF = 10
eq = sp.Eq(1 / x + 1 / (x - DIFF), 1 / T_tog)
# clear denominators: 75*(2x-10) = 8*x*(x-10)  ->  8x^2 - 230x + 750 = 0  -> /2
lhs_cleared = sp.expand(T_tog.p * ((x - DIFF) + x))        # 75(2x-10)
rhs_cleared = sp.expand(T_tog.q * x * (x - DIFF))          # 8x(x-10)
poly_raw = sp.Poly(rhs_cleared - lhs_cleared, x)           # 8x^2-230x+750
g = sp.gcd_list(poly_raw.all_coeffs())
poly = sp.Poly(poly_raw.as_expr() / g, x)
a, b, c = [int(k) for k in poly.all_coeffs()]
disc = b * b - 4 * a * c
sqrt_disc = sp.sqrt(disc)
r1 = sp.Rational(-b + sqrt_disc, 2 * a)
r2 = sp.Rational(-b - sqrt_disc, 2 * a)
roots = sorted(sp.solve(eq, x))
assert sorted([r1, r2]) == roots
small_tap = r1                                # valid root
large_tap = r1 - DIFF
rejected = r2
assert rejected - DIFF < 0 and large_tap > 0
# check: combined rate
assert sp.Rational(1, small_tap) + sp.Rational(1, large_tap) == 1 / T_tog

# completing the square on the problem (link back to the picture)
h = sp.Rational(-b, 2 * a)                     # x - h  (h = 115/8)
k2 = sp.Rational(disc, 4 * a * a)              # (85/8)^2 = 7225/64
k = sp.sqrt(k2)

def tex_frac(r):
    r = sp.Rational(r)
    return str(r.p) if r.q == 1 else rf"\tfrac{{{r.p}}}{{{r.q}}}"

DATA = dict(
    P=P, RHS=RHS, half=int(half), corner=int(corner), total=int(total),
    side=int(side), ex_root=int(ex_root), ex_other=int(ex_roots[0]),
    T_tog_tex=rf"{T_tog.p // T_tog.q}\tfrac{{{T_tog.p % T_tog.q}}}{{{T_tog.q}}}",
    T_tog_float=float(T_tog), T_tog_frac=(T_tog.p, T_tog.q), DIFF=DIFF,
    lhs_cleared=str(lhs_cleared), rhs_cleared=str(rhs_cleared),
    raw=[int(k) for k in poly_raw.all_coeffs()], g=int(g),
    a=a, b=b, c=c, disc=disc, b2=b * b, fourac=4 * a * c, sqrt_disc=int(sqrt_disc),
    num_plus=int(-b + sqrt_disc), num_minus=int(-b - sqrt_disc), two_a=2 * a,
    r1=int(r1), r2=float(r2), r2_frac=(r2.p, r2.q),
    small=int(small_tap), large=int(large_tap), rej_minus_diff=float(rejected - DIFF),
    h=(h.p, h.q), k=(int(k.p), int(k.q)), k2=(k2.p, k2.q),
    rate_small=(1, int(small_tap)), rate_large=(1, int(large_tap)),
    # cleared-denominator lines: 75(2x-10) = 8x(x-10)  ->  150x - 750 = 8x^2 - 80x
    lhs_x=int(sp.Poly(lhs_cleared, x).coeff_monomial(x)),
    lhs_0=int(-sp.Poly(lhs_cleared, x).coeff_monomial(1)),
    rhs_x2=int(sp.Poly(rhs_cleared, x).coeff_monomial(x**2)),
    rhs_x=int(-sp.Poly(rhs_cleared, x).coeff_monomial(x)),
    rate_tog=(T_tog.q, T_tog.p),               # 1 / (75/8) = 8/75
    # check line: 1/25 + 1/15 = 3/75 + 5/75 = 8/75
    chk_l=int(T_tog.p / small_tap * 1) if (T_tog.p % small_tap == 0) else None,
    chk_r=int(T_tog.p / large_tap) if (T_tog.p % large_tap == 0) else None,
)
assert DATA["chk_l"] + DATA["chk_r"] == T_tog.q

if __name__ == "__main__":
    for key, val in DATA.items():
        print(f"{key:16s} {val}")
