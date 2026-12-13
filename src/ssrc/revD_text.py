"""Markdown for Revision D (2026-12-13): body-fitted aft-body CFD, aft-body redesign, engine-thrust study. Numbers from analysis/revD_results.json."""
import json, os
from .design import ROOT
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))

def section(fig, REFS):
    ref = lambda key: next(i+1 for i, (t, u) in enumerate(REFS) if key in t)
    r_tj150, r_tj200, r_mw54, r_osu, r_p1000, r_tj100 = ref("TJ150"), ref("TJ200"), ref("Wren MW54"), ref("P100-RX"), ref("P1000-PRO data"), ref("TJ100")
    Rr = lambda n: f"[R{n}]"
    R = J("revD_results.json"); C, D, A, E = R["revC"], R["revD"], R["aft"], R["engines"]; mc = R.get("mc", {})
    b = lambda t, M="1.1", f="0.35": A[f"{t}_M{M}_f{f}"]["body"]
    scan_rows = [("Rev C aft body (knots + 14 mm wall)", "base", "Reference"), ("Knot-free: engine envelope alone defines the aft body", "kf", "Isolates the envelope"),
                 ("... taper exponent 1.5 (fast early closure)", "kf_n15", "Worse"), ("... taper exponent 0.6 (late closure)", "kf_n06", "Worse"),
                 ("... wall over engine 14 to 8 mm", "kf_w4", "Largest single lever"), ("... wall 6 mm", "w2", "Limit of the idea (little clearance)"),
                 ("8 mm wall, exponent 1.25", "w4_n12", "Straight taper is best"), ("8 mm wall, exponent 0.8", "w4_n08", "Straight taper is best"),
                 ("8 mm wall, taper starts at 45 % of engine length", "w4_fr45", "Envelope risk: engine tail-cone not as tapered as assumed"),
                 ("**Rev D: 8 mm wall, engine 0.2 m forward (tail gap 0.3 m)**", "w4_tg30", "Adopted"), ("Rev D with late taper start (45 %)", "w4_tg30_fr45", "Rev D envelope-risk case"),
                 ("Engine 0.4 m forward (tail gap 0.5 m)", "w4_tg50", "Needs 0.17 m wing shift, high stability margin"), ("Body 0.4 m longer, engine unmoved", "w4_L32", "Costs 0.4 m of shell and tail arm")]
    scan = "\n".join(f"| {l} | {b(t):.0f} | {100*(b(t)/b('base')-1):+.0f} | {n} |" for l, t, n in scan_rows if f"{t}_M1.1_f0.35" in A)
    cd = D["bd"]; cdC = C["bd"]
    bd_rows = "\n".join(f"| {nm} | {cdC['1.1'][k]:.0f} | {cd['1.1'][k]:.0f} | {cd['1.02'][k]:.0f} | {cd['1.2'][k]:.0f} |" for nm, k in (("Skin friction", "friction"), ("Body pressure drag (CFD, incl. lip)", "body_cfd"), ("Wing, tails, fin and interference (CFD increments)", "wing_tail_fin"), ("Base", "base"), ("Induced", "induced"), ("**Total**", "total")))
    st = lambda X, M, k: X["stab"][M][k]
    stab_rows = "\n".join(f"| M{M} | {st(C, M, 'SM_pct'):.0f} / {st(D, M, 'SM_pct'):.0f} | {st(C, M, 'Cn_b'):.2f} / {st(D, M, 'Cn_b'):.2f} | {st(C, M, 'delta_deg'):.2f} / {st(D, M, 'delta_deg'):.2f} |" for M in ("0.3", "0.95", "1.1", "1.2"))
    hs = sorted(D["perf"], key=int)
    td_rows = "\n".join(f"| {int(h)/1000:.0f} | {C['perf'][h]['TD']['1.02']:.2f} / **{D['perf'][h]['TD']['1.02']:.2f}** | {C['perf'][h]['TD']['1.1']:.2f} / **{D['perf'][h]['TD']['1.1']:.2f}** | {C['perf'][h]['TD']['1.2']:.2f} / **{D['perf'][h]['TD']['1.2']:.2f}** | {C['perf'][h]['maxM']:.2f} / **{D['perf'][h]['maxM']:.2f}** | {D['perf'][h]['maxM_m15']:.2f} |" for h in hs)
    eng_rows = "\n".join(f"| {e['label']} | {e['thrust_sl']:.0f} | {e['mass_engine']:.1f} | {e['mass_total']:.1f} | {e['margin']:+.2f} | {e['TD']['3000_1.1']:.2f} | {e['TD']['5000_1.1']:.2f} | {e['TD']['3000_1.2']:.2f} |" for k, e in E.items() if not k.startswith("_") and k != "P550AB")
    sens = E["_sens_3km"]
    sens_rows = "\n".join(f"| {n} | {v['1.02']:.2f} | {v['1.1']:.2f} | {v['1.2']:.2f} |" for n, v in sens.items())
    mct = "\n".join(f"| {int(float(h))/1000:.0f} | {v['P_boom']*100:.0f} % | {v['Mmax_p10']:.2f} / {v['Mmax_p50']:.2f} / {v['Mmax_p90']:.2f} |" for h, v in mc.items()) if mc else "| (not run) | | |"
    R3 = {r["name"]: r for r in J("cfd3d_runs.json")}
    ab = E["P1000AB"]; p550 = E["P550AB"]
    return f"""
## Revision D: aft-body redesign and engine-thrust study (2026-12-13)

Revision D supersedes the aft-body, fuselage drag, mass, centre-of-gravity and performance numbers of Revision C. **Result: the body pressure drag at M1.1 falls from {b('base')+16:.0f} N to {b('w4_tg30')+16:.0f} N (lip included) and total drag at M1.1 and 9,800 ft (3 km) falls from {cdC['1.1']['total']:.0f} N to {cd['1.1']['total']:.0f} N. The thrust-to-drag ratio at M1.1 rises from {C['perf']['3000']['TD']['1.1']:.2f} to {D['perf']['3000']['TD']['1.1']:.2f} at 3 km ({D['perf']['5000']['TD']['1.1']:.2f} at 5 km). M1.1 is now reachable at 3 km (a {100*(D['perf']['3000']['TD']['1.1']-1):.0f} percent pass, thin), the prize threshold (M1.02) has {100*(D['perf']['3000']['TD']['1.02']-1):.0f} percent margin at 3 km and {100*(D['perf']['5000']['TD']['1.02']-1):.0f} percent at 5 km, and the M1.2 stretch is marginal at 3 km ({D['perf']['3000']['TD']['1.2']:.2f}) and {100*(D['perf']['5000']['TD']['1.2']-1):.0f} percent at 5 km.** A full-aircraft 3-D CFD run of the Rev D layout (D4) confirms the reduction (total 861 N to 619 N in the same pipeline) but shows the fin and horizontal tail 30 N worse; that is included. No larger engine or reheat module fits within the 55 lb cap (D7).

### D1. Where the Rev C aft-body drag came from

The body-fitted axisymmetric CFD (open sharp-lip inlet, duct, engine-face demand, jet; second-order rhoCentralFoam; verified against Taylor-Maccoll, three meshes within 2 percent; see B3) integrates to the outer-wall pressure drag. Plotting its cumulative value along the body ({fig('revD_aftbody.png', 'Figure D1. Body profiles and cumulative outer-wall pressure drag (axisymmetric body-fitted CFD, M1.1, 9,800 ft).')}) shows that the forebody and the cylindrical engine bay cost only about 40 N of the {b('base'):.0f} N: **{b('base')-43:.0f} N (90 percent) is generated in the last 0.55 m, where the shell closes from 0.131 m radius to 0.062 m.** Two things set that drag: the area being closed (the shell was 14 mm outboard of the engine casing, so the closure started at radius 0.131 m instead of 0.125 m) and the length over which it closes (boat-tail drag scales roughly as area change squared over length).

### D2. Aft-body scan (body-fitted CFD, M1.1, 9,800 ft, f = 0.35 mesh, about 100 s per case)

| Variant | Outer-wall drag [N] | vs Rev C [%] | Note |
|---|---|---|---|
{scan}

{fig('revD_aftscan.png', 'Figure D2. Outer-wall pressure drag of the aft-body variants.')}

Reading the scan: (1) wall thickness over the engine is the strongest lever: 14 to 8 mm radial wall (casing radius 117 mm, so the shell sits at 125 mm) cuts 29 percent of the knot-free drag (23 percent of the Rev C drag) because the closed area scales with radius squared. (2) A straight conical tailpipe fairing is best; curved closures in either direction cost 3 to 7 percent. (3) Moving the engine forward lengthens the tailpipe fairing and cuts drag a further 27 percent for 0.2 m. The price is that the tailpipe between the engine nozzle and the exit becomes a 0.3 m heat-resistant duct (0.2 kg assumed, 0.5 percent thrust loss assumed). (4) **Risk:** if the real engine tail cone does not allow the fairing to start 20 percent into the engine length (the vendor drawing is still missing), a 45 percent start adds 40 N for the Rev D body and 120 N for the 8 mm shell alone.

### D3. Adopted Rev D configuration

Changes in `params/ssrc1.json`: aft fuselage knots removed so that the engine envelope defines the aft body; radial wall over the engine casing 14 to 8 mm (`engine.wall_extra_m`); tail gap 0.1 to 0.3 m (engine face moves 0.2 m forward); wing root leading edge moved 0.14 m forward so that the subsonic static margin stays near the Rev C value (it rises from {C['stab']['0.3']['SM_pct']:.0f} to {D['stab']['0.3']['SM_pct']:.0f} percent, because the slimmer shell is also less destabilising); installation loss 0.94 to 0.935 for the longer tailpipe; tailpipe mass 1 kg/m for the extra 0.2 m; fin trimmed from 0.109 to 0.090 m2 (see below); fuel closed to {D['fuel']:.2f} kg for M1.1 (was 4.09 kg). Mass {D['mass']:.2f} kg (Rev C {C['mass']:.2f} kg), margin to the 24.9 kg cap {24.9-D['mass']:.2f} kg. Centre of gravity {D['x_cg']:.2f} m ({100*D['x_cg']/D['L']:.0f} % of length; Rev C {C['x_cg']:.2f} m).

| Mach | Static margin [%] Rev C / D | Cn_beta [1/rad] Rev C / D | Trim tail deflection [deg] Rev C / D |
|---|---|---|---|
{stab_rows}

Moving the engine forward raises the directional stability: Cn_beta at M0.3 would be 0.69 with the Rev C fin, against the 0.10 floor used to size it. **The fin is therefore trimmed from 0.109 to 0.090 m2** (same aspect ratio 2.4, taper 0.3, t/c 4.5 percent; skin re-solved to 1.12 mm so the flutter-screen ratio stays at 1.30 at sea level and 1.44 at 3 km; mass 0.587 kg against 0.747 kg; first bending 91 Hz, 41 mm tip deflection and 153 MPa root skin stress at the ultimate side load in the CalculiX shell model). Cn_beta at M0.3 stays {st(D, '0.3', 'Cn_b'):.2f}, three times the floor. The fin drag is scaled with area from the Rev C fin CFD (drag follows area times (t/c)^2); this scaling was not re-run in CFD.

### D4. CFD drag table for the Rev D body (axisymmetric, f = 0.5 mesh)

| Mach | Lip [N] | Outer wall [N] | Base [N] | D/q [m2] |
|---|---|---|---|---|
{chr(10).join(f"| {M} | {v['lip_N']:.1f} | {v['body_N']:.0f} | {v['base_N']:.0f} | {v['DoQ']:.5f} |" for M, v in sorted(__import__('json').load(open(os.path.join(ROOT, 'params', 'ssrc1.json')))['cfd_fuselage']['table'].items()))}

`aero.py` takes the fuselage pressure drag from this table (previously M1.1, 1.2, 1.3 only; M1.02 is new, so the table is no longer held flat below M1.1). The wing, tail and fin increments are those of the Rev C 3-D CFD (see C5) scaled with 1/beta and then rescaled with the Rev D 3-D run (D4b).

### D4b. Full-aircraft 3-D CFD check (same pipeline as Rev C: closed equivalent body, 12.5 mm cells, M1.1, 9,800 ft)

| Component force [N] | Rev C (revC_L3) | Rev D (revD_L3, Rev C fin 0.109 m2) | Change |
|---|---|---|---|
| Total | {R3['revC_L3']['total_N']:.0f} | {R3['revD_L3']['total_N']:.0f} | {R3['revD_L3']['total_N']-R3['revC_L3']['total_N']:+.0f} |
| Body (closed equivalent) | {R3['revC_L3']['body_N']:.0f} | {R3['revD_L3']['body_N']:.0f} | {R3['revD_L3']['body_N']-R3['revC_L3']['body_N']:+.0f} |
| Fin | {R3['revC_L3']['fin_N']:.0f} | {R3['revD_L3']['fin_N']:.0f} | {R3['revD_L3']['fin_N']-R3['revC_L3']['fin_N']:+.0f} |
| Wing and horizontal tail | {R3['revC_L3']['horiz_N']:.0f} | {R3['revD_L3']['horiz_N']:.0f} | {R3['revD_L3']['horiz_N']-R3['revC_L3']['horiz_N']:+.0f} |

The independent 3-D pipeline confirms the aft-body result: the body drops by {R3['revC_L3']['body_N']-R3['revD_L3']['body_N']:.0f} N (the body-fitted axisymmetric open-inlet CFD gives {b('base')-b('w4_tg30'):.0f} N; the larger 3-D figure is not credited, because the closed equivalent body is sensitive to aft tessellation, see C2) and the total falls {R3['revC_L3']['total_N']-R3['revD_L3']['total_N']:.0f} N. The fin and the horizontal surfaces, however, get worse: the fin by {R3['revD_L3']['fin_N']-R3['revC_L3']['fin_N']:.0f} N and the horizontal surfaces by {R3['revD_L3']['horiz_N']-R3['revC_L3']['horiz_N']:.0f} N, because the wing moved forward and the shell is slimmer at the fin and tail. Both increments are carried into the drag model (fin table x1.23, horizontal-surface term x1.14; the body-junction interference term is held), and the fin is then trimmed to 0.090 m2 as above.

### D5. Drag budget and performance

| Drag at 9,800 ft, mid-mission mass [N] | Rev C M1.1 | Rev D M1.1 | Rev D M1.02 | Rev D M1.2 |
|---|---|---|---|---|
{bd_rows}

Skin friction is now the largest item ({100*cd['1.1']['friction']/cd['1.1']['total']:.0f} percent at M1.1), followed by the body pressure drag ({100*cd['1.1']['body_cfd']/cd['1.1']['total']:.0f} percent) and the wing/tail/fin set ({100*cd['1.1']['wing_tail_fin']/cd['1.1']['total']:.0f} percent). The remaining body pressure drag is mostly the unavoidable closure area (engine casing radius 117 mm against the 56 mm nozzle) and the inlet lip.

| Altitude [km] | T/D M1.02 (Rev C / D) | T/D M1.1 | T/D M1.2 | Max level Mach | Max Mach with 15 % thrust margin (D) |
|---|---|---|---|---|---|
{td_rows}

{fig('revD_td_altitude.png', 'Figure D3. Thrust-to-drag versus test altitude, Rev C (dashed) against Rev D (solid).')}

### D6. Monte-Carlo (Rev D, M1.1 design point, N = 24 per altitude)

| Altitude [km] | P(M>=1.02 for 5 s, altitude held) | Max Mach p10 / p50 / p90 |
|---|---|---|
{mct}

Uncertainty terms are unchanged (drag factor sigma 12 percent, thrust sigma 6 percent, ISA offset, mass, Cm_alpha). The error model does not include the systematic risks listed in D8.

### D7. Engine-thrust study: bigger engine and reheat

Options compared at the same airframe drag (Rev D body; for larger-diameter engines the body pressure drag is scaled with frontal area, which is a first-order correction). Mass includes the engine allowance for ECU, pump and valves and the re-closed mission fuel.

| Engine | Static thrust [N] | Engine mass [kg] | Aircraft mass [kg] | Margin to 24.9 kg [kg] | T/D M1.1 at 3 km | T/D M1.1 at 5 km | T/D M1.2 at 3 km |
|---|---|---|---|---|---|---|---|
{eng_rows}

{fig('revD_engines.png', 'Figure D4. Engine options: thrust-to-drag at M1.1 against mass margin to the 55 lb cap.')}

- **Larger engines are out.** The PBS TJ100 (1.1 to 1.25 kN, 17.6 kg) {Rr(r_tj100)} and TJ150 (1.5 kN, 17.1 kg) {Rr(r_tj150)} weigh 5 to 6 kg more than the P1000 {Rr(r_p1000)} and put the aircraft 4.7 to 5.3 kg over the cap even with the larger body drag not fully counted; the TJ200 (2.28 kN, 28 kg) {Rr(r_tj200)} is out of the question. Mass flow and SFC of the PBS engines are assumed.
- **Reheat helps thrust but not mass.** A reheat module (1450 K, 0.85 combustion efficiency, 5 percent cold-flow pressure loss, variable-area nozzle) adds {100*(ab['T']['3000_1.1']/E['P1000']['T']['3000_1.1']-1):.0f} percent to installed thrust at M1.1 (about {ab['T']['3000_1.1']:.0f} N against {E['P1000']['T']['3000_1.1']:.0f} N) and lifts T/D at M1.1 to {ab['TD']['3000_1.1']:.2f} at 3 km, enough for M1.2 with a 15 percent margin. The assumed 2.4 kg and 0.45 m module puts the aircraft {abs(ab['margin']):.1f} kg over the cap. Published small-engine reheat work is discouraging: the Wren MW54 afterburner showed no marked temperature rise because of poor flame quality {Rr(r_mw54)}, and an AFRL-sponsored JetCat P100 study rejected reheat for flame-holding, thermal fatigue, low compressor pressure ratio and weight {Rr(r_osu)}. Reheat is therefore recorded as a technology-development option, not a baseline.
- **Smaller engine with reheat fails.** A P550 with a reheat module (about 7.6 kg, 4.9 kg lighter than the baseline propulsion) reaches only T/D {p550['TD']['3000_1.02']:.2f} at M1.02 and 3 km and {p550['TD']['5000_1.02']:.2f} at 5 km, even after crediting its smaller body (frontal area 0.56 times, body pressure drag scaled), and its mission cannot be closed in the model.
- **No hot-rodding headroom.** The cycle calibrated to the static thrust has a static exhaust temperature of {E['_egt_static_C']:.0f} C, already above the 750 C maximum on the P1000 data sheet {Rr(r_p1000)}. Either the cycle model under-predicts the turbine temperature drop or the engine is not operated at the model's turbine inlet temperature; this must be settled on the thrust rig (`docs/thrust_rig_test_plan.md`) because it also bounds the thrust at M1.1.

Sensitivity of T/D (baseline engine, 3 km, mid-mission mass):

| Case | M1.02 | M1.1 | M1.2 |
|---|---|---|---|
{sens_rows}

A 50 K turbine-inlet-temperature loss, or an installation efficiency of 0.90, removes the M1.1 margin at 3 km. This is why the recommended test altitude stays 4 to 5 km even though 3 km now closes on paper.

### D8. Open items and caveats

1. The 3-D check (D4b) used the standard 12.5 mm mesh and the untrimmed 0.109 m2 fin; a refined-mesh run (about 5 h on 4 cores) and a run with the trimmed 0.090 m2 fin are still to do. The 3-D body drop (273 N) is larger than the axisymmetric one (182 N) and is not credited.
2. Engine tail-cone envelope and engine radial clearance (8 mm shell over the casing, 4 mm shell plus 4 mm gap assumed) need the vendor drawing and a heat-shield design; if the clearance cannot be 8 mm the drag rises about 10 to 20 N per mm (3 to 6 percent of the body drag).
3. The tailpipe thrust loss (0.5 percent) and mass (0.2 kg) are assumptions; the thermal design of a 0.3 m hot-gas duct inside a composite shell is unresolved.
4. The CFD is Euler: skin friction is added from correlations, the shell closure is inviscid, and base and jet interference are only partly resolved (base force +20 N at M1.1 in the CFD against the empirical base drag in the model). Body drag from the f = 0.35 (3,200 cells) and f = 0.5 (6,700 cells) meshes agrees within 2 percent (Rev C body 417 and 425 N; Rev D body 235 N on both).
5. M1.02 body drag is taken from a steady run that is close to the sonic transition; treat it to +/- 20 percent.
6. Next levers: skin friction ({cd['1.1']['friction']:.0f} N, the largest term), the wing/tail/fin set ({cd['1.1']['wing_tail_fin']:.0f} N), thrust-rig data for the real thrust at M1.1, and the refined full-aircraft CFD.
"""
