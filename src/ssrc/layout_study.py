"""Rev D layout critique: wing/tail alternatives evaluated with the first-order models (python3 -m ssrc.layout_study). Drag effect of planform changes is
first order: friction via wetted area, wing/tail wave increment scaled with sum(area*(t/c)^2); sweep effect NOT credited. Outputs analysis/layout_study.json, figures/layout_options.png"""
import copy, json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .design import Design, load, ROOT
from .stability import Stab
from .mass import summary
from .performance import Perf
from .aero import Aero

def make(base, wing=None, htail=None, sm_target=0.10, place="wing"):
    P = copy.deepcopy(base)
    if wing: P["wing"].update(wing)
    if htail: P["htail"].update(htail)
    L = P["fuselage"]["length"]
    d0 = Design(P)
    if htail: P["htail"]["x_le_root_frac"] = float((L-d0.htail["cr"]-0.01)/L)
    # horizontal-surface wave increment scales with sum(area*tc^2)
    ref = base["wing"]["area"]*base["wing"]["tc"]**2+base["htail"]["area"]*base["htail"]["tc"]**2
    new = P["wing"]["area"]*P["wing"]["tc"]**2+P["htail"]["area"]*P["htail"]["tc"]**2
    w = P["cfd_wing_tail"]; hz = 84.359/(84.359+63.3); w["other_DoQ"] = w["other_DoQ"]*((1-hz)+hz*new/ref)
    lo, hi = 0.40*L, 0.92*L-0.2          # bisection on wing root LE for the target subsonic static margin
    for _ in range(40):
        m = 0.5*(lo+hi); P["wing"]["x_le_root_frac"] = m/L
        sm = Stab(Design(P)).derivs(0.3)["SM"]
        if sm < sm_target: lo = m          # too little margin: move wing aft
        else: hi = m
    P["wing"]["x_le_root_frac"] = 0.5*(lo+hi)/L
    return P

def evaluate(P, name):
    d = Design(P); S = Stab(d); ms = summary(d); pf = Perf(d)
    m_mid = ms["mass"]-0.5*P["mass_kg"]["fuel"]
    out = dict(name=name, mass=ms["mass"], x_cg=ms["x_cg"], wing=dict(area=d.wing["area"], span=d.wing["span"], cr=d.wing["cr"], x_le=d.wing["x_le"], ar=d.wing["ar"]),
               htail=dict(area=d.htail["area"], span=d.htail["span"], cr=d.htail["cr"], x_le=d.htail["x_le"]), tail_arm=S.x_t-S.x_cg, Sw_load_Pa=ms["mass"]*9.80665/d.wing["area"],
               SM={str(M): float(S.derivs(M)["SM"]*100) for M in (0.3, 0.95, 1.1)}, Cn_b03=float(S.derivs(0.3)["Cn_b"]),
               trim_deg={str(M): float(S.trim(M)[1]) for M in (0.3, 1.1)}, TD={f"{h}_{M}": float(pf.thrust(M, h)[0]/pf.drag(M, h, m_mid)) for h in (3000, 5000) for M in (1.02, 1.1)}, D11=float(pf.drag(1.1, 3000, m_mid)))
    return out, d, S

def draw(ax, d, S, title, txt):
    x, r = d.x, d.r; ax.fill_between(x, r, -r, color="#e3e8f2", ec="k", lw=0.8)
    e = d.x_eng_face; ax.add_patch(plt.Rectangle((e, -d.r_eng_casing), d.engine.length, 2*d.r_eng_casing, color="#e8b66d", alpha=0.7, ec="k"))
    for s, col in ((d.wing, "#6d8fcf"), (d.htail, "#9db4d8")):
        if s["area"] < 0.01: continue
        xl = s["x_le"]; sw = np.tan(s["sweep_le"]); cr, ct, se = s["cr"], s["ct"], s["semi"]
        for sg in (1, -1): ax.fill([xl, xl+sw*se, xl+sw*se+ct, xl+cr], [0, sg*se, sg*se, 0], color=col, ec="k", lw=0.9, alpha=0.95)
    ax.plot(S.x_cg, 0, "o", color="#c43b3b"); ax.annotate("CG", (S.x_cg, 0.03), color="#c43b3b", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-0.05, 2.95); ax.set_ylim(-0.5, 0.5); ax.set_title(title, fontsize=10, loc="left"); ax.text(0.0, -0.45, txt, fontsize=7.5, va="bottom")

def run():
    base = load(); L = base["fuselage"]["length"]
    V = [("Rev D (current): clipped-delta wing + all-moving tail", base),
         ("A: trapezoid wing (F-104 / missile style) + small tail", make(base, wing=dict(area=0.20, aspect_ratio=2.3, taper=0.25), htail=dict(area=0.065, aspect_ratio=2.2, taper=0.3))),
         ("B: tailless delta (elevons only)", make(base, wing=dict(area=0.30, aspect_ratio=1.5, taper=0.10), htail=dict(area=0.004, aspect_ratio=2.0, taper=0.3), sm_target=0.08)),
         ("C: canard-delta (sketch, not modelled: canard 0.03 m2 at x=0.7 m, delta 0.25 m2)", make(base, wing=dict(area=0.25, aspect_ratio=1.6, taper=0.10), htail=dict(area=0.004, aspect_ratio=2.0, taper=0.3), sm_target=-0.02))]
    res = []; fig, ax = plt.subplots(4, 1, figsize=(10, 11))
    for a, (n, P) in zip(ax, V):
        o, d, S = evaluate(P, n); res.append(o)
        txt = (f"wing {o['wing']['area']:.2f} m2 span {o['wing']['span']:.2f} m | tail {o['htail']['area']:.3f} m2 | tail arm {o['tail_arm']:.2f} m | mass {o['mass']:.2f} kg | SM(M0.3) {o['SM']['0.3']:.0f} %, (M1.1) {o['SM']['1.1']:.0f} % | "
               f"T/D M1.1 3 km {o['TD']['3000_1.1']:.2f}, 5 km {o['TD']['5000_1.1']:.2f} | wing load {o['Sw_load_Pa']/47.88:.0f} psf")
        if n.startswith("C"):
            txt = f"wing {o['wing']['area']:.2f} m2 span {o['wing']['span']:.2f} m | canard arm ~1.3 m | mass ~{o['mass']+0.2:.1f} kg (canard +0.2 kg) | wing load {o['Sw_load_Pa']/47.88:.0f} psf | needs mild CG-aft relaxed stability: SAS-critical, supersonic AC shift aft is harsh"
        if n.startswith("B"):
            txt = txt.replace("tail 0.004 m2 | tail arm 0.81 m | ", "no tail | ")
        draw(a, d, S, n, txt)
        if n.startswith("C"):
            for sg in (1, -1): a.fill([0.62, 0.62+0.10, 0.62+0.10+0.05, 0.62+0.14], [sg*0.05, sg*0.19, sg*0.19, sg*0.05], color="#d98a1c", ec="k", lw=0.9)
    plt.tight_layout(); plt.savefig(os.path.join(ROOT, "figures", "layout_options.png"), dpi=130)
    json.dump(res, open(os.path.join(ROOT, "analysis", "layout_study.json"), "w"), indent=1)
    for o in res: print(o["name"], round(o["mass"], 2), round(o["tail_arm"], 2), {k: round(v, 1) for k, v in o["SM"].items()}, {k: round(v, 2) for k, v in o["TD"].items()}, round(o["D11"]), round(o["Sw_load_Pa"]/47.88), {k: round(v, 2) for k, v in o["trim_deg"].items()}, round(o["wing"]["x_le"], 2))
if __name__ == "__main__": run()
