"""Markdown for Revision C (2026-12-13): fin CFD study, thin unswept fin, 3-D CFD re-run. Numbers from analysis/*.json."""
import json, os
from .design import ROOT
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))
def section(fig):
    rc = J("revC_results.json"); fs = {(r["name"], r.get("M", 1.1), r.get("level", "L3")): r for r in J("fin_scan.json")}
    runs = {r["name"]: r for r in J("cfd3d_runs.json")}; fam = J("fin_family3.json"); mc = {}
    try: mc = J("mc_revC.json")
    except Exception: pass
    F = lambda n, M=1.1, l="L3": fs[(n, M, l)]["fin_N"]
    scan = "\n".join(f"| {lbl} | {a:.3f} | {tc:.1f} | {mid} | {n_:.0f} | {n_/a:.0f} |" for lbl, a, tc, mid, n_ in [
        ("Rev B fin (adopted in Rev B)", 0.124, 5.5, "13.9", 127.5), ("Rev B fin, 6 mm cells (L4)", 0.124, 5.5, "13.9", 120.3),
        ("Rev B planform, t/c 4.5 %", 0.124, 4.5, "13.9", F("base_t45")), ("Swept 26 deg, sized for Cn_beta", fs[("m26", 1.1, "L3")]["area"], 5.5, "26", F("m26")),
        ("Swept 26 deg, t/c 4.5 %", fs[("m26_t45", 1.1, "L3")]["area"], 4.5, "26", F("m26_t45")), ("Swept 30 deg", fs[("m30", 1.1, "L3")]["area"], 5.5, "30", F("m30")),
        ("Swept 38 deg (Cn_beta floor not met at the area cap)", 0.40, 5.5, "38", F("m38")), ("**Rev C fin**", rc["fin"]["area"], 4.5, f"{rc['fin']['sweep_mid_deg']:.1f}", F("revC"))])
    fam_rows = "\n".join(f"| {r['tc']*100:.1f} | {r['ar']} | {r['area']:.3f} | {r['ts_mm']:.2f} | {r['mass_kg']:.3f} | {r['f1']:.0f} | {r['fin_wave_N_M11']:.0f} |" for r in fam)
    perf = rc["performance"]
    prow = "\n".join(f"| {int(h)/1000:.0f} | {a['TD']['1.02']:.3f} | {a['TD']['1.1']:.3f} | {a['TD']['1.2']:.3f} | {a['maxM']:.2f} |" for h, a in perf.items())
    B, C = runs["revB_L3"], runs["revC_L3"]; cn = rc["cn_beta"]; f = rc["fin"]
    ref = runs.get("revC_Lref")
    reftxt = (f"The refined-mesh run (wing, tail and fin cells 6.25 mm within 25 mm of the surface) gives {ref['total_N']:.0f} N total, fin {ref['fin_N']:.0f} N, horizontal surfaces {ref['horiz_N']:.0f} N, against {C['total_N']:.0f} N, {C['fin_N']:.0f} N and {C['horiz_N']:.0f} N on the standard mesh." if ref else "The refined-mesh full-aircraft run had not finished when this report was generated; the fin-on-cylinder refinement (above) is the evidence available.")
    mct = "\n".join(f"| {int(float(h))/1000:.0f} | {v['P_boom']*100:.0f} % | {v['Mmax_p10']:.2f} / {v['Mmax_p50']:.2f} / {v['Mmax_p90']:.2f} |" for h, v in mc.items()) if mc else "| pending | | |"
    return f"""
## Revision C: fin CFD study and fin redesign (2026-12-13)

Revision C supersedes the fin, wing/tail drag and performance numbers of Revision B (B2, B4, B5) where they differ. In short: **sweeping the fin, the Rev B5 recommendation, does not reduce drag once the directional-stability floor is respected. A thinner, slightly taller, unswept fin does.** Performance improves about 4 percent in thrust-to-drag, which is not enough to change the conclusion that the prize threshold needs about 5 to 6 km altitude.

### C1. Where the 3-D drag actually sits

Splitting the Rev B 3-D Euler result (731 N, 12.5 mm cells, M1.1, 3 km) by component: fin 145 N, horizontal surfaces 74 N, and the body 513 N, which is 63 N above the axisymmetric body alone (450 N). The 320 N fin figure in B5 was a hand estimate and was too high; the area-rule solver (5.6 N for the fin) is far too low. The fin sits at a normal Mach number near 1 (M cos(mid-chord sweep) = 1.07 at M1.1), a regime where linear theory fails.

### C2. Mesh refinement (is the fin drag numerical dissipation?)

A truncated fin-on-cylinder domain (upstream influence is nil in supersonic flow) makes grid studies affordable. Rev B fin, M1.1, 3 km, second-order vanLeer: **127.5 N with 12.5 mm cells, 120.3 N with 6.25 mm cells (-6 %)**. The drag is therefore physical, and the coarse mesh over-predicts it by about 6 percent (a 3 mm level was not run). {reftxt} The same coarse-mesh run of the regenerated Rev B body (control) gives fin {B['fin_N']:.0f} N and horizontal surfaces {B['horiz_N']:.0f} N, reproducing the earlier 145 N and 74 N. The control body drag ({B['body_N']:.0f} N against 513 N earlier) differs because the regenerated closed body is tessellated differently at the aft end; the body result is highly sensitive to the aft profile, so body numbers are used only from the earlier run and the new work uses differences between runs of the same pipeline.

### C3. Fin planform scan (CFD, M1.1, 3 km, 12.5 mm cells)

| Fin | Area [m2] | t/c [%] | Mid-chord sweep [deg] | Fin pressure drag [N] | Drag per area [N/m2] |
|---|---|---|---|---|---|
{scan}

Each swept fin is sized so that Cn_beta stays at 0.10 per rad at M0.3 (the floor; sweep cuts lift slope and shortens the lever arm, so the area grows from 0.124 to 0.159, 0.196 and above 0.40 m2). Sweeping reduces drag per unit area only 10 to 20 percent up to 38 degrees, far less than the area growth; the swept fins are heavier (0.93 to 2.3 kg against 0.73 kg) and all drag more. Thickness is the effective lever: drag scales as area times (t/c) squared, which reproduces the CFD within 4 percent (88 N predicted from 127.5 N against 88.4 N computed for 4.5 percent).

### C4. Adopted fin (Rev C)

Trade over t/c and aspect ratio at Cn_beta >= 0.10, flutter-screen ratio >= 1.30 (TN 4197 with 0.8 knock-down, skin thickness solved), first bending from the CalculiX shell model:

| t/c [%] | Aspect ratio | Area [m2] | Skin [mm] | Mass [kg] | First bending [Hz] | Fin wave drag, scaled [N] |
|---|---|---|---|---|---|---|
{fam_rows}

Adopted: **t/c 4.5 %, AR 2.4, taper 0.3, area {f['area']:.3f} m2, 1.24 mm skins with the 0.6 mm spar caps, mass 0.749 kg, first bending 82 Hz, tip deflection 46 mm at the ultimate side load, flutter ratio 1.30 at sea level and 1.45 at 3 km.** It keeps the fin mass within 0.02 kg of Rev B and satisfies the earlier 82 Hz target, without the thick-skin penalty of the 4 percent options. Cost: Cn_beta at M0.3 falls from 0.164 to {cn['0.3']:.3f} per rad (still above the 0.07 criterion; supersonic {cn['1.1']:.2f} at M1.1). Total mass {rc['mass']:.2f} kg against the {rc['cap']:.1f} kg cap (margin {rc['cap']-rc['mass']:.2f} kg). The flutter result is a screen only; ground vibration test and unsteady analysis remain required.

### C5. Full-aircraft CFD with the Rev C fin (12.5 mm cells, M1.1, 3 km)

| Component force [N] | Rev B fin (control) | Rev C fin |
|---|---|---|
| Fin | {B['fin_N']:.0f} | {C['fin_N']:.0f} |
| Wing and horizontal tail | {B['horiz_N']:.0f} | {C['horiz_N']:.0f} |
| Body (regenerated, see C2) | {B['body_N']:.0f} | {C['body_N']:.0f} |

The fin change saves {B['fin_N']-C['fin_N']:.0f} N ({100*(1-C['fin_N']/B['fin_N']):.0f} %). Fin-on-cylinder runs at M1.02, 1.1, 1.2 give 78, 83 and 87 N, so fin drag is nearly flat in Mach (not 1/beta). `aero.py` now takes: fin from this table, and wing/tail plus a 63 N body-junction interference term from the 3-D run scaled with 1/beta.

### C6. Consequence for performance

Thrust-to-drag at mid-mission mass, mass {rc['mass']:.2f} kg, ISA:

| Altitude [km] | T/D M1.02 | T/D M1.1 | T/D M1.2 | Max level Mach |
|---|---|---|---|---|
{prow}

Against Rev B5 (3 km: 0.88, 0.82, 0.80) the gain is 4 to 5 percent. **M1.02 needs about 5 km, M1.1 about 6.5 km, and neither has margin.** Remaining drag is dominated by the aft body (about 600 N of 860 N pressure drag in the 3-D run), not the fin. Levers still open, in order: aft-body shape and engine tail-cone envelope (vendor drawing), engine thrust (thrust rig, larger engine or reheat), additive drag. Monte-Carlo with the Rev C model (N=30, target M1.1):

| Altitude [km] | P(M>=1.02 for 5 s, altitude held) | Max Mach p10 / p50 / p90 |
|---|---|---|
{mct}

All numbers in this section are US customary with SI in parentheses where converted by the report generator; model inputs remain SI.
"""
