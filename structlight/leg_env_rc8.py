"""Leg bending envelope along the tube with the down-lock strut credited (roll plane: pinned at pivot, prop at node 0.6 L from pivot; pitch plane: cantilever) and without. mm, N, N.mm.
Roll/pitch-plane moments at the pivot from leg_loads_rc8.py (vector method, tyre contact 25 mm below the axle). Allowable 7075-T6 tube Ftu 520 MPa (published min, drawn tube), rod Ti-6Al-4V 950 MPa."""
import numpy as np, json, math
Lc = 360.0; a = 209.0   # arm to the tyre contact (along the leg), node from pivot
cases = {"V+D (level, spin-up)": (85.4, 68.4), "V+Sout (side load)": (173.0, 28.9), "V+Sin": (1.1, 44.3), "V+D+Sout (all together, bound)": (172.4, 76.1)}
def It(od, b): return math.pi/64*(od**4-b**4)
def run(od, b, strut):
    out = {}; s = np.linspace(0, 265, 531)
    for nm, (Mr0, Mp0) in cases.items():
        Pr = Mr0*1e3/Lc; Pp = Mp0*1e3/Lc
        if strut: Mr = np.where(s <= a, Pr*(Lc-a)/a*s, Pr*(Lc-s))
        else: Mr = Pr*(Lc-s)
        Mp = Pp*(Lc-s); M = np.hypot(Mr, Mp)/1e3
        c = od/2; sig = M*1e3*c/It(od, b); i = int(np.argmax(sig))
        out[nm] = dict(max_Nm=float(M[i]), at_s_mm=float(s[i]), sigma_MPa=float(sig[i]), MS_520=520/float(sig[i])-1, strut_load_N=float(Pr*Lc/a) if strut else 0.0)
    return out
res = {}
for nm, (od, b) in {"18x1.5": (18, 15), "16x1.5": (16, 13), "15x1.0": (15, 13)}.items():
    res[nm] = dict(with_strut=run(od, b, True), cantilever=run(od, b, False))
# rod (12 solid and 12/8 hollow, Ti-6Al-4V 950) bending at the lower bushing: arm to contact beyond the gland about 108 mm (extended), roll plane full cantilever from the gland
for nm, Ir in (("rod12", math.pi/64*12**4), ("rod12/8", math.pi/64*(12**4-8**4)), ("rod10", math.pi/64*10**4)):
    r = {}
    for cn, (Mr0, Mp0) in cases.items():
        Pr = Mr0*1e3/Lc; Pp = Mp0*1e3/Lc; M = math.hypot(Pr, Pp)*108.0
        r[cn] = dict(M_Nm=M/1e3, sigma_MPa=M*(6 if "12" in nm else 5)/Ir, MS_950=950/(M*(6 if "12" in nm else 5)/Ir)-1)
    res[nm] = r
json.dump(res, open("structlight/out/leg_env_rc8.json", "w"), indent=1)
for t in ("18x1.5", "16x1.5", "15x1.0"):
    for b in ("with_strut", "cantilever"):
        print(t, b, {k: (round(v["max_Nm"]), round(v["MS_520"], 2)) for k, v in res[t][b].items()})
for r in ("rod12", "rod12/8", "rod10"): print(r, {k: (round(v["M_Nm"]), round(v["MS_950"], 2)) for k, v in res[r].items()})
