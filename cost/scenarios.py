"""Rev G.2 schedule-shortening scenarios and gate-ordering study within Benny's rules (amateur shop, COTS first, retractable gear). Called by build_cost.py."""
import datetime, numpy as np
from data import *
import model as M
RATE = 90.0   # USD per skilled-builder hour at a composite/CNC job shop, ASSUMED (range 60-150)
d0 = datetime.date.fromisoformat(START)
def date(w): return (d0+datetime.timedelta(days=round(float(w)*7))).isoformat()
def hours_saved(T, A, mult):
    s = 0.0
    for t in TASKS:
        if t["id"] in mult:
            h = t["hL"]+(A-1)*(t["hF"]-t["hL"]) if t["id"] in AIRTASKS else (t["hL"] if T == "L" else t["hF"])
            s += h*(1-mult[t["id"]])
    return s
def build(T, A, cots, outsrc, early=False):
    sc = dict(task_mult={}, extra=[], bom_drop=set(), pred_drop={}, pred_add={}); notes = []
    if early:
        sc["pred_drop"] = {"T30": ["T25"], "T31": ["T25"], "T32": ["T25"]}; sc["early"] = True; notes.append("airframe build starts before gate A (a gate A stop strands airframe spend)")
    if cots:
        sc["bom_drop"] |= {"G03", "G04", "G05", "G08", "G09"}
        sc["extra"] += [("JP Hobby ER-200 full set with brakes, 115/75 mm wheels (SOURCED $899.99, special order); replaces custom oleos and brake wheels", 899.99, "S"), ("Nose servo, steel cable, 2-cell pack, door hardware", 350, "A"), ("Pre-built avionics harness, assembled packs, pre-flashed boards", 2200, "A")]
        sc["task_mult"].update({"T35": 0.45, "T36": 0.80}); notes.append("COTS gear set and pre-built harness and packs (gear about +1.3 kg)")
    if outsrc:
        mult = {"T11": 0.30, "T32": 0.45, "T30": 0.50, "T31": 0.50, "T33": 0.60, "T24": 0.65}; sc["task_mult"].update(mult)
        sv = hours_saved(T, A, mult)-hours_saved(T, A, {"T11": 0.3})
        sc["extra"] += [("CNC tooling-board molds bought from a shop", 4500, "A"), ("Shop labour for shells, wing, fins, hot section: %.0f skilled h x $%d/h" % (sv, RATE), sv*RATE, "A")]
        notes.append("molds, shells, wing, fins and hot section built by outside shops")
    return sc, notes
PLANS = [("P0", "Baseline: full test, 2 airframes", "F", 2, False, False, False), ("P1", "Lean test, 2 airframes", "L", 2, False, False, False), ("P2", "Full test, 3 airframes", "F", 3, False, False, False),
         ("P3", "Full test, 2 airframes, COTS gear set (ER-200)", "F", 2, True, False, False), ("P4", "Full test, 2 airframes, outsource labour-heavy packages", "F", 2, False, True, False),
         ("P5", "Full test, 2 airframes, airframe build starts before gate A", "F", 2, False, False, True), ("P6", "Shortened: lean, 2 airframes, COTS, outsourcing, early airframe", "L", 2, True, True, True),
         ("P7", "Cheapest and fastest: lean, 1 airframe, COTS, outsourcing, early airframe", "L", 1, True, True, True)]
ORDERS = [("A-first", "Burner bench (gate A) first, rating test after (baseline)", {}), ("B-first", "Rating test (gate B) first, burner bench after", {"pred_drop": {"T27": ["T25"]}, "pred_add": {"T25": ["T27"]}}),
          ("Parallel", "Gates A and B run in parallel; airframe waits for both", {"pred_drop": {"T27": ["T25"]}, "pred_add": {"T30": ["T27"], "T31": ["T27"], "T32": ["T27"]}})]
def gate_orders(N):
    out = []; n = min(N, 1200)
    for oid, name, mod in ORDERS:
        M.SCEN.clear(); M.SCEN.update(dict(nogo_rating0=True, pred_drop=mod.get("pred_drop", {}), pred_add=mod.get("pred_add", {})))
        mc = M.run_mc(("F", True, 2), n, seed=31); s0 = M.simulate(M.base_p(("F", True, 2)), ("F", True, 2)); ng = mc["nogo"] > 0.5
        out.append(dict(id=oid, name=name, p_nogo=float(ng.mean()), t_dec_p50=float(np.percentile(mc["dec_t"], 50)), t_dec_p80=float(np.percentile(mc["dec_t"], 80)), d_dec_p50=date(np.percentile(mc["dec_t"], 50)), d_dec_p80=date(np.percentile(mc["dec_t"], 80)),
            t_nogo_p50=float(np.percentile(mc["dec_t"][ng], 50)) if ng.any() else None, d_nogo_p50=date(np.percentile(mc["dec_t"][ng], 50)) if ng.any() else "-", c_dec_mean=float(mc["dec_c"].mean()), c_nogo_mean=float(mc["dec_c"][ng].mean()) if ng.any() else None,
            c_go_mean=float(mc["dec_c"][~ng].mean()), t_exp=float(mc["dec_t"].mean()), cost_p50=float(np.percentile(mc["cost"], 50)), end_p50=float(np.percentile(mc["end"], 50)), det_gateA=s0["fin"]["T25"], det_gateB=s0["fin"]["T27"]))
        print("order", oid, "P(nogo) %.2f decision P50 %s nogo spend $%.0f go spend $%.0f" % (out[-1]["p_nogo"], out[-1]["d_dec_p50"], out[-1]["c_nogo_mean"] or 0, out[-1]["c_go_mean"]), flush=True)
    M.SCEN.clear(); return out
def run(R, N):
    out = []; n = min(N, 1500)
    for pid, name, T, A, ct, os_, early in PLANS:
        M.SCEN.clear(); sc, notes = build(T, A, ct, os_, early); M.SCEN.update(sc); cfg = (T, True, A)
        mc = M.run_mc(cfg, n, seed=21); p0 = M.base_p(cfg); s0, c0, g0, k0 = M.evaluate(p0, cfg); sw = []
        for h in (5, 10, 15, 20, 30, 40):
            p = dict(p0); p["hrs_wk"] = h; s, c, _, _ = M.evaluate(p, cfg); sw.append(dict(hrs_wk=h, end=s["end"], date=date(s["end"]), cost=c))
        ok = mc["ok"]
        out.append(dict(id=pid, name=name, level=T, airframes=A, notes="; ".join(notes) or "-", extra=[(a, b) for a, b, _ in sc["extra"]], extra_total=sum(b for _, b, _ in sc["extra"]), p_success=float(ok.mean()),
            cost=dict(p10=float(np.percentile(mc["cost"], 10)), p50=float(np.percentile(mc["cost"], 50)), p80=float(np.percentile(mc["cost"], 80)), mean=float(mc["cost"].mean())), cost_per_success=float(mc["cost"].mean()/max(ok.mean(), 1e-9)),
            end=dict(p10=float(np.percentile(mc["end"], 10)), p50=float(np.percentile(mc["end"], 50)), p80=float(np.percentile(mc["end"], 80)), d10=date(np.percentile(mc["end"], 10)), d50=date(np.percentile(mc["end"], 50)), d80=date(np.percentile(mc["end"], 80))),
            hours=dict(p50=float(np.percentile(mc["hours"], 50)), p80=float(np.percentile(mc["hours"], 80))), sweep=sw, det_end=s0["end"]))
        print(pid, name, "cost P50 %.0f P80 %.0f | end P50 %s P80 %s | P(success) %.2f | %.0f h" % (out[-1]["cost"]["p50"], out[-1]["cost"]["p80"], out[-1]["end"]["d50"], out[-1]["end"]["d80"], ok.mean(), out[-1]["hours"]["p50"]), flush=True)
    M.SCEN.clear(); return out
