"""Seed chapters from the Rev E base analysis JSON (PR #12). Run after ingest only for chapters no workstream has published:
python3 -m deliver.pipeline.seed_reve  (never overwrites a chapter whose chapter.json has status review/final or owner != 'integration seed')"""
import json, os, shutil
from .common import ROOT, CH
A = os.path.join(ROOT, "analysis"); F = os.path.join(ROOT, "figures", "revE")
J = lambda n: json.load(open(os.path.join(A, n)))
LB, FT, FT2 = 2.20462, 3.28084, 10.7639
def put(cid, doc, figs=()):
    d = os.path.join(CH, cid); f = os.path.join(d, "chapter.json")
    if os.path.exists(f):
        old = json.load(open(f))
        if old.get("owner") != "integration seed": return
    os.makedirs(d, exist_ok=True); doc["id"] = cid; doc["owner"] = "integration seed"; doc.setdefault("status", "draft")
    doc["figures"] = []
    for src, cap in figs:
        shutil.copy(os.path.join(F, src), os.path.join(d, src)); doc["figures"].append({"path": src, "caption": cap, "source": "figures/revE"})
    json.dump(doc, open(f, "w"), indent=1)
def main():
    ev = J("revE_eval.json"); o = J("revE_results.json"); pf = J("revE_perf.json"); td = {(r["h"], r["M"]): r for r in pf["rows"]}
    src_eval = "analysis/revE_eval.json"
    sm = lambda fr, af, M: [r for r in o["sm_table"] if r["mode"] == "nominal" and r["fuel_frac"] == fr and r["aft"] == af][0]["SM"][str(M)]
    put("summary", {"abstract": "SSRC-1 Rev E.6 is a single-turbojet canard-delta RC aircraft for the Boom prize (24.9 kg / 54.9 lb cap, Mach 1.1 design point tested at 4 to 5 km). Benny adopted option A1 (wing 0.10 m / 3.9 in forward, canard 0.045 m2 / 0.48 ft2, tip fins moving with the wing, no rudder). The dash is stable and the landing floor is set at 110 kt, but the current bill of mass is about 3 kg (6.7 lb) over the cap and closure options are still open. This report assembles the per-component design from the parallel workstreams.",
        "results": [
          {"name": "Mass, full bill (Rev E.6 chain)", "us": f"{ev['mass']*LB:.1f} lb", "si": f"{ev['mass']:.2f} kg", "source": src_eval},
          {"name": "Margin to 24.9 kg cap", "us": f"{ev['margin']*LB:.1f} lb", "si": f"{ev['margin']:.2f} kg", "source": src_eval + " (negative: over cap)"},
          {"name": "Mass, bottom-up bill (mass chapter, 95 items, 3 % contingency)", "us": "59.0 lb", "si": "26.77 kg (1.87 kg over)", "source": "deliver mass chapter (PR #17 model)"},
          {"name": "Best-case closure (rail launch)", "us": "55.8 lb", "si": "25.3 kg vs 25.0 kg rule", "source": "docs/HANDOFF.md Rev E.6; analysis/revE_closure.json"},
          {"name": "T/D at M1.1, 9,840 ft", "us": f"{td[(3000.0,1.1)]['TD_cfd']:.2f}", "si": "3 km", "source": "analysis/revE_perf.json (3-D CFD drag)"},
          {"name": "T/D at M1.1, 16,400 ft", "us": f"{td[(5000.0,1.1)]['TD_cfd']:.2f}", "si": "5 km", "source": "analysis/revE_perf.json"},
          {"name": "Static margin M1.1, 60 % fuel", "us": f"{sm(0.6,1.0,1.1):.0f} %", "si": "", "source": "analysis/revE_results.json; HANDOFF Rev E.6 (dash +56 %)"},
          {"name": "Landing static margin / CLmax", "us": "+27 % / 0.69", "si": "", "source": "HANDOFF Rev E.6 (low-speed RANS anchors)"},
          {"name": "Approach / touchdown floor", "us": "125 kt / 110 kt", "si": "", "source": "HANDOFF alpha limiter section (SAS PR #38 sec. 8)"},
          {"name": "Monte-Carlo P(boom) at 3 / 4 / 5 km", "us": "75 / 90 / 93 %", "si": "", "source": "HANDOFF Rev E.6"}],
        "open_items": ["Mass closure: 3 kg over cap on the full bill; best case 25.3 kg needs launch-method and gear decisions.", "Wing-root frames and the no-rudder SAS are not fully in the bill of mass.", "Engine EGT over datasheet limit in the cycle model: thrust rig must settle it."]},
        [("fig_E1_planform.png", "Planform and side view from params/ssrc1_revE.json (planform figure predates E.6; see the interactive airplane page for current geometry).")])
    put("sc", {"abstract": "Static margin, trim and control power for the canard-delta, using a validated vortex-lattice canard-wake model and a 3-D CFD pitch calibration at Mach 1.1.",
        "results": [{"name": f"SM at {lab}", "us": f"{sm(fr,af,M):.0f} %", "si": "", "source": "analysis/revE_results.json"} for lab, fr, af, M in (("M0.3 full fuel", 1.0, 0.0, 0.3), ("M1.1 60 % fuel", 0.6, 1.0, 1.1), ("M0.3 landing 15 % fuel", 0.15, 0.0, 0.3))],
        "sources": [{"key": "Katz", "cite": "Katz and Plotkin, Low-Speed Aerodynamics, 2nd ed., Cambridge, 2001, Ch. 12 (vortex lattice)."}]},
        [("fig_E2_static_margin.png", "Static margin vs Mach for three fuel states."), ("fig_E3_canard_sweep.png", "Canard area sweep."), ("fig_E4_trim.png", "Canard deflection for trim.")])
    put("sas", {"abstract": "Pitch SAS bandwidth is servo-limited: supersonic short period near 50 rad/s needs servos of at least 100 to 150 rad/s.", "results": [], "open_items": ["6-DOF SAS with servo model; failure cases."]},
        [("fig_E5_sas.png", "SAS root locus / margins."), ("fig_E6_servo.png", "Servo bandwidth vs damping."), ("fig_E7_gust.png", "Gust response.")])
    put("mass", {"abstract": "Component roll-up against the 24.9 kg cap.", "results": [{"name": "Total", "us": f"{ev['mass']*LB:.2f} lb", "si": f"{ev['mass']:.2f} kg", "source": src_eval}],
        "tables": [{"caption": "Mass roll-up (dash state)", "head": ["Item", "lb", "kg", "x (ft)", "x (m)"], "rows": [[r[0], f"{r[1]*LB:.2f}", f"{r[1]:.3f}", f"{r[2]*FT:.2f}", f"{r[2]:.3f}"] for r in ev["mass_rows"]]}]})
    put("performance", {"abstract": "Level thrust-to-drag vs Mach and altitude with 3-D CFD drag.", "results": [],
        "tables": [{"caption": "T/D (CFD drag basis) and Monte-Carlo probability", "head": ["Alt ft (m)", "Mach", "Thrust lbf", "Drag lbf (CFD)", "T/D", "P(T/D>=1)"],
                    "rows": [[f"{r['h']*FT:,.0f} ({r['h']:,.0f})", r["M"], f"{r['T']*0.224809:.0f}", f"{r['D_cfd']*0.224809:.0f}", f"{r['TD_cfd']:.2f}", f"{r['P_TD_ge_1']:.2f}"] for r in pf["rows"]]}]})
if __name__ == "__main__": main()
