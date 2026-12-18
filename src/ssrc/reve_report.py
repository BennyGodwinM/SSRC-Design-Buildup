"""Rev E design review (single-file HTML, Benny brand light mode, US units with SI in parentheses) + PDF + workbook.
python3 -m ssrc.reve_report -> docs/revE/SSRC1_RevE_Report.html/.pdf, docs/revE/SSRC1_RevE_Workbook.xlsx"""
import json, os, base64, datetime
from .design import ROOT, Design
from .reve import load_E, RevE, canard_surface
FT, LB, FT2, KT = 3.28084, 2.20462, 10.7639, 1.94384
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))
def img(n): return "data:image/png;base64,"+base64.b64encode(open(os.path.join(ROOT, "figures", "revE", n), "rb").read()).decode()
def lbf(N): return f"{N*0.224809:,.0f} lbf ({N:,.0f} N)"
def kg(x): return f"{x*LB:.2f} lb ({x:.2f} kg)"

CSS = """:root{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:40px 24px 80px}h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:6px 0 8px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:42px 0 6px;border-top:1px solid var(--bd);padding-top:18px}
h3{font:600 15px 'IBM Plex Sans';margin:20px 0 4px}.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}
.pill{display:inline-block;border:1px solid var(--bl);color:var(--bl);border-radius:99px;padding:1px 9px;font:11px 'IBM Plex Mono',monospace;margin-right:6px}.pill.am{border-color:var(--am);color:var(--am)}
.wm{font:700 20px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em}.rule{width:48px;height:1.5px;background:var(--bf);margin:6px 0 18px}
table{border-collapse:collapse;width:100%;margin:8px 0 4px;font-size:13px}th,td{text-align:left;padding:5px 8px;border-bottom:1px solid var(--bd);vertical-align:top}th{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase;letter-spacing:.05em}
td.n{font-family:'IBM Plex Mono',monospace;text-align:right}.cap{font:11px 'IBM Plex Mono',monospace;color:var(--mu);margin:2px 0 16px}figure{margin:16px 0}figure img{width:100%;border:1px solid var(--bd);border-radius:12px}
.key{color:var(--am);font-weight:600}footer{margin-top:60px;border-top:1px solid var(--bd);padding-top:12px;color:var(--mu);font:12px 'IBM Plex Mono',monospace}code{font:12px 'IBM Plex Mono',monospace;background:var(--sf);padding:1px 5px;border-radius:6px}
.eq{margin:8px 0;font-style:italic}ul{padding-left:20px}@media print{main{max-width:none}h2{break-after:avoid}figure{break-inside:avoid}}"""

def tbl(head, rows, nums=()):
    h = "".join(f"<th>{c}</th>" for c in head); b = ""
    for r in rows: b += "<tr>"+"".join(f'<td class="{"n" if i in nums else ""}">{c}</td>' for i, c in enumerate(r))+"</tr>"
    return f"<table><tr>{h}</tr>{b}</table>"
def fig(n, cap, key):
    return f'<figure><img src="{img(key)}" alt="{cap}"><div class="cap">{n} {cap}</div></figure>'

def build():
    P = load_E(); o = J("revE_results.json"); ev = J("revE_eval.json"); pf = J("revE_perf.json"); tr = J("layout_trade.json") if os.path.exists(os.path.join(ROOT, "analysis", "layout_trade.json")) else None
    R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; can = canard_surface(P); L = d.L
    sm = lambda mode, frac, aft, M: [r for r in o["sm_table"] if r["mode"] == mode and r["fuel_frac"] == frac and r["aft"] == aft][0]["SM"][str(M)]
    vi = o["vlm_interference"]["0.2"]; cfd = pf.get("cfd")
    runs = {r["name"]: r for r in J("cfd3d_runs.json")}; ce = runs.get("revE_L3")
    today = datetime.date.today().isoformat()
    td = {(r["h"], r["M"]): r for r in pf["rows"]}
    H = []; A = H.append
    A(f'<main><div class="tag">SSRC-1 · Rev E · canard-delta</div><h1>Rev E design review: canard-delta configuration</h1><div class="rule"></div>'
      f'<span class="pill">DRAFT</span><span class="pill am">OVERNIGHT 2026-12-13</span><span class="pill">FIRST-ORDER MODELS</span>')
    # ---------------- summary
    stab_ok = sm("nominal", 1.0, 1.0, 1.1)
    A('<h2>Summary</h2>')
    A(f'<p>Layout C of the trade study (canard-delta, no horizontal tail) is now a full parametric design, <code>params/ssrc1_revE.json</code>, driving CAD, OpenVSP, AVL, XFLR5, FreeCAD, the stability and SAS models and this report. '
      f'Mass is <span class="key">{kg(ev["mass"])}</span> against the 54.89 lb (24.9 kg) cap, a margin of {kg(ev["margin"])}. Level-flight thrust-to-drag at Mach 1.1 and 9,840 ft (3 km) is <span class="key">{td[(3000.0,1.1)]["TD_cfd"]:.2f}</span>, '
      f'at 16,400 ft (5 km) {td[(5000.0,1.1)]["TD_cfd"]:.2f} (see Sec. 7 for what the drag basis is).</p>')
    A('<ul>'
      f'<li><b>Canard downwash is real and large.</b> A validated vortex-lattice solver puts the wing lift at {vi["eta_w"]*100:.0f} % of its isolated value in the canard wake (spread {vi["eta_w_min"]*100:.0f} to {vi["eta_w_max"]*100:.0f} % over eight meshes). The trade study had assumed a +10 % canard upwash and no wing loss.</li>'
      f'<li><b>Static margin moves about {sm("nominal",1.0,1.0,1.1)-sm("nominal",1.0,1.0,0.3):.0f} points of MAC from Mach 0.3 to Mach 1.1</b> ({sm("nominal",1.0,1.0,0.3):.0f} % to {sm("nominal",1.0,1.0,1.1):.0f} % with fuel aft). The margins include the 3-D CFD calibration at Mach 1.1 (neutral point 1.04 ft / 0.32 m forward of the model value, CLα scaled 0.70, faded in from Mach 0.9 to 1.05): at the 60 % fuel dash point the airframe is slightly unstable ({sm("nominal",0.6,1.0,1.1):.0f} % at Mach 1.1, {sm("nominal",0.6,1.0,1.05):.0f} % at 1.05), so the SAS must stabilise the dash. Landing with 15 % fuel is {sm("nominal",0.15,0.0,0.3):.0f} %: relaxed stability with SAS (time to double {o["sas_long"][1]["ttd_s"]:.2f} s), which is why a pitch SAS is mandatory.</li>'
      '<li><b>Supersonic pitch damping is servo-limited.</b> The short period sits at about 50 rad/s (8 Hz) with damping 0.15. A 60 rad/s servo can raise it to only 0.26 to 0.27 with a 2x gain margin; a 150 rad/s (24 Hz) servo reaches 0.30 to 0.39 and 400 rad/s about 0.5 (FIG E.6).</li>'
      '<li><b>Two sign errors in the earlier lateral model were fixed</b> (Cn_r and Cl_b). Rev A to D reported an unstable Dutch roll and a fast-diverging spiral that were artifacts. See Sec. 8; earlier lateral results should be read with that in mind.</li>'
      f'<li><b>Fin grown to {d.vtail["area"]*FT2:.2f} ft² ({d.vtail["area"]:.3f} m²)</b> because the landing Dutch roll (15 % fuel) was unstable at the Rev D fin area (Cn_beta 0.09). Mass margin is thin ({kg(ev["margin"])}) and is only met after a new reduction, MR7 (wing skin 0.66 to 0.55 mm, 0.19 lb / 0.088 kg). It includes 0.55 lb (0.25 kg) for the fuel-transfer system, 0.33 lb (0.15 kg) for wing elevons and 1.01 lb (0.46 kg) for the canard and servo.</li></ul>')
    # ---------------- config
    A('<h2>1 · Configuration</h2><div class="tag">TBL 1.1 · FIG E.1</div>')
    A(tbl(["Item", "Value (US)", "Value (SI)"], [
        ["Length", f"{L*FT:.2f} ft", f"{L:.2f} m"], ["Delta wing", f"{d.wing['area']*FT2:.2f} ft², AR {d.wing['ar']:.1f}, taper {d.wing['taper']}, t/c {d.wing['tc']*100:.0f} %", f"{d.wing['area']:.3f} m², span {d.wing['span']:.2f} m"],
        ["Wing root LE / TE", f"{d.wing['x_le']*FT:.2f} ft / {(d.wing['x_le']+d.wing['cr'])*FT:.2f} ft", f"{d.wing['x_le']:.3f} m / {d.wing['x_le']+d.wing['cr']:.3f} m"],
        ["Canard (all-moving)", f"{can['area']*FT2:.3f} ft², AR {can['ar']}, LE at {can['x_le']*FT:.2f} ft", f"{can['area']:.3f} m², span {can['span']:.2f} m"],
        ["Fin", f"{d.vtail['area']*FT2:.2f} ft², AR {d.vtail['ar']}, t/c {d.vtail['tc']*100:.1f} %", f"{d.vtail['area']:.3f} m²"], ["Engine", "JetCat P1000-class, single, face at %.2f ft" % (d.x_eng_face*FT), f"{d.x_eng_face:.2f} m"],
        ["Mass, dash (60 % fuel)", f"{R.ms['mass']*LB:.1f} lb", f"{R.ms['mass']:.2f} kg"], ["CG (dash, fuel aft)", f"{R.ms['x_cg']*FT:.2f} ft ({R.ms['x_cg']/L*100:.0f} % L)", f"{R.ms['x_cg']:.3f} m"],
        ["Wing loading (full)", f"{ev['geom']['wing_load_psf']:.1f} psf", f"{ev['geom']['wing_load_psf']*47.88:,.0f} Pa"]]))
    A(fig("FIG E.1", "Planform and side view from the parameter file.", "fig_E1_planform.png"))
    A('<p>The wing trailing edge is pinned 0.04 m inside the fuselage end; that bound, not the stability target, sets the wing position. The delta root chord passes over the engine, so the carry-through structure and the engine bay access need a design in Phase 6.</p>')
    # ---------------- VLM
    A('<h2>2 · Canard wake (vortex lattice)</h2><div class="tag">METHOD · VALIDATION</div>')
    A('<p>Planar horseshoe vortex lattice (Katz and Plotkin, <i>Low-Speed Aerodynamics</i>, Ch. 12) with Prandtl-Glauert scaling, valid subsonically only. Lift-curve slope of isolated straight wings is within 2 % of Helmbold (AR 2, 4, 6: +1.8, −1.6, −1.4 %). '
      'A coplanar wake is ill-conditioned when panel edges line up with the canard trailing vortices (single-mesh results scattered from 0.5 to 1.1), so a regularised vortex core is used and the reported factor is the median over 8 meshes and cores.</p>')
    A(tbl(["Mach", "Wing lift in wake / alone", "Canard lift ratio", "Wing CP shift"], [[m, f'{v["eta_w"]:.3f}', f'{v["eta_c"]:.3f}', f'{v["dx_w"]*FT*12:.2f} in ({v["dx_w"]*1000:.0f} mm)'] for m, v in o["vlm_interference"].items()], nums=(0, 1, 2, 3)))
    A('<p class="cap">Source: vlm.py, reve_analysis.py. Interference is faded to zero between Mach 0.85 and 1.2 in the stability model (ASSUMED lower bound; supersonic canard wakes stay inside their Mach cones). Bands in FIG E.2 bracket none and 1.5x.</p>')
    # ---------------- SM
    A('<h2>3 · Static margin and CG management</h2><div class="tag">FIG E.2 · FIG E.3</div>')
    A(fig("FIG E.2", "Static margin vs Mach for three fuel states.", "fig_E2_static_margin.png"))
    A(tbl(["State", "x_cg ft (m)", "SM M0.3", "SM M0.95", "SM M1.1", "SM M1.2"], [[lab, f'{r["x_cg"]*FT:.2f} ({r["x_cg"]:.3f})'] + [f'{r["SM"][str(M)]:.0f} %' for M in (0.3, 0.95, 1.1, 1.2)] for lab, fr, af in (("full fuel", 1.0, 0.0), ("60 % fuel (dash)", 0.6, 1.0), ("landing, 15 % forward", 0.15, 0.0)) for r in [[x for x in o["sm_table"] if x["mode"] == "nominal" and x["fuel_frac"] == fr and x["aft"] == af][0]]], nums=(1, 2, 3, 4, 5)))
    A('<p>Policy (revised after the CFD check): all fuel stays in the forward tank (36 % of length); the fuel-transfer pump of the first Rev E draft was removed (−0.25 kg), because the CFD shows the supersonic margin is too small, not too large, so moving fuel aft would hurt. A forward CG at the dash would need about 2.5 lb (1.1 kg) of nose ballast to give +5 % at Mach 1.1, which does not fit the mass cap.</p>')
    A(f'<h3>Can canard size fix the shift?</h3>{fig("FIG E.3", "Canard area sweep with the wing re-placed each time.", "fig_E3_canard_sweep.png")}'
      '<p>A smaller canard lowers the Mach 0.3 to 1.1 shift (48 points at 0.22 ft² against 58 at 0.38 ft²) but trimmed CLmax and landing authority fall, and a larger one pushes the wing against the fuselage end and drives the landing margin to −30 % or worse. The 0.38 ft² (0.035 m²) canard stays as baseline; 0.22 to 0.30 ft² is the alternative worth a second look.</p>')
    # ---------------- trim
    A('<h2>4 · Trim and control authority</h2><div class="tag">FIG E.4</div>'+fig("FIG E.4", "Canard deflection for 1 g and 3 g trim.", "fig_E4_trim.png"))
    t = {r["M"]: r for r in o["trim"]}
    A(f'<p>Supersonic trim needs less than {max(abs(r["canard_deg"]) for r in o["trim"] if r["M"]>=1.05):.1f}° at 1 g and about {max(abs(r["canard_3g_deg"]) for r in o["trim"] if r["M"]>=1.05):.1f}° at 3 g; low-speed trim reaches {abs(t[0.2]["canard_deg"]):.1f}° at Mach 0.2 (limit ±20°). Trimmed load factor limit at Mach 1.1 is {ev["stab"]["1.1"]["n_max"]:.0f} g, not a constraint. Hinge moment at 3 g is {ev["stab"]["H3g_Nm"]:.2f} N·m ({ev["stab"]["H3g_Nm"]*8.851:.1f} lb·in). '
      f'Approach speed {ev["landing"]["Vapp_kt"]:.0f} kt at trimmed CLmax {ev["landing"]["CLmax_trim"]:.2f}. Roll control comes from wing elevons: {o["roll"][2]["elevon_deg_for_180dps"]:.1f}° of differential deflection commands 180°/s at Mach 1.1, so roll authority is abundant and the limit is servo rate and SAS design, not power.</p>')
    # ---------------- SAS
    A('<h2>5 · Stability augmentation</h2><div class="tag">FIG E.5 · FIG E.6</div>'+fig("FIG E.5", "Short-period and Dutch-roll damping, open loop and with SAS.", "fig_E5_sas.png"))
    rows = []
    for r in o["sas_long"]:
        c = r["closed"]; rows.append([f'M{r["M"]}, {r["h"]*FT:,.0f} ft', r["case"], f'{r["open"]["SM"]:.0f} %', f'{r["open"]["wn"]:.1f}', ("unstable, t₂ = %.2f s" % r["ttd_s"]) if r["ttd_s"] else f'{r["open"]["zeta"]:.2f}', f'{c["Kq"]:.3f} / {c["Ka"]:.2f}', f'{c["zeta"]:.2f}', f'{c["Ms"]:.1f}', (f'{c["gain_min"]:.2f} to {c["gain_max"]:.1f}' if c["gain_max"] not in (None, float("inf")) else "all")])
    A('<h3>Pitch (canard) loop</h3>'+tbl(["Point", "State", "SM", "ωsp rad/s", "ζ open", "Kq / Kα [deg per deg/s, deg/deg]", "ζ SAS", "Ms", "Stable gain range"], rows, nums=(2, 3, 5, 6, 7)))
    A('<p class="cap">Loop: second-order servo (ω 60 rad/s, ζ 0.7; 150 rad/s for the supersonic points), 15 ms latency (Padé), rate and angle-of-attack feedback to the canard. Gain range = multiplier on the nominal loop gain over which all closed-loop poles stay stable (actuator and delay included). Ms = peak sensitivity.</p>')
    A(fig("FIG E.6", "Best achievable supersonic damping versus servo bandwidth.", "fig_E6_servo.png"))
    gs = J("revE_sas_sim.json")
    A(fig("FIG E.7", "Pitch response to a 2° angle-of-attack gust step with servo dynamics (solid: 400 °/s rate limit, dashed: 150 °/s).", "fig_E7_gust.png"))
    A('<p>With the servo, delay and rate limit in the loop, a 2° gust needs at most '+f'{max(g["peak_defl_deg"] for g in gs):.1f}° of canard and {max(g["peak_rate_dps"] for g in gs):.0f} °/s, so a 150 °/s rate limit does not bind for gusts of this size; all three cases settle. The Mach 1.1 gust rows show zero deflection and must not be read as a result: that point is statically unstable open loop after the CFD calibration and this linear gust sim was set up for stable plants (open item). Larger gusts, nonlinear canard stall and the supersonic wake are not covered.</p>')
    rows = [[f'M{r["M"]}, {r["h"]*FT:,.0f} ft', r["case"], f'{r["open"]["Cn_b"]:.2f}', f'{r["open"]["dr_zeta"]:.2f}', (f'{r["closed"]["Kr"]:.3f}' if r["closed"] else "-"), (f'{r["closed"]["zeta_min"]:.2f}' if r["closed"] else "-"), (f'{r["closed"]["Ms"]:.1f}' if r["closed"] else "-")] for r in o["sas_lat"]]
    A('<h3>Yaw damper (washed-out yaw rate to rudder)</h3>'+tbl(["Point", "State", "Cn_β", "ζ DR open", "Kr deg per deg/s", "ζ min SAS", "Ms"], rows, nums=(2, 3, 4, 5, 6)))
    A('<p>Requirements this sets on hardware: pitch servo at least 100 rad/s (16 Hz) and preferably 150 rad/s (24 Hz) with latency at or below 15 ms; rate gyro bandwidth well above 50 Hz; gains scheduled on dynamic pressure and a transfer-aft logic tied to Mach. '
      'Dutch roll is lightly damped (0.09 to 0.11) open loop everywhere and is made 0.3 or better with under 0.05° of rudder per °/s.</p>')
    # ---------------- mass flutter
    A('<h2>6 · Mass, flutter, structure</h2><div class="tag">TBL 6.1</div>')
    A(tbl(["Component", "lb", "kg"], [[r[0], f"{r[1]*LB:.2f}", f"{r[1]:.2f}"] for r in ev["mass_rows"] if r[1] > 0]+[["<b>Total (full fuel)</b>", f"<b>{ev['mass']*LB:.2f}</b>", f"<b>{ev['mass']:.2f}</b>"], ["Cap", f"{24.9*LB:.2f}", "24.90"], ["Margin", f"{ev['margin']*LB:.2f}", f"{ev['margin']:.2f}"]], nums=(1, 2)))
    A(f'<p>Flutter (Martin sandwich-panel screen with 0.8 knock-down, NACA TN 4197): wing {ev["flutter"]["wing"]["ratio"]:.1f}, canard {ev["flutter"]["canard"]["ratio"]:.1f}, fin 1.30 at sea level and 1.44 at 3 km against a 1.30 requirement. Fin: skin {P["fin_structure"]["ts_mm"]:.2f} mm, 0.76 lb (0.34 kg), CalculiX shell model first bending mode 82 Hz, root skin stress 158 MPa (22.9 ksi) at a 3.5 kN design load. '
      'Wing skin is 0.55 mm per face after MR7 (flutter screen requires 0.2 mm). These are screens; the unsteady flutter analysis and a ground vibration test are still required. </p>')
    fa = J("revE_fea.json")
    A(tbl(["CalculiX model (homogeneous equivalent)", "Design load", "Max von Mises", "Tip deflection", "First mode"], [[n, f'{fa[k]["load_N"]*0.2248:,.0f} lbf ({fa[k]["load_N"]:,.0f} N)', f'{fa[k]["vm_max_MPa"]*0.145:.1f} ksi ({fa[k]["vm_max_MPa"]:.0f} MPa)', f'{max(abs(x) for x in fa[k]["tip_U_mm"])/25.4:.3f} in ({max(abs(x) for x in fa[k]["tip_U_mm"]):.1f} mm)', f'{fa[k]["freq_Hz"][0]:.0f} Hz'] for n, k in (("Delta wing panel, skin 0.55 mm", "wing_panel"), ("Canard panel", "canard_panel"), ("Fin (solid equivalent)", "fin"))], nums=(1, 2, 3, 4)))
    A('<p class="cap">Source: reve_fea.py. Wing load 6 g x 1.5 with 15 % relief from canard trim lift (ASSUMED). The wing first mode (275 Hz) is above the 250 Hz floor set in MR4 but only 10 % above it. The engine cut-out through the wing root is not modelled; the fin solid-equivalent mode (68 Hz) is conservative against the shell model (82 Hz). Engine-mount frame: 29 MPa (4.2 ksi) at 1.5x thrust plus 6 g.</p>')
    # ---------------- performance
    A('<h2>7 · Performance</h2><div class="tag">TBL 7.1</div>')
    rows = []
    for h in (3000.0, 4000.0, 5000.0, 6000.0):
        rows.append([f"{h*FT:,.0f} ft ({h/1000:.0f} km)"]+[f'{td[(h,M)]["TD_cfd"]:.2f} ({td[(h,M)]["P_TD_ge_1"]*100:.0f} %)' for M in (1.02, 1.1, 1.2)])
    A(tbl(["Altitude", "T/D M1.02 (P≥1)", "T/D M1.1 (P≥1)", "T/D M1.2 (P≥1)"], rows, nums=(1, 2, 3)))
    basis = ("Drag basis: Rev D model drag plus the same-pipeline 3-D CFD difference, Rev E minus Rev D (%+.0f N at Mach 1.1, 3 km, scaled with q)." % cfd["dN"]) if cfd else "Drag basis: model drag (component build-up with the Rev D CFD tables); the Rev E 3-D CFD has not landed, so no CFD correction is applied."
    A(f'<p class="cap">{basis} P = share of 20,000 Monte-Carlo draws with T/D ≥ 1 (drag σ 12 % lognormal, thrust σ 6 %, ISA offset N(+5, 10) K, mass σ 2 %). Static level-flight capability, not the dynamic dash simulation.</p>')
    if ce: A(f'<p>3-D Euler CFD, Mach 1.1, 9,840 ft, 12.5 mm cells: total {lbf(ce["total_N"])}'+(f', body {lbf(ce["body_N"])}' if "body_N" in ce else "")+(f', fin {lbf(ce["fin_N"])}' if "fin_N" in ce else "")+'.</p>')
    if ce:
        A(tbl(["3-D Euler CFD, M1.1, 9,840 ft", "Total", "Body", "Fin", "Horizontal surf. / canard"], [[n, f'{lbf(runs[k]["total_N"])}', f'{runs[k]["body_N"]:.0f} N', f'{runs[k]["fin_N"]:.0f} N', f'{runs[k]["horiz_N"]:.0f} N'] for n, k in (("Rev D (aft layout), fin 0.09 m²", "revD_L3"), ("Trade layout C, fin 0.09 m²", "tradeC"), ("Rev E, fin 0.11 m²", "revE_L3"))], nums=(2, 3, 4)))
        A('<p class="cap">Same mesh and pipeline (12.5 mm cells, second-order Euler). Inviscid; surface-force differences between runs are meaningful, absolute values are not.</p>')
        A('<p><b>The drag advantage the trade study found for layout C (560 N against 619 N) shrinks to 12 N once the fin is sized for the landing Dutch roll (+26 N for 0.09 to 0.11 m²).</b> Rev E is therefore performance-neutral against Rev D, not better; its case rests on the lower approach speed, lower hinge moments and tail-free structure, not on drag.</p>')
    A('<p>Mach 1.1 at 3 km is marginal in both models; the 4 to 5 km test altitude recommended earlier is still the plan. A larger fin and the wing elevon trim cost drag that Rev D did not carry.</p>')
    mcp = os.path.join(ROOT, "analysis", "revE_mc.json")
    if os.path.exists(mcp):
        mc = json.load(open(mcp))
        A('<h3>Dynamic Monte-Carlo (Rev A to D dash simulation with the canard model)</h3>'+tbl(["Test altitude", "N", "P(M ≥ 1.02 for 5 s, altitude held)", "P(M ≥ 1.08 for 5 s)", "Mach max P10 / P50 / P90"], [[f'{int(h)*FT:,.0f} ft ({int(h)/1000:.0f} km)', v["N"], f'{v["P_boom"]*100:.0f} %', f'{v["P_M108"]*100:.0f} %', f'{v["Mmax_p10"]:.2f} / {v["Mmax_p50"]:.2f} / {v["Mmax_p90"]:.2f}'] for h, v in mc.items()], nums=(1, 2, 3, 4)))
        A('<p class="cap">Source: reve_sim.py. 3-DOF longitudinal dash from Mach 0.8, altitude-hold autopilot, target Mach 1.1; error model as above plus Cm_α σ 0.12/rad; drag scaled by the CFD ratio 0.981. The autopilot is the Rev A to D one plus SAS-style angle-of-attack feedback (target Cmα = −0.10 CLα where the airframe is under-stable) and pitch-rate gain 0.10; no servo model. The first run without these (rate gain 0.025, no α feedback) never passed Mach 1.0 because the calibrated airframe is under-stable through the transonic dip. Probabilities fell from 82/92/92 % (pre-CFD-calibration) to the values shown. Small N: probabilities are ±10 %.</p>')
    ap = os.path.join(ROOT, "analysis", "revE_acd.json")
    if os.path.exists(ap):
        ac = json.load(open(ap))
        A(f'<h3>Constraint analysis (Constraint-Optimization, ACD)</h3><p>Same wiring as the trade study. At the actual wing loading, installed static T/W is {ac["tw_act_sl"]:.2f}; the requirement is {ac["req_tw"]["M1.1 at 3 km"]:.2f} for Mach 1.1 at 3 km, a margin of {ac["marg_tw"]["M1.1 at 3 km"]*100:.1f} % (Rev D: −5.9 %, trade layout C: −3.5 %); Mach 1.02 has {ac["marg_tw"]["M1.02 at 3 km"]*100:+.1f} %. The approach-speed wing-loading limit has {ac["marg_ws"]["Approach 100 kt (stall 77 kt)"]*100:.0f} % margin. ACD uses the model drag, not the CFD correction, and the fin growth is why Rev E gives back the trade study\'s advantage.</p>')
    # ---------------- independent checks
    A('<h2>7b · Independent checks of the pitch model</h2><div class="tag">RISK</div>')
    ap_ = os.path.join(ROOT, "analysis", "revE_asb.json")
    if os.path.exists(ap_):
        ab = json.load(open(ap_))
        A(tbl(["Mach", "CLα model", "CLα AeroBuildup", "SM model", "SM AeroBuildup"], [[r["M"], f'{r["model_CLa"]:.2f}', f'{r["asb_CLa"]:.2f}', f'{r["model_SM_pct"]:.0f} %', f'{r["asb_SM_pct"]:.0f} %'] for r in ab], nums=(0, 1, 2, 3, 4)))
        A('<p class="cap">Source: reve_asb.py. AeroSandbox AeroBuildup is a fast empirical build-up, not a validated reference; the two models agree on CLα at Mach 0.3 and disagree on the pitching moment everywhere. Model SM here is the fuel-state-matched value (forward tank below Mach 0.9, aft above, 60 % fuel).</p>')
        A('<p><b>The fuselage pitching-moment term is the single largest uncertainty in the stability picture.</b> A 9.2 ft (2.8 m) slender body next to a 2.7 ft² (0.25 m²) wing makes the Munk destabilising moment comparable to the wing lift moment, and the two methods weigh it differently. The CFD check below measures it directly at Mach 1.1.</p>')
    cp = os.path.join(ROOT, "analysis", "revE_cfd_alpha.json")
    if os.path.exists(cp):
        cr = {r["tag"]: r for r in json.load(open(cp))}
        rows = []
        for t, lab in (("revE_a3", "Rev E (canard + delta)"), ("revE_nocanard_a3", "Rev E without canard")):
            if t in cr:
                r = cr[t]; rows.append([lab, f'{r["CLa"]:.2f}', f'{r["x_np"]*FT:.2f} ft ({r["x_np"]:.3f} m)' if r["x_np"] else "-", f'{r["SM_pct"]:.0f} %' if r["SM_pct"] is not None else "-", f'{r["L_wing_N"]:.0f}', f'{r["L_canard_N"]:.0f}', f'{r["L_body_N"]:.0f}'])
        if rows:
            A(tbl(["3-D Euler CFD, M1.1, 9,840 ft, α = 3°", "CLα (per rad, on wing area)", "Neutral point", "SM at dash CG", "Wing lift N", "Canard lift N", "Body lift N"], rows, nums=(1, 2, 3, 4, 5, 6)))
            if "revE_a3" in cr and "revE_nocanard_a3" in cr:
                eta = cr["revE_a3"]["L_wing_N"]/cr["revE_nocanard_a3"]["L_wing_N"]
                A(f'<p class="cap">Source: reve_cfd_alpha.py, same 12.5 mm mesh settings as the drag runs, inlet-subtracted equivalent body (no inlet normal force), surface-pressure integration. <b>Supersonic wing lift in the canard wake / without canard = {eta:.2f}</b> (the model fades this factor to 1.0 above Mach 1.2).</p>')
    # ---------------- corrections
    A('<h2>8 · Corrections to the earlier lateral model</h2><div class="tag">VERIFIED</div>')
    A('<p>While building the yaw damper two sign errors surfaced in <code>stability.py</code>. Fin side force from yaw rate gives Cn_r = 2 Cy_βv (l_v/b)², negative because Cy_βv < 0; the code carried an extra (−1), making the fin destabilising in yaw. '
      'The fin rolling moment is Cl_β,v = Cy_βv z_v/b, negative (stabilising); the code again carried an extra (−1). Together they produced a Dutch roll damping of −0.03 and a spiral with doubling time under a second at every Mach in Rev A to D. After the fix the open-loop Dutch roll damping is +0.09 to +0.11, and the spiral is stable. '
      'The trade-study scores used the Dutch-roll term equally for all layouts, so the ranking is unaffected; absolute lateral statements in Rev A to D reports (including "yaw damper mandatory because of the unstable Dutch roll") are superseded. A yaw damper is still recommended for ζ ≥ 0.3.</p>')
    # ---------------- risks
    A('<h2>9 · Risks and open items</h2><div class="tag">ORDERED BY SEVERITY</div><ol>'
      '<li><b>Mass</b>: margin is 0.30 kg (10.7 oz) with the fuel-transfer pump deleted, but MR7 (thinner wing skin) stays and the 0.5 kg contingency is the only reserve; the 3 % contingency is thin and MR7 needs a buckling check. No other verified savings remain; candidates are canard hardware, avionics packaging and fuel load trimmed to the test altitude.</li>'
      '<li><b>Pitch servo bandwidth</b> (≥ 100 to 150 rad/s) and latency (≤ 15 ms) are requirements, not data-sheet facts. Servo selection and a bench frequency response are needed before committing.</li>'
      '<li><b>Canard wake model</b>: planar VLM, subsonic only, with an assumed fade to zero supersonically. Spread across meshes is 0.79 to 0.85 (0.81 median); the supersonic factor is unverified. Panel-code or CFD pitch-moment data at Mach 1.1 would close it.</li>'
      '<li><b>Supersonic static stability (largest technical risk)</b>: 3-D Euler CFD at Mach 1.1, α = 3° gives CLα 3.03 and a neutral point 0.32 m forward of the VLM/Munk model; static margin at the dash CG is about −4 % (−17 % at the early CG of the first draft), and the fuselage carries 56 % of the lift. The same body-lift term is shared by every layout, so the trade ranking is probably unchanged, but Rev A to D margins are likely overstated too. The SAS holds the dash (gain margin about 1.6 to 2 at 150 rad/s servo) but Ms is 4 to 6: servo bandwidth, latency and a wind-tunnel or finer-CFD pitch-moment check are mandatory. No CFD run exists above α = 3° or at Mach 0.95 to 1.05.</li>'
      '<li><b>Inviscid CFD only</b>; friction is the largest drag term. Mesh refinement for the canard and wing was not run.</li>'
      '<li><b>Engine inside the delta</b>: carry-through structure, thermal soak at the aft wing root and the 8 mm shell clearance need a design; the vendor tail-cone drawing is still outstanding.</li>'
      '<li>Thrust rig, FEA of the wing in its new position, canard actuator torque, and the dynamic dash simulation with the canard model remain to do.</li></ol>')
    A('<h2>10 · Reproduce</h2><div class="tag">COMMANDS</div><p><code>python3 -m ssrc.reve build</code> (parameter file), <code>reve_analysis</code>, <code>reve_eval</code>, <code>reve_perf</code>, <code>reve_figs</code>, <code>export_reve</code>, <code>reve_report</code>, all from <code>src/</code>. '
      'CFD: <code>export_cfd_reve</code> then <code>cfd3d_run revE_L3 ../cad/cfd3d/revE.stl L3</code>.</p>')
    A('<h3>Sources</h3><p class="cap">Katz and Plotkin, Low-Speed Aerodynamics (VLM); Helmbold lift-curve formula (Raymer, Aircraft Design: A Conceptual Approach); Martin, NACA TN 4197 (panel flutter); Raymer for mass scaling; Boom Supersonic prize rules (research/ in the repository); trade study (trade/, analysis/trade_score.json); Rev D report for drag basis.</p>')
    A(f'<footer><span class="wm">Benny</span> · <span>{today}</span> · SSRC-1 Rev E · page 1</footer></main>')
    html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRC-1 Rev E design review</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>{"".join(H)}</body></html>'
    out = os.path.join(ROOT, "docs", "revE"); os.makedirs(out, exist_ok=True); open(os.path.join(out, "SSRC1_RevE_Report.html"), "w").write(html); return html

def pdf():
    from playwright.sync_api import sync_playwright
    p = os.path.join(ROOT, "docs", "revE", "SSRC1_RevE_Report.html")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); pg = b.new_page(); pg.goto("file://"+p); pg.wait_for_timeout(500); pg.pdf(path=p.replace(".html", ".pdf"), format="Letter", margin=dict(top="0.6in", bottom="0.6in", left="0.5in", right="0.5in"), print_background=True); b.close()

if __name__ == "__main__":
    build(); pdf(); print("ok")
