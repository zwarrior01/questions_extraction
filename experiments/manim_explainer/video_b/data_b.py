"""Verified data block for Video B: projectile up an inclined plane.

Every number on screen comes from DATA. Run `python data_b.py` to self-check.
"""
import sympy as sp

# ---- problem ----
u, g = 20, 10                 # m/s, m/s^2
PHI = 60                      # launch angle above the horizontal (deg)
ALPHA = 30                    # incline angle (deg)
THETA = PHI - ALPHA           # launch angle measured from the incline
deg = sp.pi / 180
a, th = ALPHA * deg, THETA * deg
sin_th, cos_a = sp.sin(th), sp.cos(a)
sin_a, cos_tha = sp.sin(a), sp.cos(th + a)
assert sin_th == sp.Rational(1, 2) and cos_a == sp.sqrt(3) / 2 and cos_tha == sp.Rational(1, 2)

# ---- (a) time of flight: T = 2u sin(theta) / (g cos(alpha)) ----
T_num_1 = 2 * u                       # 2 x 20 = 40
T_num = T_num_1 * sin_th              # 40 x 1/2 = 20
T_den = g * cos_a                     # 10 x sqrt3/2 = 5 sqrt3
T = sp.nsimplify(T_num / T_den)       # 4/sqrt3
assert sp.simplify(T - 4 / sp.sqrt(3)) == 0

# ---- (b) range along the incline: R = 2u^2 sin(theta) cos(theta+alpha) / (g cos^2 alpha) ----
u2 = u ** 2                           # 400
R_n1 = 2 * u2                         # 800
R_n2 = R_n1 * sin_th                  # 400
R_num = R_n2 * cos_tha                # 200
cos2_a = cos_a ** 2                   # 3/4
R_den = g * cos2_a                    # 15/2 = 7.5
R = sp.nsimplify(R_num / R_den)       # 80/3

# cross-check R from the component equations
ux, uy = u * sp.cos(th), u * sp.sin(th)
gx, gy = g * sin_a, g * cos_a
assert sp.simplify(uy * T - gy * T ** 2 / 2) == 0                 # lands on the incline
assert sp.simplify(ux * T - gx * T ** 2 / 2 - R) == 0             # range matches formula
# cross-check in ordinary horizontal/vertical axes
xh = u * sp.cos(PHI * deg) * T
yh = u * sp.sin(PHI * deg) * T - g * T ** 2 / 2
assert sp.simplify(yh - xh * sp.tan(a)) == 0                      # landing point on slope
assert sp.simplify(sp.sqrt(xh ** 2 + yh ** 2) - R) == 0

# ---- (c) greatest distance from the incline: H = u^2 sin^2(theta) / (2 g cos(alpha)) ----
H_num = u2 * sin_th ** 2              # 400 x 1/4 = 100
H_den_1 = 2 * g                       # 20
H_den = H_den_1 * cos_a               # 10 sqrt3
H = sp.nsimplify(H_num / H_den)       # 10/sqrt3
t_top = T / 2
assert sp.simplify(uy * t_top - gy * t_top ** 2 / 2 - H) == 0

SQRT3 = 1.732


def f2(x):
    return f"{float(x):.2f}"


DATA = dict(
    u=u, g=g, PHI=PHI, ALPHA=ALPHA, THETA=THETA,
    T_num_1=T_num_1, T_num=int(T_num), T_den_tex=r"5\sqrt{3}", T_exact_tex=r"\frac{4}{\sqrt{3}}",
    T_approx=f2(T), T_float=float(T), T_div_num=4,
    u2=u2, R_n1=R_n1, R_n2=int(R_n2), R_num=int(R_num), R_den=float(R_den),
    R_exact_tex=r"\frac{80}{3}", R_approx=f2(R), R_float=float(R),
    H_num=int(H_num), H_den_1=H_den_1, H_den_tex=r"10\sqrt{3}", H_exact_tex=r"\frac{10}{\sqrt{3}}",
    H_approx=f2(H), H_float=float(H),
    SQRT3=SQRT3,
    # 200 / 7.5 -> (x10) 2000 / 75 -> (/25) 80 / 3
    R_x10=(int(R_num * 10), int(R_den * 10)), R_gcd=int(sp.gcd(int(R_num * 10), int(R_den * 10))),
    T_div=(int(T_num), 5), PHI_MINUS=(PHI, ALPHA, THETA), TH_PLUS_A=THETA + ALPHA,
    # check the decimal shown when dividing by 1.732
    T_by_sqrt3=f2(4 / SQRT3), H_by_sqrt3=f2(10 / SQRT3),
    ux=float(ux), uy=float(uy), gx=float(gx), gy=float(gy),
    ux_tex=r"10\sqrt{3}", uy_tex="10", gx_tex="5", gy_tex=r"5\sqrt{3}",
    land_xh=float(xh), land_yh=float(yh), t_top=float(t_top),
)
# the 2-decimal answers must agree whichever way they are computed
assert DATA["T_by_sqrt3"] == DATA["T_approx"] and DATA["H_by_sqrt3"] == DATA["H_approx"]
assert sp.simplify(ux - 10 * sp.sqrt(3)) == 0 and uy == 10
assert gx == 5 and sp.simplify(gy - 5 * sp.sqrt(3)) == 0
assert sp.simplify(T_den - 5 * sp.sqrt(3)) == 0 and sp.simplify(H_den - 10 * sp.sqrt(3)) == 0
assert R == sp.Rational(80, 3) and R_den == sp.Rational(15, 2)
n10, d10 = DATA["R_x10"]
assert sp.Rational(n10, d10) == R and (n10 // DATA["R_gcd"], d10 // DATA["R_gcd"]) == (80, 3)
assert sp.Rational(*DATA["T_div"]) * 1 == 4 and T_den / sp.sqrt(3) == 5

if __name__ == "__main__":
    for k, v in DATA.items():
        print(f"{k:12s} {v}")
