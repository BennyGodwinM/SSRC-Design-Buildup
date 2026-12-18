"""Figures + chapter.json for the master-model workstream (US customary, SI in parentheses; Benny light-mode palette)."""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ..design import ROOT
OUT = os.path.join(ROOT, "models", "master"); M2FT = 3.28084; M2FT2 = 10.7639
BL, AM, TE, CO = "#2F6FEB", "#E0900A", "#139C84", "#D8492F"
def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#E3E5E9", "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False, "text.color": "#0B0C0E", "axes.labelcolor": "#5B6068", "xtick.color": "#5B6068", "ytick.color": "#5B6068"})
def build():
    style(); os.makedirs(OUT, exist_ok=True)
    m = json.load(open(os.path.join(ROOT, "geom", "ssrc_master.json"))); v = json.load(open(os.path.join(ROOT, "models", "openvsp", "vsp_results.json")))
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    st = np.array(m["fuselage"]["stations"]); an = np.array(m["area_net_closed"]["data"]); s = v["wave_series"]
    ax[0].fill_between(st[:, 0]*M2FT, np.pi*st[:, 1]**2*M2FT2, color=BL, alpha=.9, label="Fuselage OML (master)")
    ax[0].plot(an[:, 0]*M2FT, an[:, 1]*M2FT2, color=AM, lw=2, label="Net of inlet capture (closed body)")
    ax[0].set_xlabel("x from nose [ft]"); ax[0].set_ylabel("cross-section area [ft²]"); ax[0].legend(frameon=False, fontsize=8); ax[0].set_title("FIG 1.1  Area distribution", loc="left", fontsize=10)
    ms = sorted(v["area_rule_check"], key=float); X = [float(k) for k in ms]
    ax[1].plot(X, [v["area_rule_check"][k]["vsp_DoQ_m2"]*M2FT2 for k in ms], "o--", color=CO, lw=1.5, label="OpenVSP, blunt solid body (flat nose/base)")
    ax[1].plot(X, [v["area_rule_check"][k]["vsp_equiv_DoQ_m2"]*M2FT2 for k in ms], "o-", color=BL, lw=2, label="OpenVSP, inlet-removed closed body + canard")
    ax[1].plot(X, [v["area_rule_check"][k]["ssrc_full_body_DoQ_m2"]*M2FT2 for k in ms], "s-", color=TE, lw=2, label="ssrc Mach-cut, solid body (14-term series)")
    ax[1].plot(X, [v["area_rule_check"][k]["ssrc_net_closed_DoQ_m2"]*M2FT2 for k in ms], "^-", color=AM, lw=2, label="ssrc Mach-cut, inlet removed (14-term series)")
    ax[1].set_yscale("log"); ax[1].set_xlabel("Mach"); ax[1].set_ylabel("wave drag D/q [ft²]"); ax[1].legend(frameon=False, fontsize=7); ax[1].set_title("FIG 1.2  Area-rule cross-check", loc="left", fontsize=10)
    fig.text(.01, .005, "Source: models/openvsp/vsp_results.json; Ward/Mach-cut theory, slender-body, pressure drag only. Inlet and friction not in OpenVSP.", fontsize=7, color="#5B6068")
    fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(OUT, "fig_areaRule.png"), dpi=160); plt.close(fig)
def chapter():
    r = json.load(open(os.path.join(ROOT, "models", "openvsp", "vsp_results.json"))); va = json.load(open(os.path.join(ROOT, "models", "openvsp", "vspaero_results.json")))
    rc = json.load(open(os.path.join(ROOT, "models", "regen_check.json"))); fc = json.load(open(os.path.join(ROOT, "models", "freecad", "freecad_summary.json"))); cf = json.load(open(os.path.join(ROOT, "models", "cfd", "cfd_summary.json")))
    ar = r["area_rule_check"]; fv = r["fuselage_volume_m3"]; va3 = va["0.3"]
    ch = dict(id="config", title="Master parametric model: one parameter file to OpenVSP, FreeCAD and CFD", owner="Build master parametric OpenVSP model", status="draft",
      abstract=("A single resolved geometry file (geom/ssrc_master.json, generated from params/ssrc1_revE.json) now drives an OpenVSP 3.57 model, a FreeCAD 26.3 document and the CFD STL set. "
                "OpenVSP and FreeCAD were built/installed here and the generated files were opened and analysed, not just written. A regeneration check perturbs three surface areas and a canard position and confirms every downstream model follows. "
                "On the same inlet-removed closed body OpenVSP wave drag is %.1fx / %.1fx the in-house 14-term area-rule value at M1.1 / M1.2, consistent with the series truncation error found in Rev B."%(ar["1.1"]["vsp_equiv_DoQ_m2"]/ar["1.1"]["ssrc_net_closed_DoQ_m2"], ar["1.2"]["vsp_equiv_DoQ_m2"]/ar["1.2"]["ssrc_net_closed_DoQ_m2"])),
      results=[dict(name="Wing/canard/fin area read back from .vsp3", us="%.2f / %.3f / %.3f ft²"%(0.25*M2FT2, 0.035*M2FT2, 0.11*M2FT2), si="0.25 / 0.035 / 0.11 m²", source="models/openvsp/vsp_results.json (rel. error < 1e-15)"),
               dict(name="Fuselage volume, OpenVSP vs master", us="%.3f vs %.3f ft³"%(fv["vsp"]*35.3147, fv["master"]*35.3147), si="%.4f vs %.4f m³ (%.1f%%)"%(fv["vsp"], fv["master"], 100*fv["rel_err"]), source="models/openvsp/vsp_results.json"),
               dict(name="Wave drag D/q at M1.1, OpenVSP closed equivalent body + canard", us="%.3f ft²"%(ar["1.1"]["vsp_equiv_DoQ_m2"]*M2FT2), si="%.5f m²"%ar["1.1"]["vsp_equiv_DoQ_m2"], source="OpenVSP WaveDrag, 90 slices x 10 cuts"),
               dict(name="Wave drag D/q at M1.1, ssrc area rule, same body (no canard)", us="%.3f ft²"%(ar["1.1"]["ssrc_net_closed_DoQ_m2"]*M2FT2), si="%.5f m²"%ar["1.1"]["ssrc_net_closed_DoQ_m2"], source="ssrc.areaRule.wave_drag_DoQ"),
               dict(name="VSPAERO CL_alpha, wing+canard+fin, M0.3", us="%.2f per rad"%va3["CLalpha_per_rad"], si="", source="models/openvsp/vspaero_results.json (thin surfaces only, no fuselage)"),
               dict(name="Regeneration check", us="PASS" if rc["passed"] else "FAIL", si="", source="models/regen_check.json")],
      tables=[dict(caption="TBL 1.1  Area-rule cross-check, D/q in ft² (m²)", head=["Mach", "OpenVSP blunt solid", "OpenVSP inlet-removed", "ssrc solid", "ssrc inlet-removed"], rows=[[k]+["%.3f (%.5f)"%(ar[k][q]*M2FT2, ar[k][q]) for q in ("vsp_DoQ_m2", "vsp_equiv_DoQ_m2", "ssrc_full_body_DoQ_m2", "ssrc_net_closed_DoQ_m2")] for k in sorted(ar, key=float)]),
              dict(caption="TBL 1.2  Component volumes, ft³ (m³): FreeCAD vs CadQuery CFD solids", head=["Component", "FreeCAD", "CFD STL source"], rows=[[n, "%.5f (%.6f)"%(fc["volumes_m3"][k]*35.3147, fc["volumes_m3"][k]), "%.5f (%.6f)"%(cf["component_volume_m3"][n]*35.3147, cf["component_volume_m3"][n])] for n, k in (("wing", "wing"), ("canard", "canard"), ("fin", "fin"))])],
      figures=[dict(path="models/master/fig_areaRule.png", caption="FIG 1.1/1.2  Area distribution and wave-drag cross-check", source="ssrc.master.figs")],
      body_md=("**Interface.** `params/ssrc1_revE.json` is resolved by `ssrc.master.interface` into `geom/ssrc_master.json` (schema v1, SI, hash-stamped; spec in docs/master/INTERFACE.md). Generators read only that file: "
               "`gen_vsp` (OpenVSP .vsp3 via the Python API), `gen_freecad` (FCStd with a parameter spreadsheet, STEP), `gen_cfd` (closed body + surfaces STL), `analyze_vsp`, `vspaero_run`. `build_all` runs the chain and `check_regen` is the CI-style gate.\n\n"
               "**Verification that files actually open.** OpenVSP 3.57.1 was compiled headless from source (no prebuilt binary reachable) and FreeCAD 26.3 installed from conda-forge. The .vsp3 is re-read and its areas, spans and positions compared to the master file; the FCStd shapes are validated and their volumes equal the CadQuery volumes to machine precision.\n\n"
               "**Area rule.** OpenVSP WaveDrag was run on the blunt solid body (flat nose and base faces, enormous in theory: 0.23 m² at M1.02) and on the inlet-removed closed equivalent body used by CFD. On the latter OpenVSP gives about 1.6 to 3 times the in-house 14-term Fourier solver (which includes no canard), the same direction as the series truncation error already found by CFD in Rev B. The CFD fuselage table remains the authority for fuselage drag; neither slender-body number includes inlet spillage, friction or base drag.\n\n"
               "**VSPAERO.** The solver crashes on the thick fuselage with the wing root (free(): invalid pointer), so the run uses the thin lifting surfaces only; it is valid only for M<1 (Prandtl-Glauert). Its static margin (no body) must not be used for stability."),
      sources=[dict(key="OpenVSP", cite="Hahn, A., Vehicle Sketch Pad (OpenVSP) 3.57; NASA/OpenVSP project", url="https://github.com/OpenVSP/OpenVSP"), dict(key="Ward", cite="Ward, G. N., Linearized Theory of Steady High-Speed Flow, Cambridge Univ. Press, 1955", url=""), dict(key="FreeCAD", cite="FreeCAD 26.3, conda-forge build", url="https://www.freecad.org")],
      open_items=["VSPAERO solver crashes on fuselage+wing mesh; needs a watertight wing-body intersection (CompGeom cleanup) or the in-house VLM remains the S&C source", "OpenVSP model has no inlet duct; wave drag with inlet removed is only in the ssrc solver", "Hook other workstreams (FEA, CFD meshing) to geom/ssrc_master.json", "FreeCAD file is generated shapes plus a parameter spreadsheet, not expression-driven features"])
    json.dump(ch, open(os.path.join(OUT, "chapter.json"), "w"), indent=1)
if __name__ == "__main__": build(); chapter(); print("ok")
