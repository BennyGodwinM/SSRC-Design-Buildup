"""Write chapter.json for deliver/ (schema in deliver/README.md, PR #15)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(H, "..", "analysis", "aeroelastics", "results.json")))
md = open(os.path.join(H, "REPORT.md")).read()
mc = R["fin_mc"]; rows = mc["rows"]
def pr(r0): s = [x for x in rows if x["r"] >= r0]; return sum(x["worst"] >= 1.15 for x in s)/max(len(s), 1)
ch = dict(id="flutter", title="Aeroelasticity and flutter", owner="Clear Rev E flutter and aeroelastics", status="draft",
 abstract="Ritz plate modes validated against CalculiX (within 5 %) feed corrected-piston and quasi-steady line-load flutter models. The fin is the critical surface: it clears the 1.15 speed margin if its installed first mode is at least 67 Hz (0.90 of 74 Hz clamped) and loses it near 63 Hz. The wing shows no flutter, divergence or reversal; the canard shows none either, but a pivot at 30 % chord needs 26 lbf-ft (35 N-m) of servo torque at 10 deg, so a pivot at 0.35 to 0.45 of exposed MAC (x about 0.75 to 0.76 m) is recommended. SAS-fuselage coupling is benign for fuselage f1 of at least 60 Hz.",
 results=[dict(name="Fin first mode, clamped / required installed", us="74 Hz / 67 Hz", si="74 Hz / 67 Hz", source="analysis/aeroelastics/results.json"),
          dict(name="Fin Martin TN 4197 margin, sea level / 10,000 ft", us="1.43 / 1.44", si="", source="ssrc/flutter.py"),
          dict(name="Fin flutter pass probability, installed ratio >= 0.90 / 0.85 / all", us=f"{pr(0.9)*100:.0f} % / {pr(0.85)*100:.0f} % / {mc['P_ge_req']*100:.0f} %", si="", source="Monte-Carlo N=150"),
          dict(name="Wing first mode (exposed panel)", us="377 Hz", si="377 Hz", source="analysis/aeroelastics/results.json"),
          dict(name="Canard hinge moment, 10 deg, worst case M0.9-1.3 (root-chord 30 % pivot at M1.3 / 0.45 MAC pivot)", us="26.2 / 3.8 lbf-ft", si="35.5 / 5.2 N-m", source="analysis/aeroelastics/results.json"),
          dict(name="Fuselage mode 1 (t_eff 0.4 to 1.2 mm)", us="64 to 111 Hz", si="", source="ae_beam.py"),
          dict(name="SAS loop gain at fuselage mode 1, worst case", us="-10.5 dB", si="", source="ae_beam.py"),
          dict(name="Placard recommended", us="M1.3 above 10,000 ft; q <= 1,775 psf below", si="85 kPa", source="REPORT.md R5")],
 tables=[dict(caption="Ritz vs CalculiX first four modes (Hz)", head=["Surface", "Ritz", "CalculiX", "Max error"], rows=[["Wing", "277/670/809/1202", "275/677/828/1246", "3.5 %"], ["Canard", "540/1357/2007/2778", "540/1359/2063/2838", "2.7 %"], ["Fin", "68/230/376/525", "68/234/370/551", "4.7 %"]]),
         dict(caption="Fin flutter margin vs installed stiffness (sea level)", head=["Installed f1 ratio", "Line-load margin", "Martin margin"], rows=[["1.00", "no flutter", "1.43"], ["0.90", "no flutter", "1.28"], ["0.85", "0.72", "1.21"], ["0.80", "0.73", "1.14"], ["0.70", "0.69", "1.00"]])],
 figures=[dict(path=f"figs/{f}", caption=c, source="aeroelastics/ae_figs.py") for f, c in (("fig9_1_vg_fin.png", "Fin V-g and V-f, nominal and 0.85 installed stiffness"), ("fig9_2_fin_attach.png", "Fin margin versus installed stiffness"), ("fig9_3_envelope.png", "Flight envelope, placard and fin flutter speed"), ("fig9_4_canard.png", "Canard aero hinge stiffness and pitch mode"), ("fig9_5_sas.png", "Fuselage modes and SAS loop gain"), ("fig9_6_modes.png", "First mode of each exposed panel"))],
 animations=[], body_md=md,
 sources=[dict(key="Martin1958", cite="Martin, D. J., NACA TN 4197, Summary of Flutter Experiences as a Guide to the Preliminary Design of Lifting Surfaces on Missiles, 1958", url=""),
          dict(key="Ashley1956", cite="Ashley, H. and Zartarian, G., Piston Theory, J. Aeronautical Sciences 23(12), 1956", url=""),
          dict(key="Yates1988", cite="Yates, E. C. Jr., AGARD-R-765, AGARD Standard Aeroelastic Configurations, Wing 445.6, 1988", url="https://ntrs.nasa.gov/citations/19880001820"),
          dict(key="MIL-A-8870C", cite="MIL-A-8870C, Airplane Strength and Rigidity, Vibration, Flutter and Divergence", url=""),
          dict(key="Zimmerman1964", cite="Zimmerman, N. H. and Weissenburger, J. T., J. Aircraft 1(4), 1964", url="")],
 open_items=["Doublet-lattice / CFD-coupled flutter check M0.8 to 1.3 (0.75 dip knock-down is assumed)", "Wing FEA with engine cut-out and carry-through", "Fin root attachment stiffness from real fuselage FE", "Servo and linkage dynamic stiffness from chosen servos", "GVT (GVT_PLAN.md) to replace assumed fuselage t_eff, damping and free-play", "Adopt canard pivot move (R2) and placard (R5) in the Rev E integration"])
json.dump(ch, open(os.path.join(H, "chapter.json"), "w"), indent=1); print("chapter.json written")
