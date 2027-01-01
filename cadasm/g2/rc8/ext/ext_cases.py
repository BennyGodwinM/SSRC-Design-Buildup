"""Cases, bands, energy. usage: python3 ext_cases.py -> ext_cases.json, fig_ext_moment.png"""
import json, copy, numpy as np
import ext_load as E
tz = np.trapezoid
A = np.linspace(0, E.Th, 90)
def lo_hi(kind):
    c = copy.deepcopy(E.BASE)
    f = dict(lo=(0.8, 0.6, 0.8), hi=(1.2, 1.0, 1.2))[kind]
    for k in ("tube", "rod", "fork"): c[k]["cdn"] = f[0]*(1.0 if k != "fork" else 1.0)
    c["wheel"]["cd_tr"] = dict(lo=0.6, hi=1.1)[kind]; c["wheel"]["cd_ax"] = dict(lo=0.85, hi=1.2)[kind]
    c["fair_cd"] = dict(lo=0.10, hi=0.30)[kind]
    if kind == "hi":
        for k in ("brace", "torque_link"): c[k]["cda"] *= 1.5
    if kind == "lo":
        for k in ("brace", "torque_link"): c[k]["cda"] *= 0.5
    return c
ALPHA = {118: 12.0, 126: 11.0, 140: 9.0}
def curve(V, alpha=None, comp=E.BASE, kv=1.0, faired=False, fr=0.2, n=1.0, dalpha=0.0, beta=0.0):
    al = ALPHA.get(V, 9.0)-dalpha if alpha is None else alpha
    M = np.array([E.moment(V, al, a, comp=comp, kv=kv, faired=faired, beta_deg=beta)[0] for a in A])
    G = np.array([E.gravity(a, n=n) for a in A])          # + toward stow
    dem = np.maximum(0.0, M+G)+fr                         # torque the actuator must supply to extend (N m), friction always opposes
    return M, G, dem
def work(dem): return float(tz(dem, A))
out = {"stroke_deg": float(np.degrees(E.Th))}
rows = []
for faired in (False, True):
    for V in (118, 126, 140):
        r = dict(faired=faired, V_kt=V, alpha_deg=ALPHA[V])
        for lab, kw in (("best", dict()), ("lo", dict(comp=lo_hi("lo"), kv=0.92, dalpha=4.0, fr=0.1)), ("hi", dict(comp=lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))):
            M, G, dem = curve(V, faired=faired, **kw)
            r[lab] = dict(peak_aero_Nm=round(float(M.max()), 2), peak_demand_Nm=round(float(dem.max()), 2), W_J=round(work(dem), 2), W_margin125_J=round(1.25*work(dem), 2))
        rows.append(r)
out["rows"] = rows
# repo comparison: repo factor 1.52 raw model at 140 kt -> 2.29 J, repo unfaired 4.6 N m @150 kt
# energy available (PR 161): one X10 Pro 1.18 J, two 2.36 (+Bowden share -> 2.7), X12 combo 3.1
# extension speed limit: find V where 1.25*W = available, alpha(V) as table-interp
def vlim(avail, faired, lab="best", Vgrid=np.arange(60, 171, 2.0)):
    kw = dict(best={}, lo=dict(comp=lo_hi("lo"), kv=0.92, dalpha=4.0, fr=0.1), hi=dict(comp=lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[lab]
    ok = 0
    for V in Vgrid:
        al = min(12.0, 9.0*(140.0/V)**2) if V < 140 else 9.0*(140.0/V)**2
        M, G, dem = curve(V, alpha=al, faired=faired, **{k: v for k, v in kw.items() if k != "dalpha"})
        if 1.25*work(dem) <= avail: ok = V
    return float(ok)
out["vlim_kt"] = {}
for name, av in (("one_X10Pro_1.18J", 1.18), ("two_X10Pro_2.7J", 2.7), ("two_X10Pro+X12_3.1J", 3.1), ("servo_lossless_stall_1.63J", 1.63)):
    out["vlim_kt"][name] = {("faired" if f else "unfaired")+"_"+lab: vlim(av, f, lab) for f in (False, True) for lab in ("lo", "best", "hi")}
# sensitivities at 140 kt unfaired best
base = work(curve(140, faired=False)[2])
sens = {}
def w(**kw): return work(curve(140, faired=kw.pop("faired", False), **kw)[2])
sens["alpha 0 deg"] = w(alpha=0.0); sens["alpha 9 (base)"] = base; sens["alpha 12"] = w(alpha=12.0); sens["sideslip 5 deg"] = w(beta=5.0); sens["kv 0.9"] = w(kv=0.9); sens["kv 1.1"] = w(kv=1.1)
sens["friction 0.1"] = w(fr=0.1); sens["friction 0.3"] = w(fr=0.3); sens["n=0.7 (gravity helps less)"] = w(n=0.7); sens["n=1.3"] = w(n=1.3)
c2 = copy.deepcopy(E.BASE); c2["wheel"]["cd_tr"] = 0.6; c2["wheel"]["cd_ax"] = 0.85; sens["wheel Cd low"] = w(comp=c2)
c3 = copy.deepcopy(E.BASE); c3["wheel"]["cd_tr"] = 1.1; c3["wheel"]["cd_ax"] = 1.2; sens["wheel Cd high"] = w(comp=c3)
c4 = copy.deepcopy(E.BASE)
for k in ("tube", "rod"): c4[k]["cdn"] = 0.8
sens["leg Cd_n 0.8"] = w(comp=c4)
for k in ("tube", "rod"): c4[k]["cdn"] = 1.2
sens["leg Cd_n 1.2"] = w(comp=c4)
sens["faired leg (base)"] = w(faired=True)
out["sens_140kt_unfaired_W_J"] = {k: round(v, 2) for k, v in sens.items()}
# repo check: their demand() model work at 140 kt, k=1.52, 1.0
import sys; sys.path.insert(0, "../lock")
# ratio to repo: my faired best 140 vs repo 2.29 J
for f in (False, True):
    M, G, dem = curve(140, faired=f)
    out[("faired" if f else "unfaired")+"_140kt_profile"] = dict(deg=[round(float(np.degrees(a)), 1) for a in A[::6]], M_aero=[round(float(x), 2) for x in M[::6]], demand=[round(float(x), 2) for x in dem[::6]])
json.dump(out, open("ext_cases.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("rows", "vlim_kt", "sens_140kt_unfaired_W_J")}, indent=1))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for f, ls in ((False, "-"), (True, "--")):
    for V, c in ((118, "C2"), (126, "C0"), (140, "C3")):
        M, G, dem = curve(V, faired=f); ax[0].plot(np.degrees(A), dem, ls, color=c, label=f"{V} kt {'faired' if f else 'unfaired'}")
ax[0].axhline(1.03*0.72, color="k", lw=0.8); ax[0].text(2, 0.78, "X10 Pro derated 0.74 N m (no linkage gain)", fontsize=7)
ax[0].set_xlabel("leg angle from down stop (deg)"); ax[0].set_ylabel("extension torque about skew axis (N m)"); ax[0].legend(fontsize=6); ax[0].grid(alpha=0.3)
Vv = np.arange(80, 171, 5); 
for f, ls in ((False, "-"), (True, "--")):
    W = [work(curve(int(V), alpha=min(12.0, 9.0*(140/V)**2), faired=f)[2]) for V in Vv]; ax[1].plot(Vv, np.array(W)*1.25, ls, label="faired" if f else "unfaired")
for y, t in ((1.18, "one X10 Pro"), (2.7, "two X10 Pro"), (3.1, "two + X12")): ax[1].axhline(y, color="k", lw=0.6); ax[1].text(82, y+0.05, t, fontsize=7)
ax[1].set_xlabel("airspeed (kt)"); ax[1].set_ylabel("stroke energy x 1.25 (J)"); ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)
plt.tight_layout(); plt.savefig("fig_ext_moment.png", dpi=150)
