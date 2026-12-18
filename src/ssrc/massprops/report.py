"""Build figures, HTML report and workbook for the mass-properties model. Run: PYTHONPATH=. python3 -m ssrc.massprops.report (from src/)."""
import os, json, base64, io, datetime
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ..design import ROOT
from ..reve import load_E
from . import model, xlsx
OUT = os.path.join(ROOT, "docs", "massprops"); FIG = os.path.join(OUT, "figures")
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", ink="#0B0C0E", mute="#5B6068", rule="#E3E5E9")
plt.rcParams.update({"font.family": ["IBM Plex Sans", "DejaVu Sans"], "axes.edgecolor": C["mute"], "axes.labelcolor": C["ink"], "xtick.color": C["mute"], "ytick.color": C["mute"], "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": C["rule"], "grid.linewidth": 0.6, "font.size": 9})
LB, FT = model.KG2LB, model.M2FT

def figs(P, s, ft, mc):
    os.makedirs(FIG, exist_ok=True); L = P["fuselage"]["length"]; fr = np.array([r["fuel_frac"] for r in ft])
    # FIG 1.1 mass by group and status
    g = model.group_table([r for r in s["rows"]]); st = model.margin(s["rows"])["by_status"]
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.8)); cols = [C["blue"], C["amber"], C["teal"], C["coral"], C["violet"]]
    ax[0].bar(list(g), [v*LB for v in g.values()], color=cols[:len(g)]); ax[0].set_ylabel("Mass, lb"); ax[0].set_title("By group", loc="left", fontsize=9); ax[0].tick_params(axis="x", labelrotation=25)
    ax[1].bar(list(st), [v*LB for v in st.values()], color=[C["teal"], C["blue"], C["amber"], C["coral"]][:len(st)]); ax[1].set_title("By data maturity", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_1_mass_groups.png"), dpi=170); plt.close(fig)
    # FIG 1.2 CG travel
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); xs = np.array([r["x_cg"] for r in ft])
    ax.plot(fr*100, xs*FT, color=C["blue"], lw=2.2); ax.invert_xaxis()
    for f, lab in ((1.0, "launch"), (0.6, "dash"), (0.15, "landing"), (0.0, "empty")):
        r = [q for q in ft if abs(q["fuel_frac"]-f) < 1e-6][0]; ax.plot(f*100, r["x_cg"]*FT, "o", color=C["amber"]); ax.annotate("%s %.2f ft" % (lab, r["x_cg"]*FT), (f*100, r["x_cg"]*FT), textcoords="offset points", xytext=(6, 8 if f == 1.0 else -12), fontsize=8)
    ax.set_xlabel("Fuel remaining, % of 8.16 lb (3.7 kg)"); ax.set_ylabel("CG aft of nose, ft"); fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_2_cg_travel.png"), dpi=170); plt.close(fig)
    # FIG 1.3 inertia
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); k = model.KGM2_SLUGFT2
    ax.plot(fr*100, [r["Iyy"]*k for r in ft], color=C["blue"], lw=2.2, label="Iyy"); ax.plot(fr*100, [r["Izz"]*k for r in ft], color=C["amber"], lw=2.2, ls="--", label="Izz")
    ax.set_xlabel("Fuel remaining, %"); ax.set_ylabel("Pitch/yaw inertia, slug ft$^2$"); ax.invert_xaxis(); ax2 = ax.twinx(); ax2.plot(fr*100, [r["Ixx"]*k for r in ft], color=C["teal"], lw=2.2, label="Ixx (right axis)"); ax2.set_ylabel("Roll inertia, slug ft$^2$"); ax2.grid(False); ax2.set_ylim(0, 0.3)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1+h2, l1+l2, frameon=False, loc="upper right", fontsize=8); fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_3_inertia.png"), dpi=170); plt.close(fig)
    # FIG 1.4 MC
    rng = np.random.default_rng(1); rows = s["rows"]; m = np.array([r["kg"] for r in rows]); sg = np.array([model.SIGMA[r["status"]] for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
    tot = ((m*(1+sg*rng.standard_normal((20000, len(rows))))*keep).sum(1))*LB
    fig, ax = plt.subplots(figsize=(6.4, 2.6)); ax.hist(tot, bins=60, color=C["blue"]); ax.axvline(24.9*LB, color=C["coral"], lw=2); ax.annotate("cap 54.9 lb", (24.9*LB, ax.get_ylim()[1]*0.85), xytext=(5, 0), textcoords="offset points", color=C["coral"], fontsize=8)
    ax.set_xlabel("Total mass, lb (flat contingency removed)"); ax.set_ylabel("Samples"); fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_4_mc.png"), dpi=170); plt.close(fig)

def b64(p): return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()

def build():
    P = load_E(); s = model.get(P); ft = model.fuel_table(P); mc = model.monte_carlo(s["rows"]); mg = model.margin(s["rows"]); vol = model.volume_check(P); L = P["fuselage"]["length"]
    figs(P, s, ft, mc); xlsx.build(P, os.path.join(OUT, "SSRC1_RevE_MassProperties.xlsx"))
    rec = xlsx.reconcile(P); res = dict(mass_kg=s["mass"], x_cg_m=s["x_cg"], z_cg_m=s["z_cg"], Ixx=s["Ixx"], Iyy=s["Iyy"], Izz=s["Izz"], Ixz=s["Ixz"], tilt_deg=s["tilt_deg"], margin=mg, mc=mc, fuel_table=ft, volume=vol, reconcile=rec, n_components=len(s["rows"]))
    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True); json.dump(res, open(os.path.join(ROOT, "analysis", "massprops_revE.json"), "w"), indent=1, default=float)
    f = lambda v, d=2: f"{v:,.{d}f}"; k = model.KGM2_SLUGFT2
    def tr(cells, tag="td"): return "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + "</tr>"
    comp = "".join(tr([r["id"], r["group"], r["name"], f(r["kg"]*LB, 3), f(r["kg"], 3), r["status"], f(r["x"]*FT, 2)]) for r in s["rows"])
    fuel = "".join(tr([f"{q['fuel_frac']*100:.0f} %", f(q["mass"]*LB, 1), f(q["x_cg"]*FT, 3), f(100*q["x_cg"]/L, 1), f(q["Ixx"]*k, 3), f(q["Iyy"]*k, 2), f(q["Izz"]*k, 2), f(q["Ixz"]*k, 3)]) for q in ft)
    recr = "".join(tr([r[0], f(r[1]*LB, 2), f(r[3]*LB, 2), f(r[2], 3), f(r[4], 3), f(r[6]*1000, 1)]) for r in rec)
    img = lambda n, cap_: f'<figure><img src="{b64(os.path.join(FIG, n))}" alt="{cap_}"><figcaption>{cap_}</figcaption></figure>'
    today = datetime.date.today().isoformat()
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E mass properties</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">
<style>:root{{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--blue:#1F5FD0;--amb:#A85F00}}body{{margin:0;background:var(--bg);color:var(--t);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}}main{{max-width:900px;margin:0 auto;padding:40px 24px}}
h1{{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 8px}}h2{{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:36px 0 8px}}.tag{{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--blue)}}
.pill{{border:1px solid var(--b);border-radius:99px;padding:1px 8px;font:11px 'IBM Plex Mono',monospace;color:var(--m)}}table{{border-collapse:collapse;width:100%;font-size:12.5px}}th{{font:11px 'IBM Plex Mono',monospace;text-align:left;color:var(--m);border-bottom:1px solid var(--t);padding:4px 6px}}td{{border-bottom:1px solid var(--b);padding:3px 6px;vertical-align:top}}td:nth-child(n+4){{font-variant-numeric:tabular-nums}}
figure{{margin:16px 0}}img{{max-width:100%}}figcaption{{font:11px 'IBM Plex Mono',monospace;color:var(--m)}}.n{{color:var(--amb);font-weight:600}}footer{{margin-top:48px;border-top:1px solid var(--b);padding-top:8px;color:var(--m);font:12px 'IBM Plex Mono',monospace}}footer b{{font:700 13px 'Instrument Sans',system-ui;letter-spacing:-.025em;color:var(--t)}}.cap{{font:11px 'IBM Plex Mono',monospace;color:var(--m)}}</style></head><body><main>
<div class="tag">Mass properties · Rev E <span class="pill">DRAFT</span></div><h1>SSRC-1 bottom-up mass, CG and inertia</h1>
<p class="cap">{len(s['rows'])} components · body axes x aft from nose, y right, z up · US customary, SI in parentheses · {today}</p>
<h2>1 Result</h2>
<p>Total <span class="n">{f(s['mass']*LB,2)} lb ({f(s['mass'],2)} kg)</span> against the 54.89 lb (24.9 kg) cap: margin <span class="n">{f(mg['margin']*LB,2)} lb ({f(mg['margin'],2)} kg)</span> including the flat 3 % contingency ({f(mg['contingency_held']*LB,2)} lb). CG at launch {f(s['x_cg']*FT,2)} ft ({f(s['x_cg'],3)} m, {f(100*s['x_cg']/L,1)} % L). Inertia about the CG: I<sub>xx</sub> {f(s['Ixx']*k,3)} slug ft² ({f(s['Ixx'],3)} kg m²), I<sub>yy</sub> {f(s['Iyy']*k,2)} slug ft² ({f(s['Iyy'],2)} kg m²), I<sub>zz</sub> {f(s['Izz']*k,2)} slug ft² ({f(s['Izz'],2)} kg m²), I<sub>xz</sub> {f(s['Ixz']*k,3)} slug ft² ({f(s['Ixz'],3)} kg m²); principal axis tilt {f(s['tilt_deg'],2)}°.</p>
{img('fig1_1_mass_groups.png','FIG 1.1  Mass by group and by data maturity. Source: massprops/bom.py on params/ssrc1_revE.json.')}
<h2>2 Findings other threads need</h2><ol>
<li><b>With the gear, fuselage, avionics and engine inputs folded in, the airplane is {f(-mg['margin']*LB,1)} lb ({f(-mg['margin'],2)} kg) over the 24.9 kg cap.</b> Changes from the Rev E allocation (24.60 kg): engine -0.4 kg (12.15 vs 12.55 plus the old battery row), avionics and actuators +0.18 kg, retractable gear +1.34 kg (1.69 kg vs the 0.35 kg skid), fuselage structure +1.05 kg (2.22 vs 1.05 kg, lean2 variant), tailpipe extension -0.2 kg. Closing the gap needs a decision: lighter fuselage (thermal-driven Inconel tube and aerogel), skid/dolly launch instead of retractable gear (the gear thread shows fixed gear fails T/D), or a lower-mass engine option. This is the largest open risk in the mass budget.</li>
<li><b>CG vs the Rev E handoff value: {f((s['x_cg']-1.887)*1000,0)} mm (aft positive).</b> Launch CG {f(s['x_cg'],3)} m vs 1.887 m; dash (60 % fuel) {f(ft[4]['x_cg'],3)} m vs 1.943; landing (15 %) {f(ft[9]['x_cg'],3)} m vs 2.016. Geometry-based distribution of the airframe (wing at the planform centroid, skin by wetted slice, contingency at the CG) moved the CG about 19 mm aft in the first build, and the engine, avionics and actuator updates since then moved it forward about 5 mm net. Dash and landing CG are {f((ft[4]['x_cg']-1.943)*1000,0)} and {f((ft[9]['x_cg']-2.016)*1000,0)} mm from the handoff values, about {f(abs(ft[9]['x_cg']-2.016)/0.483*100,1)} % of the 0.483 m MAC at landing, which matters while the dash SM is near -4 %.</li>
<li><b>Roll inertia is about {1.47/s['Ixx']:.1f}x smaller than the legacy model.</b> Legacy I<sub>xx</sub> 1.47 kg m² (placeholder formula); component-level value {f(s['Ixx'],3)} kg m², because the 24 lb airframe is a 0.25 ft-radius cylinder with a 2.1 ft span wing. Roll response and roll SAS gains in the S&C model must be rerun.</li>
<li><b>Margin depends on data maturity.</b> Replacing the flat 3 % contingency with growth by data maturity (2 / 5 / 10 / 15 % for vendor / calculated / estimate / assumed) gives {f((mg['cap']-mg['margin_after_growth'])*LB,1)} lb ({f(mg['cap']-mg['margin_after_growth'],2)} kg): <span class="n">{f(mg['margin_after_growth']*LB,2)} lb ({f(mg['margin_after_growth'],2)} kg) margin</span>. {f(mg['by_status'].get('ASSUMED',0)*LB,1)} lb is still ASSUMED. A Monte-Carlo with 2 / 5 / 10 / 20 % one-sigma gives P(mass ≤ cap) = {mc['P_below_cap']*100:.1f} % (p90 {f(mc['p90']*LB,1)} lb). </li>
<li><b>Fuel does not fit as modelled.</b> Required fuel volume {f(vol['required_L'],2)} L ({f(vol['required_L']/3.785,2)} gal). Annular volume between the fuselage outer mold line and the inlet duct is {f(vol['annulus_L_wall_0mm'],1)} L at zero wall, {f(vol['annulus_L_wall_3mm'],1)} L with a 3 mm shell, and none with 6 mm. The tank cannot sit at the assumed 36 % L station with the current duct and shell. Options: wing and canard wet volume, thinner duct, or fuselage growth. This needs an owner.</li>
<li><b>Engine 12.15 kg (11.35 core + 0.80 external).</b> The legacy roll-up carried 11.35 kg plus 1.2 kg of accessories that the data sheets show are already inside the 11.35 kg (ECU, pumps, solenoids, filter, starter; per propulsion, PR #18). External items (4S LiPo 0.45, oil system 0.10, lines/filter/relief valve 0.15, wiring 0.10) replace the old 0.5 kg battery/pump row, and the tank-side lines row is cut by 0.05 kg to avoid counting the filter twice. <code>engine.py</code> still carries 12.55 kg.</li><li><b>Fuselage structure from PR #23.</b> Shell, frames, longerons, engine mount rings, hatches, joints, bulkheads, insulation and a duct increment now total 2.22 kg (lean2 variant with Ti + Inconel aft tube, was 3.09 kg) against the 1.05 kg shell allocation. Rows S01-S20 and T01-T10. Overlaps agreed with the fuselage thread: the old tailpipe extension row is removed (their Ti/Inconel aft tube, 0.354 kg, covers it); the firewall P06 and nozzle P07 stay.</li><li><b>Fuel system from PR #25.</b> Bottom-up 0.75 kg (bags 0.44, collector 0.06, feed line/filter/shutoff 0.10, vent/fill 0.04, level sensor 0.03, bulkheads 0.08) replaces the 0.20 kg legacy fuel-system rows (+0.55 kg). Their feed line and filter overlap the propulsion thread's 0.15 kg lines/filter/relief-valve item, so P04 is cut to 0.05 kg (relief valve and short engine lines). They also propose a 2.8 deg duct diffuser to make the 5.1 L bag volume fit (6.8 L); the volume check below still uses the current duct.</li><li><b>Landing gear from PR #22.</b> The belly skid (0.35 kg) is replaced by the gear thread's retractable tricycle build-up: 3.72 lb (1.69 kg) nominal, range 1.12 to 2.51 kg, mains at 6.96 ft, nose at 2.62 ft aft of the nose. Net +1.34 kg; rows G01-G11 are ASSUMED status (-35 %/+48 % range).</li><li><b>Avionics and actuators from PR #21.</b> Rows Y01-Y19 use the avionics parts list: actuators 0.942 kg including linkage, avionics 1.139 kg including two 7S packs; net +0.18 kg against the old allocation. The elevon hinge hardware (S30, 0.15 kg) is kept separate as the avionics thread assumes.</li></ol>
{img('fig1_2_cg_travel.png','FIG 1.2  CG travel with fuel burn (bladder centred at 36 % L). Fuel burn moves the CG aft because the tank is forward of the CG.')}
<h2>3 Fuel-burn table</h2><table>{tr(['Fuel','Mass lb','CG ft','CG % L','Ixx slug ft²','Iyy slug ft²','Izz slug ft²','Ixz slug ft²'],'th')}{fuel}</table>
<p class="cap">Fuel is a centred bladder (length scaled with fill). Aft-settling under dash acceleration would move the CG further aft; not modelled.</p>
{img('fig1_3_inertia.png','FIG 1.3  Inertia about the CG versus fuel. Roll inertia is nearly independent of fuel.')}
<h2>4 Margin and uncertainty</h2>{img('fig1_4_mc.png','FIG 1.4  Monte-Carlo total mass, 20,000 samples, sigma by data maturity. Sigma values are engineering judgement (ASSUMED).')}
<h2>5 Reconciliation with the legacy roll-up</h2><table>{tr(['Legacy row','Legacy lb','Bottom-up lb','Legacy x m','Bottom-up x m','CG shift mm'],'th')}{recr}</table>
<h2>6 Component list</h2><table>{tr(['ID','Group','Component','lb','kg','Status','x ft'],'th')}{comp}</table>
<h2>7 Method and sources</h2><p>Structure is mass = areal density × area from the same geometry file that drives CFD and stability (<code>params/ssrc1_revE.json</code>). Wing, fin and canard inertia integrate the planform polygon; the fuselage skin is 14 slices weighted by local circumference; fuel is a centred cylinder. Engine data: <a href="https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf">JetCat P1000-PRO data sheet</a> (about 11 kg, 234 mm diameter, max EGT 750 °C). Flight controller: <a href="https://docs.px4.io/v1.14/en/flight_controller/pixhawk6x.html">PX4 Pixhawk 6X page</a> (FMU 23 g, baseboard 51 g). Layups: CFRP prepreg and Rohacell densities as in <code>flutter.py</code>; sandwich split is typical, not weighed. Each row carries its status (VENDOR, CALC, EST, ASSUMED) in the workbook.</p>
<p>Workbook <code>SSRC1_RevE_MassProperties.xlsx</code> has live formulas: edit blue cells on <em>Components</em>; <em>Summary</em>, <em>FuelBurn</em> and <em>Margin</em> recompute (checked against the Python model to 5 digits). Log changes on <em>Change log</em>. Regenerate with <code>PYTHONPATH=. python3 -m ssrc.massprops.report</code> from <code>src/</code>.</p>
<footer><b>Benny</b> · {today} · mass properties REV E</footer></main></body></html>"""
    open(os.path.join(OUT, "SSRC1_RevE_MassProperties.html"), "w").write(html); return res

if __name__ == "__main__":
    r = build(); from . import chapter; chapter.build(); print(r["mass_kg"], r["x_cg_m"], r["mc"], r["margin"])
