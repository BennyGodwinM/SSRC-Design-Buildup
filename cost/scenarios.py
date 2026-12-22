"""Schedule-shortening scenarios within Benny's rules (amateur shop, COTS first, retractable gear). Called by build_cost.py."""
import datetime, numpy as np
from data import *
import model as M
RATE = 90.0   # USD per skilled-builder hour at a composite/CNC job shop, ASSUMED (range 60-150)
d0 = datetime.date.fromisoformat(START)
def date(w): return (d0+datetime.timedelta(days=round(float(w)*7))).isoformat()
AIR = [r["id"] for r in BOM if r["grp"] in ("Materials", "Outsourced", "Avionics", "Gear")]
def hours_saved(level, ids_mult):
    s = 0.0
    for t in TASKS:
        if t["id"] in ids_mult: s += (t["hL"] if level == "L" else t["hF"])*(1-ids_mult[t["id"]])
    return s
def build(name, level, one_air, cots, outsrc):
    sc = dict(task_mult={}, extra=[], bom_drop=set(), bom_level={}, task_level={}, crash_level=None)
    notes = []
    if one_air:
        for t in ("T30", "T31", "T32"): sc["task_level"][t] = "L"
        for i in AIR: sc["bom_level"][i] = "L"
        sc["crash_level"] = "L"; notes.append("one airframe set, no spare")
    if cots:
        sc["bom_drop"] |= {"G01", "G02", "G03", "G04", "G05"}
        sc["extra"] += [("JP Hobby ER-200 full set with brakes (SOURCED $899.99, special order)", 899.99, "S"), ("Nose servo, steel cable, 2-cell pack, door hardware", 350, "A"), ("Pre-built avionics harness, assembled packs, pre-flashed boards", 2200, "A")]
        sc["task_mult"].update({"T35": 0.45, "T36": 0.80}); notes.append("COTS gear set and pre-built harness and packs (gear +1.3 kg mass, rule already exceeded)")
    if outsrc:
        mult = {"T11": 0.30, "T32": 0.45, "T30": 0.50, "T31": 0.50, "T33": 0.60}
        sc["task_mult"].update(mult); sv = hours_saved("L" if one_air else level, mult)
        sc["extra"] += [("CNC tooling-board molds bought from a shop", 4500, "A"), ("Shop labour for shells, wing, fins, hot section: %.0f skilled h x $%d/h" % (sv-hours_saved("L" if one_air else level, {"T11": 0.3}), RATE), (sv-hours_saved("L" if one_air else level, {"T11": 0.3}))*RATE, "A")]
        notes.append("molds, fuselage shells, wing, fins and hot section built by outside shops")
    return sc, notes
PLANS = [("P0", "Baseline: dry, full test", "F", False, False, False), ("P1", "Lean test programme", "L", False, False, False), ("P2", "Full test, one airframe set", "F", True, False, False),
         ("P3", "Full test, buy COTS assemblies", "F", False, True, False), ("P4", "Full test, outsource labour-heavy packages", "F", False, False, True), ("P5", "Best shortened: lean test, one airframe, COTS assemblies, outsourcing", "L", True, True, True),
         ("P6", "Shortened, but full test programme kept", "F", True, True, True)]
def run(R, N):
    out = []; n = min(N, 1500)
    for pid, name, level, oa, ct, os_ in PLANS:
        M.SCEN.clear(); sc, notes = build(name, level, oa, ct, os_); M.SCEN.update(sc)
        mc = M.run_mc(level, False, n, seed=21)
        p0 = M.det_p(level, False); s0, c0, g0 = M.evaluate(p0, level, False)
        sw = []
        for h in (5, 10, 15, 20, 30, 40):
            p = dict(p0); p["hrs_wk"] = h; s, c, _ = M.evaluate(p, level, False); sw.append(dict(hrs_wk=h, end=s["end"], date=date(s["end"]), cost=c))
        out.append(dict(id=pid, name=name, level=level, notes="; ".join(notes) or "-", extra=[(a, b) for a, b, _ in sc["extra"]], extra_total=sum(b for _, b, _ in sc["extra"]),
            cost=dict(p10=float(np.percentile(mc["cost"], 10)), p50=float(np.percentile(mc["cost"], 50)), p80=float(np.percentile(mc["cost"], 80))),
            end=dict(p10=float(np.percentile(mc["end"], 10)), p50=float(np.percentile(mc["end"], 50)), p80=float(np.percentile(mc["end"], 80)), d10=date(np.percentile(mc["end"], 10)), d50=date(np.percentile(mc["end"], 50)), d80=date(np.percentile(mc["end"], 80))),
            hours=dict(p50=float(np.percentile(mc["hours"], 50)), p80=float(np.percentile(mc["hours"], 80))), sweep=sw, det_end=s0["end"]))
        print(pid, name, "cost P50 %.0f P80 %.0f | end P50 %s P80 %s | %.0f h" % (out[-1]["cost"]["p50"], out[-1]["cost"]["p80"], out[-1]["end"]["d50"], out[-1]["end"]["d80"], out[-1]["hours"]["p50"]), flush=True)
    M.SCEN.clear(); return out
