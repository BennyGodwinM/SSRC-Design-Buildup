"""rc8 folding brace: leg free body with the brace (PR 154 loads), lug couple + pin reaction, tube at the collar, anchor pad sizing.
Geometry from PR 154 (brace_points.csv extended pose, gear_d3_kin.json). ASSUMED: anchor clevis height 10 mm over skin, hot-bond allowables.  python3 structlight/brace_pad_rc8.py -> out/brace_pad_rc8.json"""
import numpy as np, json, math
P = np.array([1740.0, 89.33, -39.03]); kk = np.array([0.42856, -0.55095, -0.71609]); We = np.array([1670.0, 235.0, -346.69]); TC = We+[0, 0, -25.0]
A = np.array([1845.83, 81.02, -44.91]); E = np.array([1748.02, 151.32, -167.45]); N = np.array([1706.82, 181.10, -223.27])
u = (N-E)/np.linalg.norm(N-E); arm = kk@np.cross((N-P)/1000, u); le = (We-P)/np.linalg.norm(We-P); L = np.linalg.norm(We-P)
sN = (N-P)@le; offN = np.linalg.norm((N-P)-sN*le)
print("arm mm", round(arm*1000, 1), "collar s along leg mm", round(sN, 1), "collar off-axis mm", round(offN, 1), "leg L", round(L, 1))
cases = {"V+D": [289, 0, 578], "V+S out": [0, 257, 578], "V+S in": [0, -257, 578], "spin-up": [-289, 0, 578], "V+S+D": [289, 257, 578], "V": [0, 0, 578]}
Z = math.pi/64*(16**4-13**4)/8; out = {}
for k, Fg in cases.items():
    Fg = np.array(Fg, float); Mg = kk@np.cross((TC-P)/1000, Fg); Fb = -Mg/arm; onleg = Fb*u; R = -(Fg+onleg)
    Mtot = np.cross((TC-P)/1000, Fg)+np.cross((N-P)/1000, onleg)     # N m about the pivot; lug couple balances it (k component is zero)
    Mn = np.linalg.norm(Mtot-(Mtot@kk)*kk)
    # bending along the tube: section at s, forces beyond s: ground load always, brace if collar beyond s
    res = []
    for s in np.linspace(5, 265, 53):
        S = P+s*le; M = np.cross((TC-S)/1000, Fg)+(np.cross((N-S)/1000, onleg) if sN > s else 0); Mb = M-(M@le)*le; res.append((s, np.linalg.norm(Mb)))
    Mmax = max(res, key=lambda t: t[1]); Mcol = [m for s, m in res if s >= sN][0]
    Fax = onleg@le; Flat = np.linalg.norm(onleg-Fax*le)
    out[k] = dict(brace_N=float(abs(Fb)), sense="comp" if Fb > 0 else "tension", pin_R_N=float(np.linalg.norm(R)), lug_couple_Nm=float(Mn), tube_Mmax_Nm=float(Mmax[1]), at_s_mm=float(Mmax[0]), tube_M_at_collar_Nm=float(Mcol), brace_axial_on_tube_N=float(abs(Fax)), brace_lateral_on_tube_N=float(Flat))
    print(k, {a: (round(b, 1) if not isinstance(b, str) else b) for a, b in out[k].items()})
# lug: worst ear = R/2 + F_c collinear, ff 1.15, ears R5 te, pin d
def lug(Rr, M, w, Rb, te, d, th=3.0, ff=1.15):
    Fc = M/(w/1e3); Fe = Fc+Rr/2; lig = Rb-d/2; net = Fe/(2*lig*te)*2.5; a = (te+th)/2/1e3
    Mp = Fc*a+Rr/2*a*0.5; sp = 32*Mp/(math.pi*(d/1e3)**3)/1e6
    return dict(w=w, ear_F_N=round(Fe), net_MPa=round(net), MS_net=round(950/(ff*net)-1, 2), bearing_MPa=round(Fe/(d*te)), pin_bend_MPa=round(sp), MS_pin=round(1070*1.4/(ff*sp)-1, 2))
lugs = {}
for k in ("V+D", "V+S out", "spin-up", "V+S+D"):
    kk_ = k
    o = out[k]; lugs[k] = {f"R{Rb}_te{te}_d{d}_w23": lug(o["pin_R_N"], o["lug_couple_Nm"], 23, Rb, te, d) for (Rb, te, d) in ((5, 5, 6), (5.5, 6, 6), (6, 6, 7))}
    print("LUG", k, lugs[k])
# tube/collar
for k in out:
    Mc = out[k]["tube_M_at_collar_Nm"]; Mm = out[k]["tube_Mmax_Nm"]; print("TUBE", k, "Mmax", round(Mm), "MS ff1.15", round(520/(1.15*Mm*1e3/Z)-1, 2), "collar M", round(Mc), "MS", round(520/(1.15*Mc*1e3/Z)-1, 2))
# collar bond: 16 mm tube, 15 mm long, axial load; clamp-bond shear allowable 12 MPa (hot, ASSUMED)
for k in ("V+D", "spin-up", "V+S+D"):
    Fax = out[k]["brace_axial_on_tube_N"]*1.15; tau = Fax/(math.pi*16*15); print("COLLAR axial", k, round(Fax), "N shear", round(tau, 1), "MPa MS", round(12/tau-1, 2))
# anchor pad (sandwich 1.4-1.48 mm, Rohacell 71: flatwise/compression 1.7 MPa, shear 1.3 MPa, ASSUMED published-range)
h = 10.0
pads = {}
for (a, b) in ((40, 40), (60, 50), (70, 60), (80, 60)):
    for k, (Nn, T) in {"V+D": (-1029, 1039), "spin-up": (719, 726), "V+S+D": (-1556, 1572)}.items():
        Nn *= 1.15; T *= 1.15; M = T*h/1e3*1e3   # N mm
        s_ax = Nn/(a*b); s_b = 6*M/(a*a*b); sig = s_ax+s_b if Nn > 0 else s_ax-s_b      # + tension; compression max = s_ax - s_b when Nn<0
        tmax = max(abs(s_ax+s_b), abs(s_ax-s_b)); tau = T/(a*b)
        ten = max(s_ax+s_b, s_ax-s_b, 0); comp = max(-(s_ax+s_b), -(s_ax-s_b), 0)
        pads[f"{a}x{b}_{k}"] = dict(max_tension_MPa=round(ten, 2), max_compress_MPa=round(comp, 2), shear_MPa=round(tau, 2), MS_core_peak1p5=round(1.7/(1.5*max(ten, comp, 1e-9))-1, 2))
for k, v in pads.items(): print("PAD", k, v)
# pad mass, CFRP 1.0 mm + film 0.3 kg/m2
for (a, b) in ((40, 40), (70, 60), (80, 60)): print("pad mass", a, b, round((a*b*1e-6)*(1.0e-3*1550+0.3)*1e3, 1), "g (+feather 15 mm excluded)")
json.dump(dict(cases=out, lugs=lugs, pads=pads), open("structlight/out/brace_pad_rc8.json", "w"), indent=1)
