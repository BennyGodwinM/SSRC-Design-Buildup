"""Engine-bay thermal model for the fuselage shell: steady (flight) and soak (ground, after shutdown) radial networks,
shield options, shell temperature vs composite limit, and thermal mismatch of Ti engine-mount rings.
Engine casing temperature profile is ASSUMED (P1000 datasheet gives only EGT <= 750 C; casing T not published) -> thrust rig must instrument it.
python3 -m ssrc.fus_thermal -> fuselage/data/thermal.json, fuselage/figures/thermal.png"""
import os, json, numpy as np
from .fus_core import FusGeom, MAT, OUT
from .atmos import isa
SIG = 5.670374e-8
# axial casing temperature [K] vs fraction of engine length (ASSUMED: compressor cool, combustor hot, turbine hotter; peak chosen below datasheet EGT 750 C by wall conduction drop)
CASE_PROF = [(0.0, 420.0), (0.25, 450.0), (0.45, 700.0), (0.65, 820.0), (0.85, 870.0), (1.0, 850.0)]
def Tcase(f): return np.interp(f, [a for a, b in CASE_PROF], [b for a, b in CASE_PROF])

MAT_LIMIT = {"CFRP": MAT["CFRP_QI"]["Tmax"], "BMI": 232.0, "TI": MAT["TI64"]["Tmax"]}   # BMI/cyanate-ester wet Tg ~260 C less 28 C (ASSUMED, supplier data needed)
OPTIONS = {
 "A bare CFRP 0.5 mm, 4 mm gap":                     dict(eps_c=0.8, eps_s=0.85, gap=0.004, blanket=0.0, shield=False, vent=0.0, skin=0.5e-3, skin_k=0.7, mat="CFRP"),
 "B 3 mm aerogel on casing + foil":                  dict(eps_c=0.8, eps_s=0.15, gap=0.004, blanket=0.003, shield=False, vent=0.0, skin=0.5e-3, skin_k=0.7, mat="CFRP"),
 "C 3 mm aerogel + Ti radiation shield + vented gap": dict(eps_c=0.8, eps_s=0.15, gap=0.004, blanket=0.003, shield=True, vent=0.5, skin=0.5e-3, skin_k=0.7, mat="CFRP"),

 "D 5 mm aerogel + 1 mm gap, foil":                  dict(eps_c=0.8, eps_s=0.15, gap=0.001, blanket=0.005, shield=False, vent=0.0, skin=0.5e-3, skin_k=0.7, mat="CFRP"),
 "E option B with BMI (high-Tg) skin in engine bay":  dict(eps_c=0.8, eps_s=0.15, gap=0.004, blanket=0.003, shield=False, vent=0.0, skin=0.5e-3, skin_k=0.7, mat="BMI"),
 "F option B with 0.4 mm Ti skin in engine bay":      dict(eps_c=0.8, eps_s=0.15, gap=0.004, blanket=0.003, shield=False, vent=0.0, skin=0.4e-3, skin_k=6.7, mat="TI"),
}
def shell_T_flight(Tc, o, h_ext=400.0, T_rec=326.5):
    """Steady shell temperature for casing at Tc. Series: casing -> blanket (cond) -> gap (rad+cond, optional shield doubles the rad resistance) -> skin -> external convection."""
    kb = 0.03 + 0.00006*(Tc-300.0)            # aerogel k rises with T (ASSUMED trend)
    def resid(Ts):
        Tbl = Tc - 0.5*(Tc-Ts)               # blanket hot face temp approximated: the blanket drop is solved below
        # blanket conduction q = kb/tb (Tc - Tb)
        # iterate Tb so conduction = gap heat flow
        Tb = 0.5*(Tc+Ts)
        for _ in range(60):
            qg = rad_gap(Tb, Ts, o) + 0.026/o["gap"]*(Tb-Ts)*(1.0+ 3.0*o["vent"])
            qb = (kb/o["blanket"]*(Tc-Tb)) if o["blanket"] > 0 else None
            if qb is None: Tb = Tc; break
            Tb = Tb - 0.4*(qg-qb)/(kb/o["blanket"]+qg/ max(Tb-Ts,1.0)+1.0)
            Tb = min(max(Tb, Ts), Tc)
        qg = rad_gap(Tb, Ts, o) + 0.026/o["gap"]*(Tb-Ts)*(1.0+3.0*o["vent"])
        qo = h_ext*(Ts-T_rec)
        return qg-qo
    lo, hi = T_rec, Tc
    for _ in range(80):
        mid = 0.5*(lo+hi)
        if resid(mid) > 0: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)
def rad_gap(Th, Tc_, o):
    ee = 1.0/(1.0/o["eps_c"]+1.0/o["eps_s"]-1.0)
    if o["shield"]: ee *= 0.5
    return ee*SIG*(Th**4-Tc_**4)

def soak(o, t_end=1500.0, m_hot=4.0, cp=500.0, A_hot=0.7*0.234*np.pi*0.30, Tc0=800.0, Tamb=313.0, h_nat=8.0):
    """Ground soak after shutdown: no flight airflow. Lumped hot engine casing mass cooling by radiation/conduction to shell; shell lumped (areal heat cap) to ambient with h_nat. Returns time, Tcase, Tshell."""
    tt = np.arange(0, t_end, 1.0); Tc = Tc0; Ts = Tamb; cs = (4430.0 if o["mat"]=="TI" else 1600.0)*o["skin"]*1000.0*2.0+400.0   # shell + bonded internals, J/m2K ASSUMED
    out = []
    for t in tt:
        qg = rad_gap(Tc, Ts, o) + 0.026/o["gap"]*(Tc-Ts)
        if o["blanket"] > 0:
            R_b = o["blanket"]/0.04; Rg = (Tc-Ts)/max(qg, 1e-9) ; qg = (Tc-Ts)/(R_b+Rg)
        qo = h_nat*(Ts-Tamb) + 0.85*SIG*(Ts**4-Tamb**4)
        Tc -= qg*A_hot/(m_hot*cp)*1.0 + 0.0           # also internal turbine cooling by free convection ignored; casing also loses to bay air -> conservative
        Ts += (qg-qo)/cs*1.0   # flight-airflow cooling absent (ground)
        out.append((t, Tc, Ts))
    return np.array(out)

def thermal_growth():
    """Ti mount ring (hot) in a CFRP shell (cold): radial interference if rigidly joined; axial engine growth for sliding aft mount."""
    r = 0.117; dT = 450.0-293.0
    return dict(radial_ring_free_mm=1e3*MAT["TI64"]["cte"]*dT*r, shell_mm=0.0, engine_axial_mm=1e3*12e-6*(600-293)*0.55,
                interference_note="rigid ring-to-shell tie would impose this displacement on 0.5 mm CFRP -> use 4 radial flexure blades (compliance) and an axially sliding aft support")

def run():
    G = FusGeom(); res = {"profile": CASE_PROF}
    fs = np.linspace(0, 1, 11); R = {}
    for name, o in OPTIONS.items():
        Ts = np.array([shell_T_flight(Tcase(f), o) for f in fs])
        s = soak(o); iT = int(np.argmax(s[:, 2]))
        R[name] = dict(flight_shell_K=Ts.tolist(), flight_max_C=float(Ts.max()-273.15), soak_peak_C=float(s[iT, 2]-273.15), soak_peak_t_s=float(s[iT, 0]), casing_end_C=float(s[-1, 1]-273.15),
                       limit_C=MAT_LIMIT[o["mat"]], pass_flight=bool(Ts.max()-273.15 <= MAT_LIMIT[o["mat"]]), pass_soak=bool(s[iT, 2]-273.15 <= MAT_LIMIT[o["mat"]]), soak_series=s[::20].tolist())
        print(name, "flight max %.0f C, soak peak %.0f C at %.0f s, limit %.0f C" % (R[name]["flight_max_C"], R[name]["soak_peak_C"], R[name]["soak_peak_t_s"], R[name]["limit_C"]))
    res["options"] = R; res["growth"] = thermal_growth(); res["fs"] = fs.tolist()
    # tailpipe: shell around the jet pipe (x>engine end). Tailpipe wall ASSUMED 900 K; Ti limit 315 C -> metal skin / shield required
    res["tailpipe_note"] = "Tailpipe wall ~900 K (EGT 750 C = 1023 K datasheet; model 842 C): radiation to a 6 mm-gap shell = %.1f kW/m2 for eps 0.6 -> aft shell must be metal (IN625/321) or shielded, never CFRP; Ti 6-4 limit 315 C also exceeded by the pipe itself." % (0.6*SIG*(900**4-400**4)/1e3)
    json.dump(res, open(os.path.join(OUT, "thermal.json"), "w"), indent=1, default=float)
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        for name, o in OPTIONS.items():
            ax[0].plot(fs*0.55, (np.array(R[name]["flight_shell_K"])-273.15)*1.8+32, label=name)
            s = np.array(R[name]["soak_series"]); ax[1].plot(s[:, 0]/60, (s[:, 2]-273.15)*1.8+32, label=name)
        for a in ax: a.axhline((MAT["CFRP_QI"]["Tmax"])*1.8+32, color="r", ls="--", lw=1)
        ax[0].set_xlabel("distance along engine [m]"); ax[0].set_ylabel("shell temp, flight M1.1 [F]"); ax[1].set_xlabel("minutes after shutdown"); ax[1].set_ylabel("shell temp, ground soak [F]"); ax[0].legend(fontsize=6)
        plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(OUT), "figures", "thermal.png"), dpi=110)
    except Exception as e: print(e)
    return res
if __name__ == "__main__": run()
