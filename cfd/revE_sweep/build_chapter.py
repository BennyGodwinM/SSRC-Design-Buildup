"""Generate cfd/revE_sweep/chapter.json (deliverables pipeline schema, deliver/README.md in PR #15) from results/database.json."""
import json
db = json.load(open("results/database.json")); c = db["configs"]["centre_fin_RevE"]; w = db["configs"]["tipfin_winner_vb_3p0"]
N2lbf = 0.224809
res = []
def add(name, us, si="", src="cfd/revE_sweep/results/database.json"): res.append(dict(name=name, us=us, si=si, source=src))
add("CL_alpha, centre fin, M1.1", f"{c['pitch']['CLa']:.2f} /rad")
add("Neutral point / static margin, centre fin, M1.1", f"{c['pitch']['x_np_m']/0.0254:.1f} in, SM {c['pitch']['SM_pct']:.0f} % MAC", f"{c['pitch']['x_np_m']:.3f} m")
add("Neutral point / static margin, tip-fin winner, M1.1", f"{w['pitch']['x_np_m']/0.0254:.1f} in, SM {w['pitch']['SM_pct']:.0f} % MAC", f"{w['pitch']['x_np_m']:.3f} m")
if "pitch_canard_off" in c: add("Canard-off neutral point (centre fin)", f"{c['pitch_canard_off']['x_np_m']/0.0254:.1f} in", f"{c['pitch_canard_off']['x_np_m']:.3f} m")
add("Cl_beta, Cn_beta, centre fin (per rad)", f"{c['sideslip_per_rad']['Cl']:.2f}, {c['sideslip_per_rad']['Cn']:.2f}")
if "sideslip_per_rad" in w: add("Cl_beta, Cn_beta, tip-fin winner (per rad)", f"{w['sideslip_per_rad']['Cl']:.2f}, {w['sideslip_per_rad']['Cn']:.2f}")
if "Cl_da_per_rad_each_elevon" in w: add("Cl_da per rad of each elevon (+/-), Cn_da", f"{w['Cl_da_per_rad_each_elevon']:.3f}, {w['Cn_da_per_rad_each_elevon']:.3f}")
rows = [[t["config"], f"{t['drag_N']*N2lbf:.0f} lbf ({t['drag_N']:.0f} N)", f"{t['CD']:.4f}"] + [f"{t.get(k, 0)*N2lbf:.0f}" for k in ("body","wing","fin","fin_up","fin_down")] for t in db["drag_table_M1p1_alpha0"]]
body = open("REPORT.md").read() if __import__("os").path.exists("REPORT.md") else ""
ch = dict(id="cfd", title="Full-aircraft OpenFOAM CFD of Rev E (force/moment database)", owner="Run refined Rev E 3D CFD sweep", status="draft",
          abstract="Inviscid (Euler) second-order OpenFOAM runs of the full Rev E aircraft at M1.1 (3,000 m, about 9,800 ft) give CL_alpha about 2.6-2.7 per rad and a neutral point 2.13-2.18 m (84-86 in) from the nose, static margin +26 to +35 % MAC about the dash CG, which is stable and differs from the earlier unconverged estimate. Roll and yaw derivatives, elevon and canard effectiveness, and the tip-fin drag trade are tabulated; results converge only after about 50 ms of flow time.",
          results=res,
          tables=[dict(caption="Pressure drag at M1.1, 3 km, alpha 0, by configuration (lbf) with component split", head=["Config","Drag","CD","body","wing","fin","fin up","fin down"], rows=rows)],
          figures=[dict(path="figs/alpha_curves.png", caption="CL, Cm and CD vs alpha, M1.1 (Euler)", source="cfd/revE_sweep/build_database.py"),
                   dict(path="figs/drag_split.png", caption="Pressure-drag split by patch for centre fin and tip-fin variants", source="cfd/revE_sweep/build_database.py"),
                   dict(path="figs/contours_centre_a4.png", caption="Mach and Cp on the symmetry plane, centre-fin Rev E, alpha 4 deg", source="cfd/revE_sweep/contours.py")],
          body_md=body, sources=[dict(key="OpenFOAM", cite="OpenCFD Ltd, OpenFOAM v1912 (ESI), rhoCentralFoam (Kurganov-Noelle-Petrova central-upwind flux).", url="https://www.openfoam.com"),
                                 dict(key="KNP", cite="Kurganov, Noelle, Petrova, Semidiscrete central-upwind schemes for hyperbolic conservation laws, SIAM J. Sci. Comput. 23 (2001) 707-740.", url="")],
          open_items=["Mesh convergence at M1.1 (coarse/fine) not yet done", "Low-speed high-alpha (M0.15) runs not yet done", "Inlet, friction and base drag are not in Euler pressure drag"])
json.dump(ch, open("chapter.json", "w"), indent=1)
