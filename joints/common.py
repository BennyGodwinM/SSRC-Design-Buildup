"""Shared helpers for the joints / hot-zone fittings workstream: materials, CalculiX runner, .dat parser, von Mises.
All SI internally; reports convert (US units first).  Material data cited per entry; ASSUMED values are flagged and carried to open_items."""
import os, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FE = os.path.join(HERE, "fe"); OUT = os.path.join(HERE, "out"); FIG = os.path.join(HERE, "figs")
for d in (FE, OUT, FIG): os.makedirs(d, exist_ok=True)
ULT = 1.5
# E,G [Pa], nu, rho, cte [1/K], k [W/mK], cp [J/kgK], allowables [Pa]
M = {
 "CFRP_QI": dict(E=50e9, nu=0.3, rho=1550, cte=2.5e-6, k=0.7, cp=900, Ft=350e6, Fc=300e6, Fs=90e6, Fbr=450e6*0.55, T=126.0, src="fus_core.MAT (HexPly 8552, QI knock-down ASSUMED); T limit = wet Tg 154 C - 28 C"),
 "BMI_QI":  dict(E=52e9, nu=0.3, rho=1600, cte=2.5e-6, k=0.7, cp=900, Ft=330e6, Fc=280e6, Fs=85e6, Fbr=450e6*0.55, T=232.0, src="Solvay/Cytec 5250-4 class BMI quasi-iso, service ~232 C ASSUMED (datasheet check pending)"),
 "AL7075":  dict(E=71.7e9, nu=0.33, rho=2810, cte=23.4e-6, k=130, cp=960, Ft=462e6, Fc=462e6, Fs=270e6, Fbr=800e6, T=120.0, src="MMPDS-typical 7075-T6 (Fty 455-462 MPa)"),
 "TI64":    dict(E=110e9, nu=0.31, rho=4430, cte=8.9e-6, k=6.7, cp=526, Ft=825e6, Fc=825e6, Fs=480e6, Fbr=1400e6, T=315.0, src="Ti-6Al-4V annealed (MMPDS-class); Fty 825 MPa, Fbru(e/D 2) 1400 MPa ASSUMED"),
 "IN625":   dict(E=205e9, nu=0.31, rho=8440, cte=12.8e-6, k=9.8, cp=410, Ft=415e6, Fc=415e6, Fs=240e6, Fbr=700e6, T=650.0, src="Inconel 625 annealed sheet typical (Special Metals)"),
 "A286":    dict(E=201e9, nu=0.31, rho=7900, cte=17.6e-6, k=23.8, cp=460, Ft=1000e6, Fc=1000e6, Fs=620e6, Fbr=1500e6, T=650.0, src="A-286 fastener class: Ftu ~1000 MPa, Fsu 620 MPa (as wingstruct/params_ws.json)"),
 "POLYIMIDE": dict(E=3.1e9, nu=0.41, rho=1430, cte=54e-6, k=0.35, cp=1130, Ft=86e6, Fc=130e6, Fs=60e6, Fbr=130e6*0.5, T=288.0, src="DuPont Vespel SP-1 class (k 0.35 W/mK, E 3.1 GPa, comp. yield ~130 MPa at RT, falls ~50 % at 260 C -> x0.5 used); ASSUMED vendor check"),
 "STEEL_PIN": dict(E=200e9, nu=0.3, rho=7800, cte=11e-6, k=40, cp=480, Ft=1200e6, Fc=1200e6, Fs=700e6, Fbr=1500e6, T=300.0, src="hardened steel pin class ASSUMED"),
}
def vm(s):
    """s: (...,6) sxx syy szz sxy sxz syz"""
    s = np.asarray(s, float); a, b, c, d, e, f = [s[..., i] for i in range(6)]
    return np.sqrt(0.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(d*d+e*e+f*f))
def princ(s):
    s = np.asarray(s, float).reshape(-1, 6); out = []
    for a, b, c, d, e, f in s:
        out.append(np.linalg.eigvalsh(np.array([[a, d, e], [d, b, f], [e, f, c]])))
    return np.array(out)
def run_ccx(job, cwd=FE, timeout=1700, threads=4):
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUILIBRIUM=str(threads))
    r = subprocess.run(["ccx", "-i", job.replace(".inp", "")], cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    tail = r.stdout[-1500:]
    if "ERROR" in r.stdout and "Job finished" not in r.stdout: raise RuntimeError(f"ccx {job}: {tail}")
    return r.stdout
def parse_dat(path):
    """-> dict[(kind,setname)] = ndarray rows. kind in disp,stress,temp,force,strain, eigen..."""
    res = {}; cur = None; rows = []
    def flush():
        if cur is not None and rows: res.setdefault(cur, []).extend(rows)
    for ln in open(path):
        m = re.match(r"\s*(displacements|stresses|temperatures|forces|total force|strains).*for set (\S+)", ln)
        if m:
            flush(); rows = []; cur = (m.group(1), m.group(2)); continue
        if re.match(r"\s*(E I G E N|B U C K L I N G|MODE NO)", ln): flush(); rows = []; cur = ("eig", "all"); continue
        t = ln.split()
        if cur and t and re.match(r"^-?\d+$", t[0]):
            try: rows.append([float(x) for x in t if re.match(r"^-?[\d.]+(E[+-]?\d+)?$", x, re.I)])
            except ValueError: pass
    flush(); return {k: np.array(v) for k, v in res.items()}
def buckling_factors(txt_path):
    f = []; on = False
    for ln in open(txt_path):
        if "B U C K L I N G" in ln.upper() or "BUCKLING FACTOR" in ln.upper(): on = True; continue
        if on:
            t = ln.split()
            if len(t) >= 2 and re.match(r"^\d+$", t[0]):
                try: f.append(float(t[1]))
                except ValueError: pass
            elif f and not t: break
    return f
def us(v, kind):
    """SI -> US-customary string pair"""
    if kind == "N": return f"{v*0.224809:.0f} lbf ({v:.0f} N)"
    if kind == "MPa": return f"{v*0.145038:.1f} ksi ({v:.0f} MPa)"
    if kind == "mm": return f"{v/25.4:.3f} in ({v:.1f} mm)"
    if kind == "C": return f"{v*1.8+32:.0f} F ({v:.0f} C)"
    if kind == "kg": return f"{v*2.20462:.3f} lb ({v:.3f} kg)"
    if kind == "Nm": return f"{v*0.737562:.0f} lbf-ft ({v:.0f} N m)"
    return str(v)
