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
# ---- revision switch: SSRC_PKG_FACTS=F2|G0|G1 (default G1) picks the active baseline ({{key}}). Always available: {{f2.key}} (Rev F.2), {{g0.key}} (Rev G.0), {{g1.key}} (Rev G.1) ----
_raw = os.environ.get("SSRC_PKG_FACTS", "G1").upper().replace(".", "")
PKG_REV = {"G": "G0"}.get(_raw, _raw)
if PKG_REV not in ("F2", "G0", "G1"): raise SystemExit("SSRC_PKG_FACTS must be F2, G0 or G1")
IS_G = PKG_REV in ("G0", "G1")
PFX = {"F2": "revF2", "G0": "revG", "G1": "revG1"}[PKG_REV]; PARAMS = {"F2": "base:params/ssrc1_revF2.json", "G0": "base:params/ssrc1_revG.json", "G1": "base:params/ssrc1_revG1.json"}[PKG_REV]
REV_LABEL = {"F2": "Rev F.2", "G0": "Rev G.0", "G1": "Rev G.1"}[PKG_REV]
def _set(prefix, R): return {prefix + k: (v[0].replace("{R}", R), *v[1:]) for k, v in _T.items() if "{R}" in v[0]}
F = {k: (v[0].replace("{R}", PFX), *v[1:]) for k, v in _T.items()}
for _p, _R in (("f2.", "revF2"), ("g0.", "revG"), ("g1.", "revG1")): F.update(_set(_p, _R))
F.update({"f2." + k: v for k, v in _T.items() if "{R}" not in v[0] and k.startswith("mc.")})
# Reconciled mass basis (docs/revG/MASS_BASIS.md, revG2/mass_basis.py): basis F = lumpy growth with mean = project policy. Active in G.1: mass.mc_* and mass.p_le25 read basis F.
_MB = "base:revG2/out/mass_basis.json"
for _b, _n in (("A", "A_closure_flat0.77"), ("B", "B_mc_asis"), ("C", "C_mc_fixed"), ("D", "D_policy_growth"), ("E", "E_half_policy"), ("F", "F_lumpy_policy_mean")):
    for _q, _k, _kind in (("p50", "p50", "kg"), ("mean", "mean", "kg"), ("p10", "p10", "kg"), ("p80", "p80", "kg"), ("p90", "p90", "kg"), ("p_le25", "p_le_25", "pct"), ("p_le26", "p_le_26", "pct")):
        F[f"mb.{_b}.{_q}"] = (_MB, f"bases.{_n}.{_k}", _kind, 0 if _kind == "pct" else 2)
F["mb.growth"] = (_MB, "policy_growth", "kg", 2); F["mb.bill"] = (_MB, "bill", "kg", 2); F["mb.sigma"] = (_MB, "row_sigma", "kg", 2); F["mb.contingency"] = (_MB, "contingency", "kg", 2)
F["mb.putback"] = (_MB, "expected_shortfall.asis", "kg", 2); F["mb.putback_fixed"] = (_MB, "expected_shortfall.fixed", "kg", 2)
for _g in ("0.00", "0.50", "0.77", "1.00", "1.25", "1.50", "1.74", "2.00"): F["mb.pgrowth." + _g.replace(".", "p")] = (_MB, f"p_le_25_vs_growth_mean.{_g}", "pct", 0)
for _i, _c in enumerate(("bill", "fins", "shell", "m5", "tank50", "tank45")):
    F[f"gj.{_c}.shift"] = (_MB, f"joint_table.{_i}.shift_kg", "kg", 2); F[f"gj.{_c}.p50"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.p50", "kg", 2); F[f"gj.{_c}.pmass"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.p_mass", "pct", 0)
    for _j, _r in enumerate(("none", "mid", "full")):
        F[f"gj.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.F_lumpy_policy_mean.joint.{_j}", "pct", 0)   # joint with dash at M1.05, 8 km, basis F
        F[f"gjA.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.A_closure_flat0.77.joint.{_j}", "pct", 0)   # retired basis A, kept for comparison
        F[f"gjD.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.D_policy_growth.joint.{_j}", "pct", 0)
        F[f"gd.{_c}.{_r}"] = (_MB, f"joint_table.{_i}.dash.{_j}", "pct", 0)                       # P(dash) M1.05 at 8 km, Reynolds-index loss none/mid/full
if PKG_REV == "G1":
    for _p in ("", "g1."):
        for _q, _k in (("mass.mc_p10", "p10"), ("mass.mc_p50", "p50"), ("mass.mc_p80", "p80"), ("mass.mc_p90", "p90"), ("mass.p_le25", "p_le25"), ("mass.p_le26", "p_le26")): F[_p + _q] = F["mb.F." + _k]
# Rev G dash Monte-Carlo (engine_survey/revg_mc.py): file holds the latest Rev G run (G.1 bill); g.* keys are always that file
_G = "base:engine_survey/out/revG_mc.json"
for _M in ("1.02", "1.05", "1.1"):
    for _h in (8, 9, 10):
        _k = f"{_M.replace('.', 'p')}.h{_h}"
        F["g.pdash." + _k] = (_G, f"dash.{_M}_{_h}000.p_dash", "pct", 0); F["g.td50." + _k] = (_G, f"dash.{_M}_{_h}000.td_p50", "x", 2)
        F["g.joint." + _k] = (_G, f"dash.{_M}_{_h}000.joint", "pct", 0)
F["g.mc_noshort.p_le25"] = (_G, "p_le_25", "pct", 0); F["g.mc_noshort.p50"] = (_G, "mtow_p50", "kg", 2)   # basis A (retired): closure-style flat +0.77 kg
F["g.dry_p50"] = (f"base:analysis/{PFX}_mc_sens.json", "dash_dry_vs_reheat.dry_median", "x", 2)
def fmt(kind, v, nd):
    if v is None: return "n/a"
    if kind == "kg":  return f"{v*KG:.{nd-1 if nd>1 else 1}f} lb ({v:.{nd}f} kg)"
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
    for _h in (8, 9, 10): F[f"g.jointbooked.{_M}.h{_h}"] = ("calc:", f"g.pdash.{_M}.h{_h}*mass.p_le25", "pct", 0)
def get(key):
    ref, p, kind, nd = F[key]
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
def resolve(text, missing):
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
