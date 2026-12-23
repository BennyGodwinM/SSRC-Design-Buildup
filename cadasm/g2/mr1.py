"""MR1: inlet duct and fuel tank as ONE fuel-tight CFRP shell (duct = tank inner wall, no separate inner bladder film).
design(c) -> dict used by cadasm/p_fuselage.py (parts INL-102 shell, INL-103.. rings, coat) and by the drawing (python3 -m cadasm.g2.mr1).
Collapse check: Windenburg short-cylinder external pressure, knock-down 0.8, ultimate factor 1.5, fuel head at n g on the lowest point of the duct
(uniform-equivalent, duct internal static pressure credited as ZERO = conservative). All loads/knock-downs ASSUMED (no coupon data yet)."""
import os, json, numpy as np
T_PLY = 0.14e-3; NPLY = 2; T_SHELL = NPLY*T_PLY          # 2 x 0.14 mm 0/90 weave = 0.28 mm (BOM S21 layup)
RHO_CF = 1550.0; E_Q = 45e9; NU = 0.3; KD = 0.8; N_G = 5.0; RHO_FUEL = 800.0; FOS = 1.5
T_COAT = 0.05e-3; RHO_COAT = 1100.0                      # fuel-tight epoxy/PU skim on the fuel side
T_TPU = 0.20e-3; RHO_TPU = 1200.0                        # bladder film it replaces on the inner wall
RING = dict(flange=0.008, h=0.003, t=T_SHELL)            # omega hat 8 mm flange x 3 mm high, 2-ply, bonded outside the duct
def p_collapse(t, D, L):
    """Windenburg collapse pressure of a simply supported short cylinder [Pa]"""
    td = t/D
    return KD*2.42*E_Q*td**2.5/((1-NU**2)**0.75*(L/D-0.45*td**0.5))

def design(c, pitch_max=0.20):
    x_in, x_out = 0.15, c.x_face-0.05
    X0, X1 = 0.08, c.x_face-0.08
    bulk = list(np.linspace(X0, X1, 5))                  # tank bulkheads FUL-110..114 act as ring supports
    def bays(sup):
        out = []
        s = sorted(set([x_in]+[b for b in sup if x_in < b < x_out]+[x_out]))
        for a, b in zip(s[:-1], s[1:]):
            xm = 0.5*(a+b); D = 2*(c.r_env(xm)+0.5*T_SHELL); L = b-a; ph = RHO_FUEL*9.81*N_G*(c.r_oml(xm)+c.r_env(xm))
            out.append(dict(x0=a, x1=b, D=D, L=L, p_cr=p_collapse(T_SHELL, D, L), p_req=FOS*ph))
        return out
    rings = []
    while True:
        bb = bays(bulk+rings); bad = [b for b in bb if b["p_cr"] < b["p_req"] or b["L"] > pitch_max+1e-9]
        if not bad: break
        b = max(bad, key=lambda q: q["L"]); rings.append(0.5*(b["x0"]+b["x1"]))
    bb = bays(bulk+rings)
    xs = np.linspace(x_in, x_out, 80); r = np.array([c.r_env(x) for x in xs])
    area = float(np.trapezoid(2*np.pi*r, xs))
    m_shell = area*T_SHELL*RHO_CF; m_coat = area*T_COAT*RHO_COAT
    m_rings = sum(2*np.pi*c.r_env(x)*(RING["flange"]*2+2*RING["h"]+0.008)*RING["t"]*RHO_CF for x in rings)   # developed width flange+2 walls+crown
    f_inner = area*T_TPU*RHO_TPU                          # inner bladder film no longer needed
    return dict(x_in=x_in, x_out=x_out, rings=sorted(float(x) for x in rings), bulkheads=[float(b) for b in bulk], bays=bb, area_m2=area,
                m_shell=m_shell, m_coat=m_coat, m_rings=m_rings, m_inner_film_saved=f_inner,
                min_margin=min(b["p_cr"]/b["p_req"] for b in bb))

if __name__ == "__main__":
    from ..ctx import Ctx
    c = Ctx(refresh_master=False); d = design(c)
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mr1"); os.makedirs(od, exist_ok=True)
    json.dump(d, open(os.path.join(od, "mr1.json"), "w"), indent=1)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items() if k not in ("bays",)})
    for b in d["bays"]: print("bay %.3f-%.3f D %.0f mm p_cr %.1f kPa req %.1f kPa" % (b["x0"], b["x1"], b["D"]*1e3, b["p_cr"]/1e3, b["p_req"]/1e3))
