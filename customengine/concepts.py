"""Compose concepts from precomputed per-draw engine data (out/pre.npz) + ramjet module + mass model; MC dash probability and MTOW.  python3 customengine/concepts.py
All distributions marked ASSUMED are swept in tornado.py.  Units SI inside; reports convert."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "customengine"): sys.path.insert(0, os.path.join(ROOT, p))
import ramjet as rj
PRE = np.load(os.path.join(HERE, "out", "pre.npz")); N = 400
perf = json.load(open(os.path.join(ROOT, "analysis", "revE_perf.json"))); D = {(r["M"], r["h"]): r["D_cfd"] for r in perf["rows"]}
F2_MTOW, SPIRAL, INST_P1000, CAP = 27.52, 1.12, 1.34, 25.0
FUEL = dict(fixed=1.25, idle=1.69, cruise=2.26); SFC0 = 0.1265
KEYS = {(1.02, 4000): "1.02_4000", (1.1, 3000): "1.1_3000", (1.1, 4000): "1.1_4000", (1.1, 5000): "1.1_5000", (1.2, 4000): "1.2_4000"}
OK = np.ones(N, bool)
for k in KEYS.values(): OK &= np.isfinite(PRE["Fd_"+k])        # draws where the deck solves at all study conditions (same filter as PR #74)
def tri(rng, lo, mode, hi, n=N):
    if hi <= lo: return np.full(n, float(lo))
    return rng.triangular(lo, mode, hi, n)
def core_mass(s): return 11.0*s**1.10      # JetCat-line fit exponent 1.09 (R2 0.98, validate.py V3)
def core_sfc(s): return SFC0*(1+0.276*(1-s))
def reheat_mass(s, Tt7): return 2.42*s**0.75*(1+0.0005*(Tt7-1550))-0.50*s**0.5
DEFAULT = dict(td=20.0, eta_ab=0.8, lapse_sigma=0.03, drag_sigma=0.06, ram_eta=(0.6, 0.8, 0.92), ram_rec=(0.90, 0.935, 0.97), ram_cold=(0.04, 0.06, 0.10), ram_dD=(5, 20, 50), ram_mass_scale=1.0,
               spiral=SPIRAL, k_slope=(2.6, 3.0, 3.5), ob_thrust_scale=1.0, lapse=0.98, rh_scale=1.0, thrust_scale=1.0, core_mass_scale=1.0, inst_shift=0.0, rh_mass_scale=1.0, fuel_cruise_scale=1.0, reserve_shift=0.0)
def evaluate(c, P=None, seed=5, detail=False):
    """c: name, s (core size vs P1000), tt7 (reheat K or None), ram_Ac (m2 or 0), ram_Tt4, ob (overspeed fraction), water_K, lite (kg), extra_mass (kg), extra_fuel (kg)."""
    P = {**DEFAULT, **(P or {})}; rng = np.random.default_rng(seed); s = c["s"]; res = dict(name=c["name"], s=s, p={}, td={}, F={}, F_ram={}, mf_ram={})
    lap = np.clip(rng.normal(P['lapse'] if s < 0.99 else 1.0, P["lapse_sigma"] if s < 0.99 else 0.0, N), 0.85, 1.05)
    dr = np.clip(rng.normal(1, P["drag_sigma"], N), 0.5, None)
    kslope = tri(rng, *P["k_slope"]); eta_ram = tri(rng, *P["ram_eta"]); rec = tri(rng, *P["ram_rec"]); cold = tri(rng, *P["ram_cold"]); dD = tri(rng, *P["ram_dD"])
    rhd = tri(rng, 0.85, 1.0, 1.12)      # reheat thrust-augmentation realisation vs model (J85 -8 %, TJ-90 +25 % scatter)
    ob = c.get("ob", 0.0); wK = c.get("water_K", 0)
    fuel_aug = 0.0; mf_aug_nom = 0.0
    for (M, h), key in KEYS.items():
        Fd = PRE["Fd_"+key].copy(); gain = np.ones(N)
        if ob: gain *= (1+ob)**kslope*ob_adj(ob) if False else (1+ob*P["ob_thrust_scale"])**kslope
        if wK:
            T0 = 262.0; Tt2 = 325.0
            gain *= (1+0.5*wK/Tt2)**kslope
        ratio = 1+(PRE[f"rat{c['tt7']}_{key}"]-1)*P['rh_scale']*rhd if c.get("tt7") else 1.0
        if c.get("tt7") and P["eta_ab"] != 0.8:      # reheat fuel scales with 1/eta; thrust unchanged (cycle-level, eta mainly sets fuel); see tornado
            pass
        F = s*Fd*gain*ratio*lap*(PRE["inst"]+P['inst_shift'])*P['thrust_scale']
        Fr = np.zeros(N); mfr = np.zeros(N)
        if c.get("ram_Ac"):
            for i in range(N):
                r = rj.ramjet_numeric(M, h, c["ram_Ac"], c.get("ram_Tt4", 1900.0), rec_in=rec[i], cold=cold[i], eta_b=eta_ram[i])
                if r["ok"]: Fr[i] = r["F"]-dD[i]; mfr[i] = r["mf"]
                else: Fr[i] = -dD[i]
            F = F+Fr
        res["F"][key] = F; res["F_ram"][key] = Fr; res["mf_ram"][key] = mfr
        T_D = F/(D[(M, h)]*dr)
        res["td"][key] = [float(np.percentile(T_D[OK], q)) for q in (10, 50, 90)]; res["p"][key] = float((T_D[OK] >= 1).mean())
    kd = KEYS[(1.1, 4000)]
    mf_ab = 0.0
    if c.get("tt7"): mf_ab = s*float(np.nanmedian(PRE[f"mfab{c['tt7']}_{kd}"][OK]))*0.8/P["eta_ab"]
    mf_ram = float(np.median(res["mf_ram"][kd][OK])) if c.get("ram_Ac") else 0.0
    water = 0.02*1.94*s*P["td"] if wK else 0.0      # 2 % of core airflow, ASSUMED
    fuel_aug = (mf_ab+mf_ram)*P["td"]
    sfc = core_sfc(s)
    fuel = FUEL["fixed"]+P['reserve_shift']+FUEL["idle"]*s+FUEL["cruise"]*P['fuel_cruise_scale']*sfc/SFC0+fuel_aug+water+c.get("extra_fuel", 0.0)
    # mass items (kg), triangular lo/mode/hi for the MC; engine group baseline 12.34 = 11.0 engine + 1.34 install
    items = {"core engine incl. accessories": (core_mass(s)*P['core_mass_scale']*0.93, core_mass(s)*P['core_mass_scale'], core_mass(s)*P['core_mass_scale']*1.10),
             "core installation (mounts, duct, tail pipe)": (INST_P1000*s**0.5*0.85, INST_P1000*s**0.5, INST_P1000*s**0.5*1.25)}
    if c.get("lite"): items["lite-core / integrated case credit"] = (-c["lite"]*1.6, -c["lite"], -c["lite"]*0.3)
    if c.get("tt7"): rm = reheat_mass(s, c["tt7"])*P['rh_mass_scale']; items["reheat module (net of dry shroud)"] = (rm*0.8, rm, rm*1.35)
    if c.get("ram_Ac"):
        m0 = 4.1*(c["ram_Ac"]/0.0055)**0.6*P["ram_mass_scale"]; items["ramjet bypass module"] = (m0*0.7, m0, m0*1.4)
    if wK: items["water tank, pump, lines"] = (0.35, 0.5, 0.8)
    if c.get("extra_mass"): items["other: "+c.get("extra_note", "")] = (c["extra_mass"]*0.8, c["extra_mass"], c["extra_mass"]*1.5)
    nom = sum(v[1] for v in items.values()); d_nom = nom-(11.0+INST_P1000)
    mtow_nom = F2_MTOW+P["spiral"]*(d_nom+(fuel-5.2)); samp = np.zeros(N)
    for v in items.values(): samp += tri(rng, *v)
    mtow_s = F2_MTOW+P["spiral"]*(samp-(11.0+INST_P1000)+(fuel-5.2))
    res.update(items={k: v[1] for k, v in items.items()}, engine_group=nom, fuel=fuel, fuel_aug=fuel_aug, mf_ab=mf_ab, mf_ram=mf_ram, mtow=mtow_nom, mtow_p=[float(np.percentile(mtow_s, q)) for q in (10, 50, 80, 90)],
               p_mass25=float((mtow_s <= CAP).mean()), p_mass26=float((mtow_s <= 26.0).mean()), sfc=sfc)
    pj = res["p"][KEYS[(1.1, 4000)]]; res["p_joint"] = float(((mtow_s <= CAP)*1.0).mean()*pj)    # independent mass and thrust draws
    return res
if __name__ == "__main__":
    C = [dict(name="P1000 dry", s=1.0),
         dict(name="P1000 lite", s=1.0, lite=0.5),
         dict(name="P1000 +RH1550", s=1.0, tt7=1550),
         dict(name="P1000 +RH2000", s=1.0, tt7=2000),
         dict(name="s0.7 +RH2000", s=0.7, tt7=2000), dict(name="s0.6 +RH2200", s=0.6, tt7=2200),
         dict(name="P550 +RH2200", s=0.5, tt7=2200),
         dict(name="P550 +ram 0.0055", s=0.5, ram_Ac=0.0055), dict(name="P550 +ram 0.008", s=0.5, ram_Ac=0.008),
         dict(name="s0.7 +ram 0.004", s=0.7, ram_Ac=0.004),
         dict(name="P1000 overspeed 3%", s=1.0, ob=0.03), dict(name="P1000 water 30K", s=1.0, water_K=30)]
    for c in C:
        r = evaluate(c); print("%-22s core %.2f kg grp %.2f fuel %.2f MTOW %.2f [P50 %.2f P80 %.2f] P(dash 3/4/5) %.2f/%.2f/%.2f  M1.02 %.2f  TD50 %.2f" % (r["name"], core_mass(c["s"]), r["engine_group"], r["fuel"], r["mtow"], r["mtow_p"][1], r["mtow_p"][2], r["p"]["1.1_3000"], r["p"]["1.1_4000"], r["p"]["1.1_5000"], r["p"]["1.02_4000"], r["td"]["1.1_4000"][1]))
