"""Roll-up chapters (aero, structures, systems) assembled from component chapters, plus planform figure and E.6 consistency table.
python3 -m deliver.pipeline.rollup  (run after seed_reve and ingest, before build)"""
import json, os, shutil
from .common import ROOT, CH, load_all
OV = json.load(open(os.path.join(ROOT, "deliver", "overrides.json")))
ROLL = {
 "aero": ("Aerodynamics model", ["cfd", "lowspeed", "inlet_nozzle", "config", "propulsion"],
          "Aerodynamics of Rev E.6 as built from the CFD sweep (M1.1 Euler, M0.6 and M0.12 RANS anchors), the low-speed vortex-lattice model, the inlet and duct study, and the OpenVSP cross-check of wave drag. CFD drag at Mach 1.1 and 9,840 ft is 121 lbf (537 N) for case A1 against 120 lbf (534 N) for A0."),
 "structures": ("Structures and FEA", ["structures_wing", "fuselage_structure", "joints_fittings", "fin", "canard", "flutter", "flutter_dlm"],
          "Structural design of each component with CalculiX FEA: wing, fuselage shell, hot-zone joints and fittings, fin, canard, and the flutter checks that size them. Minimum margins and masses are collected below; each component chapter carries its load cases."),
 "systems": ("Systems and avionics", ["avionics", "fuel_thermal", "gear", "propulsion", "sas"],
          "Avionics and power, fuel and thermal management, landing gear, and the engine installation and flight-control loop that tie them together."),
}
def sent(a): 
    a = (a or "").strip(); return a.split(". ")[0].rstrip(".") + "." if a else ""
def main():
    chs = {c["id"]: c for c in load_all()}
    for cid, (title, comps, intro) in ROLL.items():
        d = os.path.join(CH, cid); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.startswith("rollup_"): os.remove(os.path.join(d, f))
        doc = {"id": cid, "title": title, "owner": "integration rollup", "status": "draft", "abstract": intro, "results": [], "tables": [], "figures": [], "sources": [], "open_items": []}
        rows = []; body = []
        for k in comps:
            c = chs.get(k)
            if not c or c["status"] == "skeleton": continue
            body.append(f"**{c['title']}** (chapter {c['num']}). {sent(c.get('abstract'))}")
            for r in c.get("results", [])[:4]:
                rows.append([c["title"], r["name"], r.get("us", ""), r.get("si", ""), r.get("source", "")])
            n = 0
            for f in c.get("figures", []):
                src = os.path.join(c["_dir"], f["path"])
                if os.path.exists(src) and n < 2:
                    dst = f"rollup_{k}_{os.path.basename(f['path'])}"; shutil.copy(src, os.path.join(d, dst))
                    doc["figures"].append({"path": dst, "caption": f"{c['title']}: {f['caption']}", "source": f"chapter {c['num']}"}); n += 1
            doc["sources"] += c.get("sources", [])[:3]
            doc["open_items"] += [f"[{c['title']}] {x}" for x in c.get("open_items", [])[:2]]
        doc["body_md"] = "\n\n".join(body)
        doc["tables"] = [{"caption": "Key results collected from component chapters", "head": ["Component", "Quantity", "US customary", "SI", "Source"], "rows": rows}]
        json.dump(doc, open(os.path.join(d, "chapter.json"), "w"), indent=1)
    # planform figure from E.6 geometry
    import math, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    g = json.load(open(os.path.join(ROOT, "deliver", "data", "geometry.json"))); FT = 3.28084
    fig, ax = plt.subplots(figsize=(10, 3.6)); BL, AM = "#2F6FEB", "#E0900A"
    fx = [p[0]*FT for p in g["fus"]]; fr = [p[1]*FT for p in g["fus"]]
    ax.fill(fx + fx[::-1], fr + [-r for r in fr[::-1]], color="#F6F7F9", ec="#0B0C0E", lw=.8)
    for s, col in ((g["wing"], BL), (g["canard"], BL)):
        sem = s["span"]/2; off = sem*math.tan(s["sweep_le"]); x = s["x_le"]
        pts = [(x, 0), (x+off, sem), (x+off+s["ct"], sem), (x+s["cr"], 0)]
        for sg in (1, -1): ax.fill([p[0]*FT for p in pts], [sg*p[1]*FT for p in pts], color=col, alpha=.35, ec=col, lw=1)
    ax.plot([g["x_cg"]*FT], [0], "o", color=AM, ms=8); ax.annotate("dash CG (60 % fuel)", (g["x_cg"]*FT, 0), (g["x_cg"]*FT, .75), color=AM, fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", color=AM))
    ax.set_aspect("equal"); ax.set_xlabel("x from nose, ft", family="monospace", fontsize=9); ax.set_ylabel("y, ft", family="monospace", fontsize=9)
    ax.grid(color="#E3E5E9", lw=.5); [ax.spines[k].set_visible(False) for k in ("top", "right")]
    ax.set_title(f"Rev E.6 planform: wing {g['wing']['area']*10.7639:.2f} ft² ({g['wing']['area']:.3f} m²), canard {g['canard']['area']*10.7639:.2f} ft² ({g['canard']['area']:.3f} m²); L {g['L']*FT:.2f} ft ({g['L']:.2f} m)", fontsize=9, loc="left")
    fig.text(.01, .01, "Source: params/ssrc1_revE.json via deliver/data/geometry.json. Tip fins not drawn.", fontsize=7, family="monospace", color="#5B6068")
    sd = os.path.join(CH, "summary"); fig.savefig(os.path.join(sd, "fig_E6_planform.png"), dpi=150, bbox_inches="tight"); plt.close(fig)
    f = os.path.join(sd, "chapter.json"); s = json.load(open(f))
    s["figures"] = [x for x in s["figures"] if "planform" not in x["path"]] + [{"path": "fig_E6_planform.png", "caption": "Rev E.6 planform generated from the parameter file (wing LE 1.837 m / 6.03 ft, canard 0.045 m2).", "source": "deliver/pipeline/rollup.py"}]
    s["tables"] = [{"caption": "Rev E.6 consistency check: chapters whose numbers predate E.6", "head": ["Chapter", "Finding"], "rows": [[chs[k]["title"] if k in chs else k, v["banner"].replace("E.6 CHECK: ", "")] for k, v in OV.items()]}]
    json.dump(s, open(f, "w"), indent=1)
if __name__ == "__main__": main()
