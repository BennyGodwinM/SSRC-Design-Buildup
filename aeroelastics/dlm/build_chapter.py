"""chapter.json for deliver/ (id flutter-dlm). Reads REPORT_DLM.md and the analysis JSON."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); md = open(os.path.join(H, "REPORT_DLM.md")).read()
ch = dict(id="flutter_dlm", title="Flutter verification: doublet-lattice analysis", owner="Verify flutter with doublet-lattice", status="draft",
 abstract="A doublet-lattice flutter model (validated against Helmbold lift slopes and Theodorsen plunge lift) built on the structures threads' FE modes replaces the piston-theory screening for Mach 0.3 to 0.95. The baseline without tip fins is flutter-free with speed margins of 6.4 to 7.6 (fin none), provided every flap is mass-balanced to zero static unbalance. The avionics balanced elevon (hinge arm 0.10) is feasible only if balanced (35 g per panel) and held by at least 35 N-m/rad of servo stiffness. Four of the eight +-45 plies of the PR #43 skin can go (8-ply skin, margin 6.4) but not more (wing 1B must stay 1.1x above the 167 Hz pivot-panel mode). Tip-fin pairs of 0.39 kg per side flutter the wing in this screening model (margin 0.55 to 0.8) and need an FE-coupled check; fins 0.20 m further forward give 2.0. The placard (M1.3 above 10,000 ft, q at most 85 kPa below) is confirmed as sufficient, and a GVT plan with revised criteria is included.",
 results=[dict(name="Fin installed first mode (FE) / flutter", us="80.7 Hz / none to Mach 0.95", si="", source="analysis/aeroelastics/dlm_results.json"),
          dict(name="Fin flutter onset (installed f1 ratio to 89.7 Hz)", us="0.74 (66 Hz), margin 1.82", si="", source="dlm_results2.json"),
          dict(name="Rudder, balanced / unbalanced (k 200)", us="1.9 to 2.1 / 1.47", si="", source="dlm_results6_p*.json"),
          dict(name="Elevon (arm 0.10) lead for zero unbalance, per panel", us="1.25 oz", si="35 g", source="dlm_results3_arm0.1.json"),
          dict(name="Elevon (arm 0.10) servo stiffness needed (Mach 0.95 SL)", us="26 lbf-ft/rad", si="35 N-m/rad", source="dlm_results6_p*.json"),
          dict(name="Wing margin, 12 / 10 / 8 / 6-ply skin (no tip fins)", us="7.6 / 7.1 / 6.4 / 0.48", si="", source="dlm_results9.json"),
          dict(name="Tip fins 0.39 kg per side, margin / fins 0.20 m forward", us="0.61 / 2.08 (corrected, disagrees with PR #40)", si="", source="dlm_results8.json"),
          dict(name="Fuselage first bending (FE)", us="58.6 Hz (below 60 Hz floor)", si="", source="fuselage/data/sizing_lean2.json")],
 tables=[dict(caption="Fin speed margin vs installed first-mode frequency", head=["Installed f1 (Hz)", "Ratio", "Worst margin"], rows=[["89.7", "1.00", "none"], ["80.7", "0.90", "none"], ["70.0", "0.78", "none"], ["66.4", "0.74", "1.82"], ["64.6", "0.72", "1.59"], ["62.8", "0.70", "1.38"]]),
         dict(caption="Wing skin plies, no tip fins", head=["Skin", "Wing 1B (Hz)", "Margin"], rows=[["12 (8 x45 + 4 x0)", "226", "7.6"], ["10", "208", "7.1"], ["8 (4 x45 + 4 x0)", "188", "6.4"], ["6 (4 x45 + 2 x0)", "159", "0.48"]]),
         dict(caption="Tip-fin cases (12-ply skin)", head=["Case", "Margin"], rows=[["0.39 kg per side, candidate position", "0.61"], ["0.15 kg per side", "0.63"], ["0.10 m forward", "0.93"], ["0.20 m forward", "2.08"]])],
 figures=[dict(path=f"figs/{f}", caption=c, source="aeroelastics/dlm/figs.py") for f, c in (("fig_dlm_valid.png", "DLM validation: steady lift slope and plunge lift"), ("fig_dlm_fin.png", "Fin margin vs installed first mode"), ("fig_dlm_flap.png", "Elevon and rudder margin vs hinge stiffness"), ("fig_dlm_mach.png", "Margin vs Mach by surface"), ("fig_dlm_rework.png", "Rev E.3 wing plies and tip-fin cases"), ("fig_dlm_tracks.png", "Predicted damping tracks for flight test"))],
 animations=[], body_md=md,
 sources=[dict(key="Albano1969", cite="Albano, E. and Rodden, W. P., A Doublet-Lattice Method for Calculating Lift Distributions on Oscillating Surfaces in Subsonic Flows, AIAA J. 7(2), 1969", url=""),
          dict(key="Rodden1998", cite="Rodden, W. P., Taylor, P. F., McIntosh, S. C., Further Refinement of the Subsonic Doublet-Lattice Method, J. Aircraft 35(5), 1998", url=""),
          dict(key="Theodorsen1935", cite="Theodorsen, T., General Theory of Aerodynamic Instability and the Mechanism of Flutter, NACA Report 496, 1935", url=""),
          dict(key="Hassig1971", cite="Hassig, H. J., An Approximate True Damping Solution of the Flutter Equation by Determinant Iteration, J. Aircraft 8(11), 1971", url=""),
          dict(key="Buzz", cite="Control-surface buzz, Aeronautical Research Council report, Cranfield Aerade 1826.2/3947", url="https://aerade.cranfield.ac.uk/handle/1826.2/3947"),
          dict(key="MIL-A-8870C", cite="MIL-A-8870C, Airplane Strength and Rigidity, Vibration, Flutter and Divergence", url="")],
 open_items=["Tip-fin flutter: FE-coupled model, interference, real attachment", "Wing engine cut-out FE", "Transonic (Mach 0.95 to 1.05) and flap buzz: CFD-coupled check and flight test", "Servo stiffness data for DA 26 and ServoMax", "Strength check of the 8-ply skin", "GVT (GVT_PLAN_DLM.md)"])
json.dump(ch, open(os.path.join(H, "chapter.json"), "w"), indent=1); print("chapter.json written")
