"""Fuselage workstream outputs: figures, workbook, HTML report, chapter.json. python3 -m ssrc.fus_report  (run fus_core, fus_thermal, fus_size, fus_fea, fus_cad first)"""
import os, json, datetime, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from .fus_core import OUT, MAT, LIM, ULT
from .fus_size import DESIGN
FUS = os.path.dirname(OUT); FIG = os.path.join(FUS, "figures")
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#E3E5E9", "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
IN, LBF, LBIN, LB, FT = 39.3701, 0.224809, 8.85075, 2.20462, 3.28084
def J(n): return json.load(open(os.path.join(OUT, n)))
S, TH, FE, LD = J("sizing.json"), J("thermal.json"), J("fea_results.json"), J("loads.json")
S2, F2, S1 = J("sizing_lean2.json"), J("fea_results_lean2.json"), J("sizing_lean.json")
def f1(x): return f"{x:,.1f}"

def figs():
    from .fus_core import FusGeom
    G = FusGeom(); x = np.linspace(0, G.L, 300); r = G.rad(x)
    fig, ax = plt.subplots(2, 1, figsize=(10, 5.2), gridspec_kw={"height_ratios": [1.5, 1]}, sharex=True)
    a = ax[0]; a.fill_between(x*FT, r*IN*0+r*FT*12, -r*FT*12, color="#F6F7F9", ec="#0B0C0E", lw=1); cols = [BL, TE, AM, CO, VI]
    for (z, d), c in zip(DESIGN.items(), cols):
        a.axvspan(d["x0"]*FT, d["x1"]*FT, color=c, alpha=0.12); a.text(0.5*(d["x0"]+d["x1"])*FT, 7.2, z.split(" ", 1)[0]+"\n"+z.split(" ", 1)[1], ha="center", fontsize=7)
        for xx in np.arange(d["x0"], d["x1"]-1e-6, d["pitch"]):
            if xx > 1e-6: a.plot([xx*FT]*2, [-G.rad(xx)*FT*12, G.rad(xx)*FT*12], color=c, lw=1)
    e = G.eng; a.add_patch(plt.Rectangle((e["x0"]*FT, -e["r_casing"]*FT*12), e["length"]*FT, 2*e["r_casing"]*FT*12, fill=False, ec="#5B6068", ls="--")); a.text((e["x0"]+0.1)*FT, 0, "P1000 engine", fontsize=7, color="#5B6068")
    for xm, n in ((e["x0"]+0.10, "MR1"), (e["x0"]+0.40, "MR2")): a.plot([xm*FT]*2, [-1.0*G.rad(xm)*FT*12, G.rad(xm)*FT*12], color="k", lw=2.5); a.text(xm*FT, -G.rad(xm)*FT*12-1.0, n, fontsize=7, ha="center")
    for xm, n in ((0.70, "canard"), (2.39, "wing fwd"), (2.62, "wing aft/fin"), (1.74, "skid")): a.annotate(n, (xm*FT, G.rad(xm)*FT*12), (xm*FT, G.rad(xm)*FT*12+0.0), fontsize=6, color=CO)
    a.set_ylabel("radius (in)"); a.set_ylim(-9, 9.5); a.set_title("FIG 1.1  Fuselage zones, ring frames (thin lines), engine mount rings (bold), load-introduction stations", fontsize=9, loc="left")
    for c, lab, col in (("pullup6", "6 g pull-up", BL), ("canard_max", "canard 5 deg", AM), ("landing", "landing 3 g", TE)):
        d = LD[c]; ax[1].plot(np.array(d["xs"])*FT, np.array(d["M"])*ULT*LBIN*0.7375621/0.7375621/1.0*0.737562149/0.737562149, label=lab, color=col)
    ax[1].set_ylabel("ultimate bending moment (lbf·in)"); ax[1].set_xlabel("station x (ft)"); ax[1].legend(fontsize=7); ax[1].set_title("FIG 1.2  Bending moment envelope, ultimate (1.5 x limit)", fontsize=9, loc="left")
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "layout_loads.png"), dpi=130); plt.close()
    # margins
    ms = {}
    for z, c in S["cyl"].items(): ms[f"{z[:2]} skin buckling"] = c["MS_buckling"]; ms[f"{z[:2]} skin strength"] = c["MS_strength"]
    ms["Ti mount ring"] = S["mounts"]["MS_ring"]; ms["thrust tab"] = S["mounts"]["MS_tab"]; ms["tab bearing"] = S["mounts"]["MS_bearing"]
    for k, v in S["joints"].items(): ms[f"joint {k} bearing"] = v["MS_bearing"]
    ms["duct collapse 0.3 mm"] = S["duct"]["by_thickness_mm"]["0.3"]["MS_collapse"]; ms["duct collapse 0.5 mm"] = S["duct"]["by_thickness_mm"]["0.5"]["MS_collapse"]
    ms = dict(sorted(ms.items(), key=lambda kv: kv[1]))
    fig, a = plt.subplots(figsize=(8, 6)); keys = list(ms)[:22]; vals = [min(ms[k], 10) for k in keys]
    a.barh(keys, vals, color=[CO if v < 0 else (AM if v < 0.5 else BL) for v in vals]); a.axvline(0, color="k", lw=1); a.set_xlabel("margin of safety (capped at 10)"); a.set_title("FIG 2.1  Lowest margins of safety, ultimate loads", fontsize=9, loc="left"); a.tick_params(labelsize=7)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "margins.png"), dpi=130); plt.close()
    # FEA zone vm
    fig, a = plt.subplots(figsize=(8, 3.6)); zs = list(DESIGN); w = 0.16
    for k, (lc, lab, c) in enumerate((("lc1", "LC1 pull-up", BL), ("lc2", "LC2 fin+roll", AM), ("lc3", "LC3 engine", TE), ("thermal_flight", "thermal flight", CO), ("thermal_soak", "thermal soak", VI))):
        a.bar(np.arange(len(zs))+(k-2)*w, [FE[lc]["zone_vm_MPa"].get(z, 0)*145.038 for z in zs], w, label=lab, color=c)
    a.set_xticks(range(len(zs))); a.set_xticklabels([z[:2] for z in zs]); a.set_ylabel("peak von Mises (psi)"); a.legend(fontsize=7, ncol=3); a.set_title("FIG 3.1  CalculiX shell model, peak von Mises by zone (ultimate / thermal)", fontsize=9, loc="left")
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fea_zones.png"), dpi=130); plt.close()
    # thermal figure recolor handled by fus_thermal.png (kept)

def xlsx():
    wb = Workbook(); h = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="2F6FEB")
    def sheet(name, head, rows):
        ws = wb.create_sheet(name); ws.append(head)
        for c in ws[1]: c.font = h; c.fill = fill
        for r in rows: ws.append(r)
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = max(12, min(48, max(len(str(c.value or "")) for c in col)+2))
    wb.remove(wb.active)
    sheet("Zones", ["Zone", "x0 (in)", "x1 (in)", "skin", "ply/thk (in)", "frame pitch (in)", "frames", "peak r (in)", "M ult (lbf·in)", "V ult (lbf)", "sigma_bend (psi)", "sigma_cr (psi)", "MS strength", "MS buckling", "skin mass (lb)"],
          [[z, d["x0"]*IN, d["x1"]*IN, d["skin"], S["cyl"][z]["t_mm"]/25.4, d["pitch"]*IN, S["frames"][z]["n"], S["cyl"][z]["r_max_m"]*IN, S["loads"][z]["M_ult"]*LBIN, S["loads"][z]["V_ult"]*LBF, S["cyl"][z]["sig_bend_MPa"]*145.04, S["cyl"][z]["sig_cr_MPa"]*145.04, S["cyl"][z]["MS_strength"], S["cyl"][z]["MS_buckling"], S["cyl"][z]["skin_mass_kg"]*LB] for z, d in DESIGN.items()])
    sheet("Mass", ["Item", "kg", "lb"], [[k, v, v*LB] for k, v in S["mass"].items()])
    sheet("Mounts_roots", ["Quantity", "value", "unit"], [[k, v, "N or N·m or MPa or mm (SI)"] for k, v in {**S["mounts"], **S["roots"]}.items()])
    sheet("Joints", ["Joint", "r (in)", "M ult (lbf·in)", "bolts", "bearing (psi)", "MS bearing", "MS bolt shear"], [[k, v["r_m"]*IN, v["M_ult_Nm"]*LBIN, v["bolts"], v["bearing_MPa"]*145.04, v["MS_bearing"], v["MS_bolt_shear"]] for k, v in S["joints"].items()])
    sheet("Thermal", ["Option", "flight shell max (F)", "soak peak (F)", "limit (F)", "pass flight", "pass soak"], [[k, v["flight_max_C"]*1.8+32, v["soak_peak_C"]*1.8+32, v["limit_C"]*1.8+32, v["pass_flight"], v["pass_soak"]] for k, v in TH["options"].items()])
    sheet("FEA", ["Case", "peak shell vm (psi)", "peak beam/ring vm (psi)", "buckling factors"], [[k, v.get("SHELL_vm_max_MPa", 0)*145.04, v.get("MR_vm_max_MPa", 0)*145.04, str(v.get("buckling_factors", ""))] for k, v in FE.items()])
    keys = list(dict.fromkeys(list(S["mass"])+list(S1["mass"])+list(S2["mass"])))
    sheet("Variants_mass", ["Item", "base (kg)", "lean (kg)", "lean2 recommended (kg)"], [[k, S["mass"].get(k, 0), S1["mass"].get(k, 0), S2["mass"].get(k, 0)] for k in keys])
    sheet("Manufacturing", ["Zone", "process", "material", "tooling", "joins", "notes"], MFG)
    sheet("Materials", ["Material", "E (Msi)", "rho (lb/in3)", "Ft (ksi)", "Fc (ksi)", "Tmax (F)", "source / status"], [[k, v["E"]/6.895e9, v["rho"]*3.6127e-5, v["Ft"]/6.895e6, v["Fc"]/6.895e6, v["Tmax"]*1.8+32, v["src"]] for k, v in MAT.items()])
    wb.save(os.path.join(FUS, "SSRC1_Fuselage_Structure.xlsx"))

MFG = [
 ["Z1 nose + inlet lip (0-14 in)", "CNC Al7075 lip ring (knife edge 0.04 in) + 3-ply CFRP nose skin, wet or prepreg layup on printed (PLA/PETG) sacrificial mandrel or split aluminum mold", "Al7075-T6; CFRP 120 g/m2 plain-weave prepreg", "1 mandrel (printed, dissolvable or split), vacuum bag", "bonded + 24 M3 flange to Z2", "lip must hold 0.001 in edge: CNC after bonding, leaves 0.002 in gauge"],
 ["Z2 avionics + canard (14-39 in)", "Prepreg 3-ply clamshell skins, Al7075 canard shaft bulkhead (CNC), belly hatch", "CFRP QI, Al7075", "female split mold (milled foam/tooling board or printed with epoxy coat)", "bolted ring flanges; hatch with 8 M3 inserts", "hatch is a stressed door; longerons 0.31x0.08 in caps bonded"],
 ["Z3 fuel bay (39-69 in)", "Prepreg 3-ply tube on inflatable/dissolvable mandrel; bladder access via nose-side flange", "CFRP QI", "mandrel + vacuum bag", "bolted ring flanges both ends", "annulus 0.31 in: bladders printed TPU or bag; frames thin hat sections"],
 ["Z4 engine bay (69-100 in)", "High-Tg prepreg (BMI, ASSUMED) 3-ply shell, bonded 0.12 in aerogel blanket, two Ti 6-4 mount rings (waterjet or CNC), two side hatches", "BMI/CFRP, Ti-6Al-4V, aerogel", "post-cure oven to 450 F for BMI (supplier needed); Ti rings CNC", "mount rings on 4 Ti flexure tabs each; slotted aft support", "alternative: 0.016 in Ti skin (thermal option F) +0.65 lb"],
 ["Z5 aft tube (100-110 in)", "Rolled and TIG-welded Inconel 625 0.016 in tube, flanged to Z4 with slotted holes; fin root frames laser-cut and welded", "Inconel 625 (or 321 SS: yields at fin load, see report)", "roll/weld fixture", "slip flange (hot/cold mismatch)", "carries fin root moment (~6,100 lbf·in ult) and wing aft attach"],
]

def report():
    c = S["cyl"]; m = S["mass"]; mnt = S["mounts"]; ro = S["roots"]; du = S["duct"]; opts = TH["options"]
    ds = lambda k: opts[k]
    rows = lambda zs: "".join(zs)
    tz = "".join(f"<tr><td>{z}</td><td>{DESIGN[z]['x0']*FT:.2f}-{DESIGN[z]['x1']*FT:.2f}</td><td>{DESIGN[z]['skin']}</td><td>{c[z]['t_mm']/25.4:.4f}</td><td>{c[z]['sig_bend_MPa']*145.04:,.0f}</td><td>{c[z]['sig_cr_MPa']*145.04:,.0f}</td><td>{c[z]['MS_strength']:.1f}</td><td>{c[z]['MS_buckling']:.2f}</td><td>{FE['buckle']['buckling_factors'][0]:.1f}</td></tr>" for z in DESIGN)
    to = "".join(f"<tr><td>{k}</td><td>{v['flight_max_C']*1.8+32:.0f} F</td><td>{v['soak_peak_C']*1.8+32:.0f} F</td><td>{v['limit_C']*1.8+32:.0f} F</td><td>{'yes' if v['pass_soak'] else 'NO'}</td></tr>" for k, v in opts.items())
    tm = "".join(f"<tr><td>{k}</td><td>{v*LB:.2f} lb ({v:.2f} kg)</td></tr>" for k, v in m.items())
    tf = "".join(f"<tr><td>{k}</td><td>{v.get('SHELL_vm_max_MPa',0)*145.04:,.0f}</td><td>{v.get('MR_vm_max_MPa',0)*145.04:,.0f}</td></tr>" for k, v in FE.items() if k != "buckle")
    tmf = "".join("<tr>"+"".join(f"<td>{x}</td>" for x in r)+"</tr>" for r in MFG)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>SSRC-1 Rev E fuselage structure</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">
<style>body{{font:14px/1.45 'IBM Plex Sans',system-ui;color:#0B0C0E;max-width:860px;margin:40px auto;padding:0 20px}}h1{{font:500 30px 'IBM Plex Serif',Georgia}}h2{{font:500 22px 'IBM Plex Serif',Georgia;margin-top:36px;border-top:1px solid #E3E5E9;padding-top:16px}}.tag{{font:11px 'IBM Plex Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:#1F5FD0;border:1px solid #E3E5E9;border-radius:99px;padding:2px 8px}}table{{border-collapse:collapse;width:100%;font-size:12px;margin:10px 0}}td,th{{border-bottom:1px solid #E3E5E9;padding:4px 6px;text-align:left}}th{{font:11px 'IBM Plex Mono';color:#5B6068}}img{{max-width:100%}}.cap{{font:11px 'IBM Plex Mono';color:#5B6068}}.nm{{font:700 14px 'Instrument Sans';letter-spacing:-.025em}}.am{{color:#A85F00}}</style></head><body>
<span class="tag">SSRC-1 REV E · FUSELAGE STRUCTURE · DRAFT</span><h1>Fuselage shell, frames, mounts, hatches and joints</h1>
<p class="cap">Workstream "Design fuselage shell structure with FEA" · branch claude/project-thread-6fyw4l · {datetime.date.today()} · US customary units, SI in parentheses where useful</p>
<h2>1 Summary</h2><ul>
<li>Strength is not the driver. At 6 g limit (1.5 ultimate) the peak fuselage bending moment is {max(LD[k]['Mmax'] for k in ('pullup6','canard_max','landing'))*ULT*LBIN:,.0f} lbf·in and shell stress stays below {FE['lc1']['zone_s_min_max_MPa']['Z3 fuel bay'][1]*145.04:,.0f} psi (CalculiX). Thin 3-ply skins (0.0165 in, {c['Z4 engine bay']['t_mm']:.2f} mm) have strength margins above 10.</li>
<li><b>Driver 1, heat.</b> The 8 mm OML-to-casing gap puts the shell 4 mm from a casing assumed at {max(b for a,b in TH['profile']):.0f} K. A bare composite skin reaches {ds('A bare CFRP 0.5 mm, 4 mm gap')['soak_peak_C']*1.8+32:.0f} F in ground soak (limit 260 F). Chosen: 3 mm aerogel + high-Tg (BMI) skin or Ti skin in the engine bay: {ds('E option B with BMI (high-Tg) skin in engine bay')['soak_peak_C']*1.8+32:.0f} F soak against a {ds('E option B with BMI (high-Tg) skin in engine bay')['limit_C']*1.8+32:.0f} F limit. The aft 10 in around the tailpipe must be metal (Inconel 625).</li>
<li><b>Driver 2, buckling and gauge.</b> Engine-bay skin buckling margin is {c['Z4 engine bay']['MS_buckling']:.2f} (analytic, knock-down 0.41); CalculiX linear buckling factor {FE['buckle']['buckling_factors'][0]:.1f} on limit load. Inlet duct at 0.3 mm collapses at 16 kPa depression (margin {du['by_thickness_mm']['0.3']['MS_collapse']:.2f}); 0.5 mm gives {du['by_thickness_mm']['0.5']['MS_collapse']:.2f}.</li>
<li><b>Driver 3, load introduction.</b> Fin root moment {ro['fin_root_moment_ult_Nm']*LBIN:,.0f} lbf·in ultimate and wing root flange force {ro['flange_force_ult_N']*LBF:,.0f} lbf land in a 0.2 ft diameter tube beside the hot tailpipe. Rigid ties to the hot Z5 tube drive {FE['thermal_flight']['zone_vm_MPa']['Z4 engine bay']*145.04:,.0f} psi in the Z4 skin at the joint, so that joint must slip.</li>
<li><b class="am">Recommended lean concept: {S2['mass']['total']*LB:.2f} lb ({S2['mass']['total']:.2f} kg), Sec. 7b.</b></li><li><b class="am">Base-design mass: this structure totals {m['total']*LB:.2f} lb ({m['total']:.2f} kg) against 2.32 lb (1.05 kg) allocated to shell + frames in the Rev E mass model.</b> The allocation (0.65 kg/m2) had no frames, mounts, hatches, joints or insulation. The aircraft mass margin is 0.3 kg, so this needs a decision (Sec. 7).</li>
<li>First free-free bending frequency {S['f_bending_Hz'][0]:.0f} Hz (engine as mass only), above the ~8 Hz short-period and the 50 rad/s servo loop.</li></ul>
<h2>2 Geometry and load path</h2><span class="tag">FIG 1.1 / 1.2</span><img src="figures/layout_loads.png"><p class="cap">Source: params/ssrc1_revE.json via reve.RevE; loads from fus_core.beam_envelope (d'Alembert balance). Pull-up: 6 g, canard carries 15 % (project assumption), wing at delta-panel AC. Landing 3 g at the skid and 5-degree canard are ASSUMED.</p>
<p>The wing is an exposed delta (semi-span 1.04 ft, fuselage radius 0.33 ft at the root) with the engine occupying the centerline: no carry-through box exists. Wing shear and root moment enter as side loads on two frames at x = 7.8 ft and 8.6 ft; the root moment becomes a tension/compression couple (ultimate {ro['flange_force_ult_N']*LBF:,.0f} lbf at {ro['box_depth_mm']/25.4:.2f} in box depth) closed through the ring. The annulus between OML and duct is 0.3 in, so frames are thin web rings and the duct tube works with the shell as a coaxial pair.</p>
<h2>3 Shell sizing</h2><table><tr><th>Zone</th><th>x (ft)</th><th>skin</th><th>thickness (in)</th><th>bending stress ult (psi)</th><th>axial buckling stress (psi)</th><th>MS strength</th><th>MS buckling (axial+shear)</th><th>CCX buckling factor</th></tr>{tz}</table>
<p>Method: tube bending sigma = M/(pi r^2 t); axial buckling sigma_cr = gamma 0.605 E t/r with gamma = 1 - 0.901(1 - e^-phi), phi = sqrt(r/t)/16 (NASA SP-8007); shear buckling tau_cr = 0.65 x 0.747 E (r/L)^0.5 (t/r)^1.25; interaction R_b + R_s^2 &le; 1. Laminate: 3 plies at 0.0055 in (120 g/m2 plain-weave, ASSUMED: Hexcel 8552 datasheet lists 193 to 370 g/m2 fabrics, so lighter fabric needs a quote). Quasi-isotropic E 7.2 Msi, design strengths 0.4 x datasheet 0-degree values.</p>
<h2>4 Engine bay thermal</h2><span class="tag">FIG 4.1</span><img src="figures/thermal.png"><table><tr><th>Option</th><th>flight shell max</th><th>soak peak</th><th>limit</th><th>soak OK</th></tr>{to}</table>
<p class="cap">Casing temperature profile 780 to 1,070 F... ASSUMED (P1000 datasheet gives only max EGT 750 C; casing temperature not published). Aerogel k 0.03 W/m·K rising with T (ASSUMED). The soak model is lumped and bounds a no-airflow case; a thrust-rig thermocouple map and a post-shutdown cooling-fan rule are required. Composite limit = wet Tg 309 F (Hexcel 8552) less 50 F (CMH-17 practice).</p>
<p>Thermal growth: a Ti ring at 450 K grows {TH['growth']['radial_ring_free_mm']:.2f} mm radially against a cold shell; the engine grows {TH['growth']['engine_axial_mm']:.1f} mm axially. The forward ring (thrust) is fixed through four flexure tabs; the aft ring slides axially. Tailpipe: {TH['tailpipe_note']}</p>
<h2>5 Mounts, hatches, joints</h2>
<table><tr><th>Item</th><th>ultimate load</th><th>MS</th></tr>
<tr><td>Engine mount ring (Ti 0.035 in box 0.31x0.47 in)</td><td>{mnt['Fz_ult_N']*LBF:,.0f} lbf vertical, {mnt['Fx_ult_N']*LBF:,.0f} lbf thrust</td><td>{mnt['MS_ring']:.2f}</td></tr>
<tr><td>Thrust tabs (4, Ti 0.06 x 0.47 in)</td><td>{mnt['Fx_ult_N']*LBF/4:,.0f} lbf each</td><td>{mnt['MS_tab']:.1f}</td></tr><tr><td>Tab bolts, bearing in CFRP</td><td>{mnt['bearing_MPa']*145.04:,.0f} psi</td><td>{mnt['MS_bearing']:.1f}</td></tr>
{"".join(f"<tr><td>Circumferential joint {k}: 24 M3 bolts, bearing</td><td>{v['bearing_MPa']*145.04:,.0f} psi</td><td>{v['MS_bearing']:.2f}</td></tr>" for k,v in S['joints'].items())}
<tr><td>Longerons (4 caps 0.31 x 0.08 in)</td><td>{S['longerons']['Z4 engine bay']['cap_load_N']*LBF:,.0f} lbf per cap</td><td>{S['longerons']['Z4 engine bay']['MS']:.1f}</td></tr></table>
<p>Hatches: avionics belly door 9.8 x 3.5 in (arc {S['hatches']['avionics belly 0.25x0.09']['arc_deg']:.0f} degrees), two engine-bay side doors 11.8 x 3.1 in. All are stressed doors on bolted 0.31 x 0.08 in longeron edges; Kt 2.0 assumed on cut-out corners (ASSUMED, to be replaced by a local CalculiX cut-out model).</p>
<h2>6 CalculiX results</h2><span class="tag">FIG 3.1</span><img src="figures/fea_zones.png"><table><tr><th>Case</th><th>peak shell vm (psi)</th><th>peak ring/beam vm (psi)</th></tr>{tf}</table>
<p class="cap">Model: 2,040 S4 shell elements (24 around, 85 axial), 360 B31 ring beams (frames, Ti mount rings), 3-2-1 supports with self-equilibrated loads (d'Alembert balance). Inlet duct tube omitted (conservative). Frame sections are solid rectangles of equal depth (approximation). Point loads spread over 3 to 7 nodes; local stresses at attachments are mesh-sensitive. LC2 fin: 691 N·m ultimate root moment closed by a wing-root couple. Thermal cases tie Z4 (63 C flight / 158 C soak) to Z5 at 300 C (ASSUMED), rigid joint.</p>
<h2>7 Mass and manufacturing</h2><table><tr><th>Item</th><th>mass</th></tr>{tm}</table>
<p>Options to close the gap to the mass model: (1) accept +{(m['total']-1.0526-0.259)*LB:.1f} lb over the shell/duct allowance and remove it from the contingency and other lines; (2) skip the aerogel by using a Ti engine-bay skin; (3) fewer frames (pitch 14 in) with printed foam-core panels; (4) dissolve the aft tube into the tailpipe/firewall item already carried at 0.85 kg (Ti). Decision belongs to the integration thread.</p>
<table><tr><th>Zone</th><th>process</th><th>material</th><th>tooling</th><th>joins</th><th>notes</th></tr>{tmf}</table>
<h2>7b Lean concept (recommended): {S2['mass']['total']*LB:.2f} lb ({S2['mass']['total']:.2f} kg)</h2>
<p>Re-sized on 2026-12-18 around the fuel/thermal concept relayed by the coordinator (0.05 mm Ti foil shield, purge slot, 7 mm clearance, skin below 200 F flight and 150 F soak, metal aft of x = 8.2 ft, BMI only in the aft 10 in of the bay; temperatures are that thread's, not re-derived here). Structure changes: engine-bay blanket removed (foil 0.09 kg); skins in Z2 to Z4 become sandwich (one 0.0055 in ply each face, 0.04 to 0.05 in Rohacell 51 core); Z1 two plies; frame pitch 1.1 to 1.8 ft; engine-bay frames CFRP; Ti aft tube 0.016 in from x = 8.2 ft to 8.7 ft with Inconel 625 0.016 in over the last 6 in (bare Ti tube runs 696 to 999 F, over the 600 F limit: fuel/thermal PR #25); mount rings 0.7 mm; duct stays 0.3 mm with 12 rings.</p>
<table><tr><th>Variant</th><th>structure mass</th><th>free-free f1</th><th>CCX buckling factor (limit)</th><th>peak Z4 face stress, fin case (psi)</th></tr>
<tr><td>base (monocoque, blanket, Inconel tube)</td><td>{S['mass']['total']*LB:.2f} lb ({S['mass']['total']:.2f} kg)</td><td>{S['f_bending_Hz'][0]:.0f} Hz</td><td>{FE['buckle']['buckling_factors'][0]:.1f}</td><td>{FE['lc2']['zone_vm_MPa']['Z4 engine bay']*145.04:,.0f}</td></tr>
<tr><td>lean (local blanket, Ti tube)</td><td>{S1['mass']['total']*LB:.2f} lb ({S1['mass']['total']:.2f} kg)</td><td>{S1['f_bending_Hz'][0]:.0f} Hz</td><td>17.9</td><td>n/a</td></tr>
<tr><td><b>lean2 (fuel/thermal concept)</b></td><td><b>{S2['mass']['total']*LB:.2f} lb ({S2['mass']['total']:.2f} kg)</b></td><td>{S2['f_bending_Hz'][0]:.0f} Hz</td><td>{F2['buckle']['buckling_factors'][0]:.1f}</td><td>{F2['lc2']['zone_vm_MPa']['Z4 engine bay']*145.04:,.0f}</td></tr></table>
<p class="cap">Sandwich zones are modelled in CalculiX as equivalent homogeneous shells (same membrane and bending stiffness); face stresses are scaled back. Sandwich knock-down 0.30 and wrinkling factor 0.8 are ASSUMED; a one-ply face is a handling and impact risk (min gauge 0.0055 in) and needs panel tests. Ti aft tube is valid only if the tube wall stays below about 600 F: confirm with the fuel/thermal thread. Thermal FEA with rigid joint at 8.2 ft gives {F2['thermal_flight']['zone_vm_MPa']['Z4 engine bay']*145.04:,.0f} psi face stress in the last bay: keep the slip flange.</p>
<h2>8 Open items</h2><ul><li><b>Geometry conflict (inlet PR #27):</b> the Rev E outer radius falls below the 4.61 in casing from x = 7.0 ft and is 1.2 in smaller at the engine exit; clearing casing + 8 mm needs up to 1.5 in more radius (skin +0.08 lb; drag is the Rev E thread's). If ground-run aft skin reaches 620 F, the Ti forward tube should be Inconel (+0.26 lb).</li><li>Vendor drawing: P1000 casing outline, mount points and surface temperatures (all thermal results depend on it).</li><li>Local CalculiX models: hatch cut-outs, wing-root and fin-root frames, slip-joint contact, bonded foam/duct pair.</li><li>Skin buckling knock-down 0.41 to 0.55 needs a pseudo-test on a 5-in radius panel; the 120 g/m2 prepreg is not on the Hexcel sheet.</li><li>Parachute and belly-skid load paths (3 g landing, 8 g chute) are ASSUMED; the chute sits 6 in above the 1,000 F tailpipe.</li><li>FreeCAD: STEP generated with CadQuery from the same parameters; FreeCAD import and a native macro are unverified (no FreeCAD binary here).</li><li>Rev E model engine mass 12.55 kg vs 11 kg on the P1000-PRO data sheet; mounts sized to the model value.</li></ul>
<h2>9 Sources</h2><ol><li>Hexcel, HexPly 8552 datasheet (Tg dry 392 F, wet 309 F; AS4 fabric laminate properties). hexcel.com/wp-content/uploads/2026/01/HexPly_8552_us_DataSheet.pdf</li><li>JetCat P1000-PRO data sheet V1.2 (234 mm diameter, ~11 kg, 1,100 N, EGT max 750 C). hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf</li><li>NASA SP-8007, Buckling of Thin-Walled Circular Cylinders (1965, rev. 1968); NASA NESC TB 16-01 buckling knockdown factors, ntrs.nasa.gov/citations/20240000391</li><li>Roark's Formulas for Stress and Strain (ring under diametral loads); Windenburg and Trilling (1934) external pressure collapse.</li><li>CMH-17 composite materials handbook (Tg margin practice); MMPDS (metallic allowables, typical values here marked ASSUMED).</li><li>Dhondt, CalculiX CrunchiX user manual.</li></ol>
<p style="margin-top:30px"><span class="nm">Benny</span> <span class="cap">{datetime.date.today()} · REV A</span></p></body></html>"""
    open(os.path.join(FUS, "SSRC1_Fuselage_Structure_Report.html"), "w").write(html)
    chapter = dict(id="fuselage_structure", title="Fuselage shell, frames, mounts and joints", owner="Design fuselage shell structure with FEA", status="draft",
      abstract=f"Five-zone fuselage structure (3-ply 0.0165 in CFRP skins, ring frames, Ti engine mount rings, Inconel aft tube, 3 hatches, bolted joints), loads, buckling, engine-bay thermal and CalculiX shell FEA. Peak ultimate stress is below {FE['lc1']['zone_s_min_max_MPa']['Z3 fuel bay'][1]*145.04:,.0f} psi; heat, buckling and load introduction drive the design. Base structure {m['total']:.2f} kg; lean concept (sandwich skins, Ti foil shield, Ti aft tube) {S2['mass']['total']:.2f} kg against a 1.05 kg shell allocation.",
      results=[dict(name="Fuselage structure mass (lean2, recommended)", us=f"{S2['mass']['total']*LB:.2f} lb", si=f"{S2['mass']['total']:.2f} kg", source="fuselage/data/sizing_lean2.json"), dict(name="Fuselage structure mass (base monocoque)", us=f"{m['total']*LB:.2f} lb", si=f"{m['total']:.2f} kg", source="fuselage/data/sizing.json"),
               dict(name="Engine-bay skin buckling MS (analytic)", us=f"{c['Z4 engine bay']['MS_buckling']:.2f}", si="", source="fus_size.cyl_checks"),
               dict(name="CCX linear buckling factor (6 g limit)", us=f"{FE['buckle']['buckling_factors'][0]:.1f}", si="", source="fuselage/data/fea_results.json"),
               dict(name="Engine-bay shell, ground soak peak (option E)", us=f"{ds('E option B with BMI (high-Tg) skin in engine bay')['soak_peak_C']*1.8+32:.0f} F", si=f"{ds('E option B with BMI (high-Tg) skin in engine bay')['soak_peak_C']:.0f} C", source="fus_thermal"),
               dict(name="First free-free bending frequency", us=f"{S['f_bending_Hz'][0]:.0f} Hz", si="", source="fus_size.free_free"),
               dict(name="Fin root moment (ult)", us=f"{ro['fin_root_moment_ult_Nm']*LBIN:,.0f} lbf·in", si=f"{ro['fin_root_moment_ult_Nm']:.0f} N·m", source="fus_size.wing_fin_roots")],
      tables=[dict(caption="Zone sizing and margins", head=["Zone", "x (ft)", "skin", "t (in)", "MS strength", "MS buckling"], rows=[[z, f"{DESIGN[z]['x0']*FT:.2f}-{DESIGN[z]['x1']*FT:.2f}", DESIGN[z]['skin'], f"{c[z]['t_mm']/25.4:.4f}", f"{c[z]['MS_strength']:.1f}", f"{c[z]['MS_buckling']:.2f}"] for z in DESIGN]),
              dict(caption="Engine-bay thermal options", head=["Option", "flight max (F)", "soak peak (F)", "limit (F)"], rows=[[k, f"{v['flight_max_C']*1.8+32:.0f}", f"{v['soak_peak_C']*1.8+32:.0f}", f"{v['limit_C']*1.8+32:.0f}"] for k, v in opts.items()])],
      figures=[dict(path="figures/layout_loads.png", caption="FIG 1.1 Zones, frames, mounts and bending moment", source="fus_report.py"), dict(path="figures/thermal.png", caption="FIG 4.1 Engine-bay shell temperature options", source="fus_thermal.py"), dict(path="figures/margins.png", caption="FIG 2.1 Lowest margins of safety", source="fus_report.py"), dict(path="figures/fea_zones.png", caption="FIG 3.1 CalculiX peak von Mises by zone", source="fus_fea.py")],
      animations=[], body_md="See fuselage/SSRC1_Fuselage_Structure_Report.html for the full report (Sec. 1 to 9).", sources=[dict(key="HexPly8552", cite="Hexcel HexPly 8552 datasheet", url="https://hexcel.com/wp-content/uploads/2026/01/HexPly_8552_us_DataSheet.pdf"), dict(key="P1000", cite="JetCat P1000-PRO data sheet V1.2", url="https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf"), dict(key="SP8007", cite="NASA SP-8007 Buckling of thin-walled circular cylinders", url="https://ntrs.nasa.gov/citations/20240000391")],
      open_items=["Vendor casing drawing and temperatures", "Local FEA: hatches, root frames, slip joint", "Mass decision: structure exceeds shell allocation", "Skin knock-down pseudo-test", "FreeCAD import unverified", "Geometry conflict (inlet PR #27): Rev E OML radius is below the 4.61 in casing from x=7.0 ft (30 mm interference at the engine exit x=8.2 ft); needs vendor casing/tail-cone outline or +38 mm local OML growth (+0.04 kg skin, drag to Rev E thread)", "If ground-run aft skin reaches 620 F, Ti forward tube (limit 600 F) becomes Inconel: +0.12 kg"])
    json.dump(chapter, open(os.path.join(FUS, "chapter.json"), "w"), indent=1)
if __name__ == "__main__": figs(); xlsx(); report(); print("ok")
