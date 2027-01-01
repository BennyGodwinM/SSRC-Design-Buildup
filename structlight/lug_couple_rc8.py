"""Lug couple check inside a fixed ear spacing: ears (Ti-6Al-4V Ftu 950, Kt 2.5, ligament R - d/2), steel pin (17-4PH H1025 Ftu 1070 MPa, ASSUMED, bending form factor 1.4),
hub lugs 3 mm adjacent to the ears (pin bending arm a = (ear t + hub t)/2). M = couple about the axis perpendicular to the pin (ultimate). ff = fitting factor.
python3 structlight/lug_couple_rc8.py -> out/lug_couple_rc8.json"""
import math, json
def check(M, w, R, te, d, th=3.0, ff=1.15):
    F = M/(w/1e3); lig = R-d/2; net = F/(2*lig*te)*2.5; brg = F/(d*te); a = (te+th)/2/1e3; Mp = F*a; sp = 32*Mp/(math.pi*(d/1e3)**3)/1e6; tau = F/(math.pi*d*d/4)
    return dict(w=w, R=R, te=te, d=d, F_N=round(F), net_MPa=round(net), MS_net=round(950/(ff*net)-1, 2), bearing_MPa=round(brg), pin_bend_MPa=round(sp), MS_pin_bend=round(1070*1.4/(ff*sp)-1, 2), pin_shear_MPa=round(tau), MS_pin_shear=round(640/(ff*tau)-1, 2))
out = []
for M in (127.0, 79.0):
    for (w, R, te, d) in ((40, 5, 3, 4), (23, 5, 3, 4), (23, 5, 4, 5), (23, 5, 5, 6), (23, 5.5, 5, 6), (23, 6, 5, 6), (23, 5, 5, 7), (28, 5, 5, 6), (30, 5, 4, 5)):
        r = check(M, w, R, te, d); r["M"] = M; out.append(r); print(r)
json.dump(out, open("structlight/out/lug_couple_rc8.json", "w"), indent=1)
