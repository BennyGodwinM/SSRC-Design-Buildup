"""Facts: every number quoted in prose comes from here, read from workstream outputs. {{key}} in content/*.md resolves to a US(SI) string.
Add a fact by adding one row to F. Never type a model number into content by hand."""
import json, re, os
from . import refs
KG, N, M, MS = 2.2046226218, 0.2248089431, 3.280839895, 1.943844492
_cache = {}
def js(ref):
    if ref not in _cache:
        t = refs.read(ref); _cache[ref] = json.loads(t) if t else None
    return _cache[ref]
def dig(d, p):
    parts = p.split(".")
    if not parts or parts == [""]: return d
    if d is None: return None
    if isinstance(d, list):
        try: return dig(d[int(parts[0])], ".".join(parts[1:]))
        except (ValueError, IndexError): return None
    if isinstance(d, dict):
        for i in range(len(parts), 0, -1):
            k = ".".join(parts[:i])
            if k in d: return dig(d[k], ".".join(parts[i:]))
    return None
# key: (file ref, dotted path, kind, digits)   kinds: kg lb N->lbf, kt, pct (fraction), x plain, m (m->ft), pctv (already %)
_T = {
 "mass.total":      ("base:analysis/{R}_budget.json", "total_kg", "kg", 2),
 "mass.growth":     ("base:analysis/{R}_budget.json", "growth_kg", "kg", 2),
 "mass.margin":     ("base:analysis/{R}_budget.json", "margin_after_growth_kg", "kg", 2),
 "mass.mc_p10":     ("base:analysis/{R}_mc_sens.json", "mtow.p10", "kg", 2),
 "mass.mc_p50":     ("base:analysis/{R}_mc_sens.json", "mtow.p50", "kg", 2),
 "mass.mc_p80":     ("base:analysis/{R}_mc_sens.json", "mtow.p80", "kg", 2),
 "mass.mc_p90":     ("base:analysis/{R}_mc_sens.json", "mtow.p90", "kg", 2),
 "mass.p_le25":     ("base:analysis/{R}_mc_sens.json", "mtow.p_le_25", "pct", 2),
 "mass.p_le26":     ("base:analysis/{R}_mc_sens.json", "mtow.p_le_26", "pct", 1),
 "mass.mc_n":       ("base:analysis/{R}_mc_sens.json", "n", "int", 0),
 "mass.engine":     ("base:analysis/{R}_budget.json", "groups.0.kg", "kg", 2),
 "mass.ladder0":    ("base:analysis/revF_ladder.json", "ladder.0.mass_kg", "kg", 2),
 "gear.bill":       ("base:analysis/{R}_budget.json", "groups.4.kg", "kg", 2),
 "mass.dash":       ("base:analysis/{R}_perf.json", "mass_dash", "kg", 2),
 "mass.eval":       ("base:analysis/{R}_eval.json", "mass", "kg", 2),
 "td.base_4km":     ("base:analysis/{R}_mc_sens.json", "td_base_4km_M1p1", "x", 2),
 "app.kt":          ("base:analysis/{R}_mc_sens.json", "approach_base_kt", "kt", 0),
 "land.vs":         ("base:analysis/{R}_eval.json", "landing.Vs_kt", "kt", 0),
 "land.vapp":       ("base:analysis/{R}_eval.json", "landing.Vapp_kt", "kt", 0),
 "land.vtd":        ("base:analysis/{R}_eval.json", "landing.Vtd_kt", "kt", 0),
 "land.clmax":      ("base:analysis/{R}_eval.json", "landing.CLmax_trim", "x", 2),
 "geom.wing_area":  ("base:analysis/{R}_eval.json", "geom.wing_area", "m2", 2),
 "geom.span":       ("base:analysis/{R}_eval.json", "geom.span", "m", 2),
 "geom.ar":         ("base:analysis/{R}_eval.json", "geom.ar", "x", 2),
 "geom.canard":     ("base:analysis/{R}_eval.json", "geom.canard.area", "m2", 3),
 "geom.fin":        ("base:analysis/{R}_eval.json", "fin_area", "m2", 2),
 "geom.xcg":        ("base:analysis/{R}_eval.json", "x_cg", "m", 2),
 "flutter.min":     ("base:analysis/{R}_eval.json", "flutter.min_ratio", "x", 2),
 "mc.pboom3":       ("base:analysis/revF2_mc.json", "3000.P_boom", "pct", 0),
 "mc.pboom4":       ("base:analysis/revF2_mc.json", "4000.P_boom", "pct", 0),
 "mc.pboom5":       ("base:analysis/revF2_mc.json", "5000.P_boom", "pct", 0),
 "fuel.tank":       ("base:analysis/{R}_closure.json", "fuel_kg", "kg", 2),
 "gear.xm":         ("gear:gear_f/out/geom_f.json", "chosen.xm", "m", 2),
 "gear.xn":         ("gear:gear_f/out/geom_f.json", "chosen.xn", "m", 2),
 "gear.H":          ("gear:gear_f/out/geom_f.json", "chosen.H", "m", 2),
 "gear.ym":         ("gear:gear_f/out/geom_f.json", "chosen.ym", "m", 2),
 "gear.tipback":    ("gear:gear_f/out/geom_f.json", "chosen.tipback", "deg", 0),
 "gear.turn":       ("gear:gear_f/out/geom_f.json", "chosen.turn", "deg", 0),
 "gear.ts_body":    ("gear:gear_f/out/geom_f.json", "chosen.ts_body", "deg", 1),
 "gear.nose_min":   ("gear:gear_f/out/geom_f.json", "chosen.nose_min", "pct", 0),
 "gear.nose_max":   ("gear:gear_f/out/geom_f.json", "chosen.nose_max", "pct", 0),
 "gear.vtd":        ("gear:gear_f/out/mass_f.json", "landing_nochute.V_td", "ms", 0),
 "gear.roll":       ("gear:gear_f/out/mass_f.json", "landing_nochute.roll", "m", 0),
 "gear.ebrake":     ("gear:gear_f/out/mass_f.json", "landing_nochute.E_brake_J", "kj", 0),
 "gear.decel":      ("gear:gear_f/out/mass_f.json", "landing_nochute.peak_decel_g", "x", 2),
 "fuel.cap_rule":   ("base:analysis/revF_ladder.json", "rule_kg", "kg", 1),
}
for _h in (3000, 4000, 5000, 6000):
    for _i, _M in enumerate((1.02, 1.1, 1.2)):
        _r = {3000: 0, 4000: 3, 5000: 6, 6000: 9}[_h] + _i; _k = f"h{_h//1000}.m{str(_M).replace('.', 'p')}"
        _T["td." + _k] = ("base:analysis/{R}_perf.json", f"rows.{_r}.TD_cfd", "x", 2)
        _T["tdm." + _k] = ("base:analysis/{R}_perf.json", f"rows.{_r}.TD_model", "x", 2)
        _T["T." + _k] = ("base:analysis/{R}_perf.json", f"rows.{_r}.T", "N", 0)
        _T["D." + _k] = ("base:analysis/{R}_perf.json", f"rows.{_r}.D_cfd", "N", 0)
        _T["pr." + _k] = ("base:analysis/{R}_perf.json", f"rows.{_r}.P_TD_ge_1", "pct", 0)
# ---- revision switch: SSRC_PKG_FACTS=F2|G0|G1|G2 (default G2, PROVISIONAL) picks the active baseline ({{key}}). Always available: {{f2.key}} (Rev F.2), {{g0.key}} (Rev G.0), {{g1.key}} (Rev G.1), {{g2.key}} (Rev G.2 provisional) ----
_raw = os.environ.get("SSRC_PKG_FACTS", "G2").upper().replace(".", "")
PKG_REV = {"G": "G0"}.get(_raw, _raw)
if PKG_REV not in ("F2", "G0", "G1", "G2"): raise SystemExit("SSRC_PKG_FACTS must be F2, G0, G1 or G2")
IS_G = PKG_REV in ("G0", "G1", "G2")
PFX = {"F2": "revF2", "G0": "revG", "G1": "revG1", "G2": "revG2"}[PKG_REV]; PARAMS = {"F2": "base:params/ssrc1_revF2.json", "G0": "base:params/ssrc1_revG.json", "G1": "base:params/ssrc1_revG1.json", "G2": "base:params/ssrc1_revG2.json"}[PKG_REV]
REV_LABEL = {"F2": "Rev F.2", "G0": "Rev G.0", "G1": "Rev G.1", "G2": "Rev G.2 rc8"}[PKG_REV]
def _exists(ref):
    a, _, p = ref.partition(":"); return a != "base" or os.path.exists(os.path.join(refs.ROOT, p))
FALLBACK = []   # keys that fall back to the Rev G.1 file because the Rev G.2 file does not exist yet (G.2 active only)
def _set(prefix, R): return {prefix + k: (v[0].replace("{R}", R), *v[1:]) for k, v in _T.items() if "{R}" in v[0] and _exists(v[0].replace("{R}", R))}
F = {}
for _k, _v in _T.items():
    _r = _v[0].replace("{R}", PFX)
    if PKG_REV == "G2" and "{R}" in _v[0] and not _exists(_r): _r = _v[0].replace("{R}", "revG1"); FALLBACK.append(_k)
    F[_k] = (_r, *_v[1:])
for _p, _R in (("f2.", "revF2"), ("g0.", "revG"), ("g1.", "revG1"), ("g2.", "revG2")): F.update(_set(_p, _R))
F.update({"f2." + k: v for k, v in _T.items() if "{R}" not in v[0] and k.startswith("mc.")})
# Reconciled mass basis (docs/revG/MASS_BASIS.md, revG2/mass_basis.py): basis F = lumpy growth with mean = project policy. Active in G.1: mass.mc_* and mass.p_le25 read basis F.
_MB = "base:revG2/out/mass_basis.json"
for _b, _n in (("A", "A_closure_flat0.77"), ("B", "B_mc_asis"), ("C", "C_mc_fixed"), ("D", "D_policy_growth"), ("E", "E_half_policy"), ("F", "F_lumpy_policy_mean")):
    for _q, _k, _kind in (("p50", "p50", "kg"), ("mean", "mean", "kg"), ("p10", "p10", "kg"), ("p80", "p80", "kg"), ("p90", "p90", "kg"), ("p_le25", "p_le_25", "pct"), ("p_le26", "p_le_26", "pct")):
        F[f"mb.{_b}.{_q}"] = (_MB, f"bases.{_n}.{_k}", _kind, 0 if _kind == "pct" else 2)
F["mb.growth"] = (_MB, "policy_growth", "kg", 2); F["mb.bill"] = (_MB, "bill", "kg", 2); F["mb.sigma"] = (_MB, "row_sigma", "kg", 2); F["mb.contingency"] = (_MB, "contingency", "kg", 2)
F["mb.putback"] = (_MB, "expected_shortfall.asis", "kg", 2); F["mb.putback_fixed"] = (_MB, "expected_shortfall.fixed", "kg", 2)
for _g in ("0.00", "0.50", "0.77", "1.00", "1.25", "1.50", "1.74", "2.00"): F["mb.pgrowth." + _g.replace(".", "p")] = (_MB, f"p_le_25_vs_growth_mean.{_g}", "pct", 0)
for _i, _c in enumerate(("bill", "fins", "shell", "g2cand", "m5", "tank50", "tank45")):   # joint_table row order; row "G.2 candidate" sits at index 3 since the Rev G.2 merge
    F[f"gj.{_c}.shift"] = (_MB, f"joint_table.{_i}.shift_kg", "kg", 2); F[f"gj.{_c}.p50"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.p50", "kg", 2); F[f"gj.{_c}.pmass"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.p_mass", "pct", 0)
    for _j, _r in enumerate(("none", "mid", "full")):
        F[f"gj.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.joint.{_j}", "pct", 0)   # joint with dash at M1.05, 8 km, basis F
        F[f"gjA.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.A_closure_flat0.77.joint.{_j}", "pct", 0)   # retired basis A, kept for comparison
        F[f"gjD.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.D_policy_growth.joint.{_j}", "pct", 0)
        F[f"gd.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.dash.{_j}", "pct", 0)                       # P(dash) M1.05 at 8 km, Reynolds-index loss none/mid/full
for _p in (("", "g1.") if PKG_REV == "G1" else ("g1.",)):
    if True:
        for _q, _k in (("mass.mc_p10", "p10"), ("mass.mc_p50", "p50"), ("mass.mc_p80", "p80"), ("mass.mc_p90", "p90"), ("mass.p_le25", "p_le25"), ("mass.p_le26", "p_le26")): F[_p + _q] = F["mb.F." + _k]
# ---- Rev G.2 (PROVISIONAL): revG2/out/g2_mc.json (revG2/g2_mc.py), docs/revG/REV_G2_PROVISIONAL.md. Basis F = lumpy growth. 'lit:' rows are hand-typed from a document or the coordinator and labelled where used ----
_G2 = "base:revG2/out/g2_mc.json"
for _k, _p, _kind, _nd in (("mass.total", "bill", "kg", 2), ("mass.bill_exc01", "bill_ex_C01", "kg", 2), ("mass.growth", "policy_growth", "kg", 2), ("mass.margin", "margin_after_growth", "kg", 2),
                           ("mass.mc_p10", "bases.F_lumpy.p10", "kg", 2), ("mass.mc_p50", "bases.F_lumpy.p50", "kg", 2), ("mass.mc_p80", "bases.F_lumpy.p80", "kg", 2), ("mass.mc_p90", "bases.F_lumpy.p90", "kg", 2),
                           ("mass.p_le25", "bases.F_lumpy.p_le_25", "pct", 0), ("mass.p_le26", "bases.F_lumpy.p_le_26", "pct", 0),
                           ("mbD.p50", "bases.D_policy.p50", "kg", 2), ("mbD.p_le25", "bases.D_policy.p_le_25", "pct", 0), ("mbA.p50", "bases.A_flat0.77.p50", "kg", 2), ("mbA.p_le25", "bases.A_flat0.77.p_le_25", "pct", 0),
                           ("factor.flame", "factors.flame", "x", 2), ("factor.wall", "factors.wall", "x", 2), ("factor.eff", "factors.eff", "x", 2)):
    F["g2." + _k] = (_G2, _p, _kind, _nd)
for _j, _r in enumerate(("none", "mid", "full")):
    F[f"g2.gd.{_r}"] = (_G2, f"dash.{_j}", "pct", 0)                                   # P(dash) M1.05, 8 km, Reynolds-index loss none/mid/full
    F[f"g2.gjmd.{_r}"] = (_G2, f"bases.F_lumpy.joint_mass_dash.{_j}", "pct", 0)         # mass x dash, basis F
    F[f"g2.gj.{_r}"] = (_G2, f"bases.F_lumpy.joint_all.{_j}", "pct", 0)                 # mass x dash x flame x wall x efficiency, basis F
    F[f"g2.gjD.{_r}"] = (_G2, f"bases.D_policy.joint_all.{_j}", "pct", 0); F[f"g2.gjA.{_r}"] = (_G2, f"bases.A_flat0.77.joint_all.{_j}", "pct", 0)
F["g2.tank"] = ("lit:", "5.0", "kg", 1); F["g2.module"] = ("lit:", "3.025", "kg", 2)      # hand-typed: REV_G2_PROVISIONAL.md
F["g2.fuel.p50"] = ("lit:", "4.7", "kg", 1); F["g2.fuel.p90"] = ("lit:", "5.0", "kg", 1); F["g2.fuel.p99"] = ("lit:", "5.1", "kg", 1)   # hand-typed: six-DOF fuel Monte-Carlo (coordinator), 8 km
F["g2.qcap"] = ("lit:", "28", "kpa", 0)
# G.1 comparison copies of the revision-independent probability keys (G.1 dash / joint / mass basis come from revG2/out/mass_basis.json, G.1 bill)
if PKG_REV == "G2":
    for _k in [k for k in F if k.startswith("g2.") and k[3:] in ("mass.total", "mass.bill_exc01", "mass.growth", "mass.margin", "mass.mc_p10", "mass.mc_p50", "mass.mc_p80", "mass.mc_p90", "mass.p_le25", "mass.p_le26")]: F[_k[3:]] = F[_k]
    for _r in ("none", "mid", "full"): F[f"gd.bill.{_r}"] = F[f"g2.gd.{_r}"]; F[f"gj.bill.{_r}"] = F[f"g2.gj.{_r}"]
    F["fuel.tank"] = F["g2.tank"]

# ---- Rev G.2 rc2c (CURRENT BASELINE): revG2/out/rc2.json (revG2/rc2.py), docs/revG/REV_G2_RC2.md. g2c.* always available in G2 mode; active keys (mass.*, fuel.tank) point here.
# Two mass bases: policy F (growth mean 1.67 kg) and audited (1.09 kg). Dash: M1.05 at 8/9 km, config A = 6 % rating, B = R-lite (8 % for the dash seconds + nozzle Cv), Reynolds none/mid/full. Joint includes flame 0.85, wall 0.99, eff 0.92.
_RC = "base:revG2/out/rc2.json"   # dash and joint: rc2c run, history (withdrawn drag basis)
_RC4 = "base:revG2/out/rc7_headline.json"   # mass side (bill, growth, P50) from rc7 (G2G); name kept
_R4 = "base:revG2/out/rc4.json"       # rc4 history
if PKG_REV == "G2":
    F["g2c.bill"] = (_RC4, "bill_ex_C01", "kg", 2)
    for _b, _n in (("pol", "policy_F"), ("aud", "audited")):
        for _k, _p, _kind, _nd in (("growth", "growth", "kg", 2), ("p50", "p50", "kg", 2), ("p80", "p80", "kg", 2), ("p_le25", "p_le_25", "pct", 0)): F[f"g2c.{_b}.{_k}"] = (_RC4, f"mass.{_n}.{_p}", _kind, _nd)
    F["g2c.D8"] = (_RC, "D.8000", "N", 0); F["g2c.D9"] = (_RC, "D.9000", "N", 0)
    for _hi, _h in enumerate((8, 9)):
        for _ci, _c in enumerate(("a", "b")):
            for _ri, _r in enumerate(("none", "mid", "full")):
                _i = _hi*6 + _ci*3 + _ri; F[f"g2c.dash.{_c}.h{_h}.{_r}"] = (_RC, f"dash.{_i}.dash", "pct", 0); F[f"g2c.td.{_c}.h{_h}.{_r}"] = (_RC, f"dash.{_i}.TD", "x", 2); F[f"g2c.F.{_c}.h{_h}.{_r}"] = (_RC, f"dash.{_i}.F_med", "N", 0)
                for _bi, _b in enumerate(("pol", "aud")): F[f"g2c.joint.{_c}.h{_h}.{_r}.{_b}"] = (_RC, f"joint.{_hi*12 + _ci*6 + _ri*2 + _bi}.joint", "pct", 0)
    for _ci, _c in enumerate(("a", "b", "b2")):
        for _ri, _r in enumerate(("none", "mid", "full")):
            F[f"rc4.dash.{_c}.{_r}"] = (_R4, f"dash.{_ci*3+_ri}.dash", "pct", 0)
            for _bi, _b in enumerate(("pol", "aud")): F[f"rc4.joint.{_c}.{_r}.{_b}"] = (_R4, f"joint.{_ci*6+_ri*2+_bi}.joint", "pct", 0)
    F["rc4.kBE"] = (_R4, "dash.0.kBE", "x", 2)
    for _tag, _f in (("k10", "rc7_headline"), ("k11", "rc5_k11"), ("k124", "rc5_k124")):
        for _ci, _c in enumerate(("a", "b")):
            for _ri, _r in enumerate(("none", "mid", "full")):
                F[f"rc5.dash.{_tag}.{_c}.{_r}"] = (f"base:revG2/out/{_f}.json", f"dash.{_ci*3+_ri}.dash", "pct", 0)
                for _bi, _b in enumerate(("pol", "aud")):
                    if _tag == "k10": F[f"rc5.joint.{_tag}.{_c}.{_r}.{_b}"] = (f"base:revG2/out/{_f}.json", f"joint.{_ci*6+_ri*2+_bi}.joint", "pct", 0)
                    else: F[f"rc5.joint.{_tag}.{_c}.{_r}.{_b}"] = ("calc+:", f"rc5.dash.{_tag}.{_c}.{_r}*g2c.{_b}.p_le25*0.7746", "pct", 0)   # dash from the rc5 drag sweep file x rc7 mass x flame 0.85 wall 0.99 eff 0.92
    # ---- Rev G.2 rc8 (G2H) overrides: typed from docs/revG/REV_G2_RC8_GEAR.md "REBOOKING 16:00Z" (lit rows, labelled). The rc7 files stay the source for everything not overridden here.
    F["rc8.bill"] = ("lit:", "23.179", "kg", 3)
    F["g2c.pol.p50"] = ("lit:", "24.19", "kg", 2); F["g2c.aud.p50"] = ("lit:", "23.59", "kg", 2); F["g2c.pol.p_le25"] = ("lit:", "0.76", "pct", 0); F["g2c.aud.p_le25"] = ("lit:", "0.93", "pct", 0)
    F["rc5.dash.k10.a.mid"] = ("lit:", "0.997", "pct", 0)   # six-DOF 24/24 at DRAGN 30; rc5 99.7 %
    F["rc5.joint.k10.a.mid.pol"] = ("lit:", "0.59", "pct", 0); F["rc5.joint.k10.a.mid.aud"] = ("lit:", "0.72", "pct", 0)
    F["rc8.gear_drag_cfd"] = ("lit:", "12.6", "N", 1); F["rc8.gear_drag_book"] = ("lit:", "20", "N", 0); F["rc8.trim_drag"] = ("lit:", "5.6", "N", 1)
    F["rc8.dCL_m"] = ("lit:", "-0.031", "x", 3); F["rc8.dCm_m"] = ("lit:", "0.0062", "x", 4); F["rc8.dCL_ls"] = ("lit:", "-0.0279", "x", 4); F["rc8.dCm_ls"] = ("lit:", "0.0128", "x", 4); F["rc8.dCL_ls10"] = ("lit:", "-0.0308", "x", 4); F["rc8.dCm_ls10"] = ("lit:", "0.0195", "x", 4)
    F["rc8.cost_p50"] = ("lit:", "305", "x", 0); F["rc8.cost_p80"] = ("lit:", "340", "x", 0)
    for _c in ("a", "b"):
        for _r in ("none", "mid", "full"):
            F[f"rc5.dash.{_c}.{_r}"] = F[f"rc5.dash.k10.{_c}.{_r}"]; F[f"rc5.joint.{_c}.{_r}"] = F[f"rc5.joint.k10.{_c}.{_r}.pol"]
    F["rc5.drag8"] = ("lit:", "409", "N", 0); F["rc5.drag8exp"] = ("lit:", "396", "N", 0); F["rc5.drag8top"] = ("lit:", "459", "N", 0); F["rc5.drag9"] = ("slot:", "not run (8 km only)", "slot", 0); F["rc5.kscale"] = ("slot:", "not used in rc5", "slot", 0)
    F["rc7.attempt.pol"] = ("lit:", "0.53", "pct", 0); F["rc7.attempt.aud"] = ("lit:", "0.65", "pct", 0)   # rc8: joint x fuel adequacy 0.90, from REV_G2_RC8_GEAR.md   # fuel adequacy prior 0.90 (REV_G2_RC7.md)
    F["rc7.adeq"] = ("lit:", "0.90", "x", 2)
    F["g2c.bill"] = ("calc+:", "rc8.bill-g2c.c01", "kg", 2); F["rc5.bill_c01"] = ("calc+:", "g2c.bill+g2c.c01", "kg", 2)
    F["g2c.c01"] = ("lit:", "0.53", "kg", 2); F["g2c.tank"] = ("lit:", "4.90", "kg", 2); F["g2c.module"] = ("lit:", "2.96", "kg", 2); F["g2c.gear_chute"] = ("lit:", "1.90", "kg", 2)   # rc7: C01 3 % of dry, fuel load 4.90, gear d3 booked 1.897 (REV_G2_RC7.md)
    F["g2c.bill_c01"] = ("calc+:", "g2c.bill+g2c.c01", "kg", 2); F["g2c.margin_pol"] = ("calc+:", "25-g2c.bill-g2c.pol.growth", "kg", 2); F["g2c.margin_aud"] = ("calc+:", "25-g2c.bill-g2c.aud.growth", "kg", 2)
    F["g2c.k"] = ("lit:", "1.24", "x", 2); F["g2c.drag_g0"] = ("lit:", "440", "N", 0); F["g2c.drag_f2"] = ("lit:", "491", "N", 0); F["g2c.drag_oldchain"] = ("lit:", "357", "N", 0); F["g2c.drag_scale"] = ("lit:", "1.87", "x", 2)
    for _k, _v in (("mass.total", "g2c.bill"), ("mass.growth", "g2c.pol.growth"), ("mass.margin", "g2c.margin_pol"), ("mass.mc_p50", "g2c.pol.p50"), ("mass.mc_p80", "g2c.pol.p80"), ("mass.p_le25", "g2c.pol.p_le25"), ("fuel.tank", "g2c.tank")): F[_k] = F[_v]
    for _r in ("none", "mid", "full"): F[f"gd.bill.{_r}"] = F[f"g2c.dash.a.h8.{_r}"]; F[f"gj.bill.{_r}"] = F[f"g2c.joint.a.h8.{_r}.pol"]
# Rev G dash Monte-Carlo (engine_survey/revg_mc.py): file holds the latest Rev G run (G.1 bill); g.* keys are always that file
_G = "base:engine_survey/out/revG_mc.json"
for _M in ("1.02", "1.05", "1.1"):
    for _h in (8, 9, 10):
        _k = f"{_M.replace('.', 'p')}.h{_h}"
        F["g.pdash." + _k] = (_G, f"dash.{_M}_{_h}000.p_dash", "pct", 0); F["g.td50." + _k] = (_G, f"dash.{_M}_{_h}000.td_p50", "x", 2)
        F["g.joint." + _k] = (_G, f"dash.{_M}_{_h}000.joint", "pct", 0)
F["g.mc_noshort.p_le25"] = (_G, "p_le_25", "pct", 0); F["g.mc_noshort.p50"] = (_G, "mtow_p50", "kg", 2)   # basis A (retired): closure-style flat +0.77 kg
F["g.dry_p50"] = (f"base:analysis/{PFX if PKG_REV != 'G2' else 'revG1'}_mc_sens.json", "dash_dry_vs_reheat.dry_median", "x", 2)
def fmt(kind, v, nd):
    if v is None: return "n/a"
    if kind == "slot": return f"PENDING ({v})" if v == "rc5" else str(v)
    if kind == "kg":  return f"{v*KG:.{nd-1 if nd>1 else 1}f} lb ({v:.{nd}f} kg)"
    if kind == "kpa": return f"{v:.{nd}f} kPa"
    if kind == "kt":  return f"{v:.0f} kt ({v*0.5144:.0f} m/s)"
    if kind == "pct": return f"{v*100:.{nd}f} %"
    if kind == "m":   return f"{v*M:.{nd}f} ft ({v:.{nd}f} m)"
    if kind == "m2":  return f"{v*10.7639:.{nd+1}f} ft² ({v:.{nd}f} m²)"
    if kind == "N":   return f"{v*N:.0f} lbf ({v:.0f} N)"
    if kind == "deg": return f"{v:.{nd}f}°"
    if kind == "ms":  return f"{v*1.943844:.{nd}f} kt ({v:.{nd}f} m/s)"
    if kind == "kj":  return f"{v/1000:.{nd}f} kJ"
    if kind == "int": return f"{int(v):,}"
    return f"{v:.{nd}f}"
# derived (calc:) facts: product of two fact keys, e.g. booked joint probability = P(dash) x P(MTOW<=25 kg)
for _M in ("1p02", "1p05", "1p1"):
    for _h in (8, 9, 10): F[f"g.jointbooked.{_M}.h{_h}"] = ("calc:", f"g.pdash.{_M}.h{_h}*g1.mass.p_le25", "pct", 0)
for _k in [k for k in F if k.startswith(("gd.", "gj.", "gjA.", "gjD.", "mb.", "g.")) and not (PKG_REV == "G2" and k in [f"{a}.bill.{r}" for a in ("gd", "gj") for r in ("none", "mid", "full")])]: F["g1." + _k] = F[_k]
if PKG_REV == "G2":   # gd.bill / gj.bill were remapped to Rev G.2 above; the G.1 originals stay reachable as g1.gd.* / g1.gj.*
    for _r in ("none", "mid", "full"): F[f"g1.gd.bill.{_r}"] = ("base:revG2/out/mass_basis.json", f"joint_table.0.dash.{['none','mid','full'].index(_r)}", "pct", 0); F[f"g1.gj.bill.{_r}"] = ("base:revG2/out/mass_basis.json", f"joint_table.0.F_lumpy_policy_mean.joint.{['none','mid','full'].index(_r)}", "pct", 0)
def get(key):
    ref, p, kind, nd = F[key]
    if ref == "lit:": return float(p)
    if ref == "slot:": return p
    if ref == "calc+:":
        e = p
        for k in sorted(F, key=len, reverse=True):
            if k in e and k.startswith(("g2c.", "rc5.", "rc7.", "rc8.")): e = e.replace(k, repr(get(k)))
        return eval(e, {"__builtins__": {}})
    if ref == "calc:":
        a, b = [get(x) for x in p.split("*")]; return None if a is None or b is None else a * b
    d = js(ref)
    return dig(d, p) if d is not None else None
def val(key): return get(key)
def s(key): ref, p, kind, nd = F[key]; return fmt(kind, get(key), nd)
_chs = None
def chapter_result(cid, name):
    global _chs
    if _chs is None:
        from . import chapters; _chs = chapters.load()
    c = _chs.get(cid)
    if not c: return None
    for r in c.get("results", []):
        if r["name"] == name: return r.get("us") or r.get("si")
def resolve(text, missing, basis=None):
    g1 = PKG_REV == "G2" and basis in ("G", "G1", "mixed")   # sections still on Rev G.0/G.1 results keep reading the G.1 set while G.2 is the active baseline
    def rc(m):
        v = chapter_result(m.group(1), m.group(2).strip())
        if v is None: missing.append(f"ch:{m.group(1)}:{m.group(2)}"); return f"[[?{m.group(2)}]]"
        return str(v)
    text = re.sub(r"\{\{ch:([a-z_0-9]+):([^}]+)\}\}", rc, text)
    def rj(m):
        ref, path, kind, nd = m.group(1), m.group(2), m.group(3), int(m.group(4)); d = js(ref); v = dig(d, path) if d is not None else None
        if v is None: missing.append(f"j:{ref}#{path}"); return "[[?]]"
        return fmt(kind, v, nd)
    text = re.sub(r"\{\{j:([^#}]+)#([^|}]+)\|(\w+)\|(\d+)\}\}", rj, text)
    def r(m):
        k = m.group(1).strip()
        if g1 and not k.startswith(("f2.", "g0.", "g1.", "g2.")) and "g1." + k in F: k = "g1." + k
        if k not in F: missing.append(k); return f"[[?{k}]]"
        v = get(k)
        if v is None: missing.append(k); return f"[[?{k}]]"
        return s(k)
    return re.sub(r"\{\{([A-Za-z0-9_.]+)\}\}", r, text)
def sources():
    return sorted({F[k][0] for k in F})
# ---- consistency checks across workstream outputs (feed the visible stale/conflict list) ----
def checks():
    out = []
    def chk(name, a, b, tol, note):
        if a is None or b is None: out.append(("MISSING", name, note)); return
        if abs(a - b) > tol: out.append(("CONFLICT", name, f"{a:.3f} vs {b:.3f}: {note}"))
    rv = PFX
    if PKG_REV == "G2":
        out.append(("NOTE", "Mass source", "bill and growth read revG2/out/rc5_k10.json (rc5, tank 4.75 kg); analysis/revG2_*.json is the G.2 provisional chain (bill 23.82 kg) and is used only for geometry and history; docs/revG/REV_G2_RC2.md quotes a bill ex-C01 of 24.03 kg at rc2 (tank 5.6 kg), which rc2b to rc4 superseded"))
        out.append(("NOTE", "Drag basis", "rc5 dash drag is the CAD jet-on CFD (409 N booked); the rc2c to rc4 chain recalibration (x1.87) was withdrawn after closed-base suction was found; old dash tables are history (REV_G2_RC4.md, REV_G2_RC5.md)"))
        out.append(("NOTE", "Hand-typed values", "tank 4.75 kg, module 2.96 kg, gear plus chute 1.96 kg, C01 0.55 kg, drag 409/396/459 N (rc5) and 440/491/357 N, x1.87 (history) are typed from docs/revG/REV_G2_RC2.md and REV_G2_RC5.md (g2c.* lit rows in facts.py)"))
        if FALLBACK: out.append(("NOTE", "Keys on a Rev G.1 file", "no revG2 file for: " + ", ".join(sorted(k for k in FALLBACK if "revG2/out" not in F[k][0])) + "; sections using them say so"))
        return out
    chk("MTOW bill vs Monte-Carlo nominal", get("mass.total"), js(f"base:analysis/{rv}_mc_sens.json")["nominal_kg"], 0.01, f"{rv}_budget.json vs {rv}_mc_sens.json")
    chk(f"MTOW bill vs {rv}_eval mass", get("mass.total"), get("mass.eval"), 0.05, f"{rv}_eval.json vs the bill; owner must rerun reve_eval under SSRC_REV")
    burn = get("mass.total") - get("mass.dash") if get("mass.dash") else None
    if burn is None or not (1.0 < burn < 3.0): out.append(("CONFLICT", "Dash mass vs bill", f"{rv}_perf mass_dash implies burn {burn}; expected 1 to 3 kg"))
    pr = js(PARAMS)
    if pr and "Rev E" in pr.get("name", ""): out.append(("STALE", PARAMS.split(":")[1] + " name", f"name field still reads '{pr['name']}'"))
    ev = js(f"base:analysis/{rv}_eval.json")
    if ev and "Rev E" in str(ev.get("name", "")): out.append(("STALE", f"analysis/{rv}_eval.json name", f"name field still reads '{ev['name']}' (chain writes revE_* names; geometry in the chain still E.6/F.2 for gear stations and pitch calibration)"))
    if PKG_REV == "G1":
        chk("MTOW bill vs mass-basis bill", get("mass.total"), get("mb.bill"), 0.01, "revG2/out/mass_basis.json was run on a different bill; rerun revG2/mass_basis.py")
        out.append(("NOTE", "Mass basis", "package uses basis F (lumpy growth, mean = policy growth, P50 25.74 kg, P(<=25) 25 %); basis A (closure-style flat +0.77 kg, 57 %) and B (reve_f_mc as written, 30 %) are retired and shown only as comparison (docs/revG/MASS_BASIS.md)"))
    if IS_G:
        dr = (js(f"base:analysis/{rv}_mc_sens.json") or {}).get("dash_dry_vs_reheat", {})
        if dr.get("dry_P_TD_ge_1") is not None and abs(dr["dry_P_TD_ge_1"] - 0.37) < 0.01: out.append(("STALE", f"analysis/{rv}_mc_sens.json dash_dry_vs_reheat", "block still carries the F.2 P1000 values (dry 37 %, reheat 98 %); the Rev G dash probability is engine_survey/out/revG_mc.json"))
    return out
