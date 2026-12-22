"""1-D transient wall model for the dash-only reheat liner: gas -> ceramic fibre hot face (3 mm) -> IN625 shell 0.3 mm -> 1 mm gap -> 4 mm blanket -> Ti 0.4 mm skin -> external air.
Explicit finite difference. Properties are typical catalogue values (ASSUMED; ceramic board k ~0.2-0.3 W/mK at 800-1200 K). Gas side: Dittus-Boelter h + gas radiation (eps 0.15)."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SIG = 5.670e-8
def run(Tg=1550.0, t_end=60.1, t_cer=0.003, t_in=0.0003, G=2.0/0.01539, D=0.14, h_ext=120.0, T_ext=330.0, T_dry_wall=850.0, cer=True):
    # layers: (name, thickness, k, rho, c, nodes)
    L = []
    if cer: L.append(("ceramic", t_cer, 0.25, 400.0, 1050.0, 6))
    L += [("IN625", t_in, 15.0, 8440.0, 560.0, 2), ("gap", 0.001, 0.06, 1.0, 1000.0, 2), ("blanket", 0.004, 0.04, 190.0, 1000.0, 6), ("Ti skin", 0.0004, 7.0, 4430.0, 580.0, 2)]
    x_k = []; dx = []; k = []; rc = []; names = []
    for nm, t, kk, rho, c, n in L:
        for _ in range(n): dx.append(t/n); k.append(kk); rc.append(rho*c); names.append(nm)
    dx = np.array(dx); k = np.array(k); rc = np.array(rc); N = len(dx)
    # gas-side h
    mu = 5.0e-5; kg = 0.10; Re = G*D/mu; Nu = 0.023*Re**0.8*0.7**0.4; hg = Nu*kg/D
    # conductance between nodes
    Rn = np.zeros(N-1)
    for i in range(N-1): Rn[i] = dx[i]/(2*k[i])+dx[i+1]/(2*k[i+1])
    # gap: add radiation conductance
    for i in range(N-1):
        if names[i] == "gap" or names[i+1] == "gap": Rn[i] = 1/(1/Rn[i]+ 0.0)  # conduction only; radiation lumped below
    # initial: steady dry state with wall hot side 100 W/m2K to 850 K gas-ish, outer h_ext to T_ext
    def steady(Thot, hin):
        Rt = [1/hin]+list(Rn)+[1/h_ext+dx[-1]/(2*k[-1])]
        Rt[1] += 0; q = (Thot-T_ext)/sum(Rt); T = np.zeros(N); Tn = Thot-q/hin
        T[0] = Tn-q*dx[0]/(2*k[0])
        for i in range(1, N): T[i] = T[i-1]-q*Rn[i-1]
        return T
    T = steady(T_dry_wall, 100.0)
    dt = 0.002; steps = int(t_end/dt); rec = {}; Tmax = 0
    for s in range(steps):
        t = s*dt
        # gas heat flux (convection + radiation) at node 0
        Ts = T[0]; qg = hg*(Tg-Ts)+0.15*SIG*(Tg**4-Ts**4)
        # gap radiation augmentation: treat as extra conductance 17 W/m2K between gap nodes neighbours
        flux = -k[:-1]*0  # placeholder
        q = np.zeros(N+1); q[0] = qg
        for i in range(N-1):
            Gi = 1/Rn[i]
            if names[i] == "gap" or names[i+1] == "gap": Gi += 8.0
            q[i+1] = Gi*(T[i]-T[i+1])
        q[N] = h_ext*(T[-1]-T_ext)
        T = T+dt*(q[:-1]-q[1:])/(rc*dx)
        if abs(t-round(t)) < dt/2 and int(round(t)) in (5, 10, 15, 20, 30, 45, 60):
            idx = {nm: [j for j, n in enumerate(names) if n == nm] for nm in set(names)}
            rec[int(round(t))] = dict(hot_face=float(T[0]), IN625=float(np.mean(T[idx["IN625"]])), skin=float(np.mean(T[idx["Ti skin"]])), blanket_hot=float(T[idx["blanket"][0]]))
    return dict(Tg=Tg, hg=hg, Re=Re, ceramic=cer, t_cer_mm=t_cer*1e3, t_in_mm=t_in*1e3, hist=rec)
if __name__ == "__main__":
    out = {"with_ceramic": run(), "bare_0p3": run(cer=False, t_in=0.0003), "bare_1p0": run(cer=False, t_in=0.001), "ceramic_1700K": run(Tg=1700.0)}
    for k, v in out.items(): print(k, "h_g %.0f" % v["hg"], {t: {a: round(b) for a, b in d.items()} for t, d in v["hist"].items() if t in (10, 20, 30, 60)})
    json.dump(out, open(os.path.join(HERE, "out/thermal.json"), "w"), indent=1)
