"""Builds propulsion/weight/SSRC1_RevF1_Propulsion_Weight_Fuel.{md,html}, workbook, figures from out/weight.json + out/samples.csv."""
import json, os, re, base64, csv
import numpy as np, markdown, openpyxl
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
W = json.load(open(f"{HERE}/out/weight.json")); G, I, T, MF, MC = W["engine_group"], W["idle"], W["tank"], W["max_flow"], W["mc"]
BLUE, AMB, TEAL, COR, VIO, TXT, MUT, BOR = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MUT, "text.color": TXT, "xtick.color": MUT, "ytick.color": MUT, "axes.labelcolor": TXT})
LB = 2.20462; N2L = 0.224809
def foot(fig, t): fig.text(0.01, 0.005, t, fontsize=6.3, color=MUT, family="monospace")
def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
# tornado T/D
rows = sorted(W["sens_TD"]["rows"], key=lambda r: -abs(r["lo"]-r["hi"])); b = W["sens_TD"]["base"]
fig, ax = plt.subplots(figsize=(7.6, 3.8))
for i, r in enumerate(rows):
    lo, hi = r["lo"], r["hi"]; ax.barh(i, lo-b, left=b, color=TEAL); ax.barh(i, hi-b, left=b, color=COR)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r["name"] for r in rows], fontsize=7); ax.invert_yaxis(); ax.axvline(b, color=TXT, lw=0.8); ax.axvline(1.0, color=AMB, ls="--", lw=1); ax.set_xlabel("T/D at M1.1, 13,100 ft (4 km)", fontsize=8); clean(ax)
foot(fig, "FIG W1  One-at-a-time sensitivity of T/D (teal = favourable end, red = adverse end); dashed = 1.00. Deck + Rev E CFD drag.  2026-12-22"); fig.savefig(f"{HERE}/figs/fig_w1_tornado_td.png", dpi=130); plt.close(fig)
# tornado fuel
rows = sorted(W["sens_fuel"], key=lambda r: -abs(r["lo"]-r["hi"])); fig, ax = plt.subplots(figsize=(7.6, 3.4))
for i, r in enumerate(rows): ax.barh(i, r["lo"], color=TEAL); ax.barh(i, r["hi"], color=COR)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r["name"] for r in rows], fontsize=7); ax.invert_yaxis(); ax.axvline(0, color=TXT, lw=0.8); ax.set_xlabel("change in mission burn, kg", fontsize=8); clean(ax)
foot(fig, "FIG W2  Mission-burn sensitivity (linear, from the PR #80 baseline phase table).  2026-12-22"); fig.savefig(f"{HERE}/figs/fig_w2_tornado_fuel.png", dpi=130); plt.close(fig)
# MC histogram
S = list(csv.DictReader(open(f"{HERE}/out/samples.csv"))); td = np.array([float(r["TD_M1.1_4km"]) for r in S]); fe = np.array([float(r["flow_exp"]) for r in S])
fig, ax = plt.subplots(figsize=(7.6, 3.6)); ax.hist(td, bins=30, color=BLUE); ax.axvline(1.0, color=COR, lw=1.5); ax.axvline(1.086, color=AMB, lw=1.5, ls="--"); ax.text(1.09, ax.get_ylim()[1]*0.9, "deterministic 1.09", fontsize=7, color=AMB); ax.set_xlabel("T/D at M1.1, 13,100 ft", fontsize=8); clean(ax)
foot(fig, f"FIG W3  Monte-Carlo T/D, n={len(td)} engine decks, drag sigma 6 %. P(T/D>=1) {np.mean(td>=1)*100:.0f} %; with flow exponent <= 1.3: {np.mean(td[fe<=1.3]>=1)*100:.0f} %.  2026-12-22"); fig.savefig(f"{HERE}/figs/fig_w3_mc_td.png", dpi=130); plt.close(fig)
# tank options
need = T["need_5p5_L"]; ops = [("annulus as built\n3 mm wall", 4.18), ("+2 mm\nshell", 5.43), ("+4 mm", 6.71), ("+6 mm", 8.01)]
fig, ax = plt.subplots(figsize=(7.0, 3.6)); ax.bar(range(4), [o[1] for o in ops], color=BLUE); ax.axhline(need, color=COR, lw=1.8, label=f"5.5 kg liquid = {need:.1f} L"); ax.axhline(T["need_4p5_L"], color=AMB, ls="--", lw=1.4, label=f"4.5 kg (bill) = {T['need_4p5_L']:.1f} L")
ax.set_xticks(range(4)); ax.set_xticklabels([o[0] for o in ops], fontsize=7); ax.set_ylabel("L", fontsize=8); ax.legend(fontsize=7, frameon=False, loc="upper left"); clean(ax)
foot(fig, "FIG W4  Annulus fuel volume x 0.3-1.3 m (bag stops 0.15 m ahead of engine face 1.45 m), Rev F.1 geometry, versus requirement.  2026-12-22"); fig.savefig(f"{HERE}/figs/fig_w4_tank.png", dpi=130); plt.close(fig)
# derived
cond = np.mean(td[fe <= 1.3] >= 1)
rows_eg = "| ID | Row | kg | Basis |\n|---|---|---|---|\n" + "".join(f"| {a} | {b_} | {c:.3f} | {d} |\n" for a, b_, c, d in G["rows"]) + f"| | **Bill total (matches 12.95)** | **{G['bill_total']:.3f}** | |\n"
rows_bu = "| Bottom-up item | kg | Replaces |\n|---|---|---|\n" + "".join(f"| {a} | {b_:.2f} | {c} |\n" for a, b_, c in G["bottom_up"]) + f"| **Total** | **{G['bottom_up_kg']:.2f}** | bill rows {G['replaced_rows_kg']:.2f} kg |\n"
idle_rows = "| Segment | Time s | Mean idle flow factor | Constant 7.3 g/s kg | With altitude kg |\n|---|---|---|---|---|\n" + "".join(f"| {r['seg']} | {r['t_s']:.0f} | {r['delta_eff']:.2f} | {r['const_kg']:.2f} | {r['scaled_kg']:.2f} |\n" for r in I["rows"]) + f"| **Total** | **{I['idle_time_s']:.0f}** | | **{I['const_kg']:.2f}** | **{I['scaled_kg']:.2f}** |\n"
burn_rows = "| Phase | Burn kg |\n|---|---|\n" + "".join(f"| {p['phase']} | {p['kg']:.2f} |\n" for p in W["burn_phases"])
mc_rows = "| Condition | Thrust x bare, P10 / P50 / P90 | Installed thrust lbf (N) P50 | T/D P10 / P50 / P90 | P(T/D >= 1) | P(T/D >= 1.05) |\n|---|---|---|---|---|---|\n"
for k in ("3000_1.02", "4000_1.02", "5000_1.02", "3000_1.1", "4000_1.1", "5000_1.1", "3000_1.2", "4000_1.2", "5000_1.2"):
    v = MC[k]; h, M = k.split("_"); mc_rows += f"| M{M} at {int(h)/0.3048:,.0f} ft ({int(h)/1000} km) | {v['mult_P10']:.2f} / {v['mult_P50']:.2f} / {v['mult_P90']:.2f} | {v['F_inst_P50']*N2L:.0f} ({v['F_inst_P50']:.0f}) | {v['TD_P10']:.2f} / {v['TD_P50']:.2f} / {v['TD_P90']:.2f} | {v['P_TD_ge_1']*100:.0f} % | {v['P_TD_ge_1p05']*100:.0f} % |\n"
cap = lambda L: L/(5.5/ (T["need_5p5_L"]))   # kg of liquid for L litres
MD = f"""
<span class="tag">REV F.1 · DRAFT · 2026-12-22</span>

# SSRC-1 Rev F.1 propulsion: weight, fuel and engine uncertainty

**Abstract.** The engine group is 12.95 kg for an 11 kg engine, and the data sheet says the 11 kg already includes ECU, pumps, solenoids, filter and starter, so no accessory is counted twice (the 0.35 kg gap to JetCat's 2024 table, 11.35 kg, is a weigh-on-receipt item). **The only real saving is in the installation rows: replacing the seven hot-section and mount rows (1.80 kg) with the bottom-up design of PR #82 (1.19 kg) saves {G['saving_kg']:.2f} kg**, which more than cancels the +0.75 kg H01 estimate the Rev F tracker took. **Fuel is the larger problem.** The sim's idle flow of 7.3 g/s is exactly the vendor's 550 mL/min, so the assumption is right; idle time is {I['idle_time_s']:.0f} s, which costs {I['const_kg']:.2f} kg. Idle fuel falls with altitude, worth {I['saving_kg']:.2f} kg. A 5.5 kg liquid load (5.3 kg fuel + 0.2 kg oil premix) closes the minimum mission, and **needs 7.1 L; the annulus on the F.1 fuselage holds 4.2 L, which is not even enough for the 4.5 kg in the bill (6.0 L).** Closing it takes a 5 to 5.5 mm shell bump (about +10 N drag) or a shorter idle pattern. The Monte-Carlo says the thrust model is optimistic: at M1.1 and 13,100 ft the median T/D is {MC['4000_1.1']['TD_P50']:.2f} and P(T/D >= 1) is {MC['4000_1.1']['P_TD_ge_1']*100:.0f} %, against a deterministic 1.09.

## 1. Engine group, itemised (Rev F.1 bill)
{rows_eg}
**Vendor mass.** JetCat Basic Technical Information (2023-01-02) p.7: "engine weight with accessories 11 kg"; datasheet V1.2: about 11,000 g; JetCat PRO Engines 2024 table: 11,350 g with the length 444 mm "incl. starter motor". The ECU, dual fuel pumps, three solenoids, filter, spark ignition and starter-generator are listed as integrated in the datasheet, so **P01 contains them and nothing on the bill repeats them** (P04 and P05 are external lines and wiring; the engine battery P02 and oil system P03 are already deleted by levers E2 and E3). Lever E1 sets 11.00 kg; if the unit weighs 11.35 kg, the group gains 0.35 kg back. Mass at receipt is a Monte-Carlo input: triangular 10.9 / 11.0 / 11.6 kg.

**Bottom-up replacement of the hot-section and mount rows** (PR #82 design, mount rings re-sized to 1 mm wall at 64 MPa band stress, foil kept at the bill's 0.05 mm Ti):
{rows_bu}
New engine group: **{G['new_group_kg']:.2f} kg** (from {G['bill_total']:.2f} kg), a saving of **{G['saving_kg']:.2f} kg**. The tracker's lever H1 (-0.75 kg for the hot-section re-estimate) should become -0.14 kg. Two caveats: (1) {G['outer_skin_note']}; if the bill carries only 0.2 kg there, the net saving shrinks by up to 0.4 kg. (2) The vendor casing drawing is still missing; the clamp and shroud sizes assume the casing is 234 mm and the stock nozzle can be removed or fitted with a shroud.

**Other ideas looked at, and why they do not move the number.** No lighter COTS turbojet delivers 1,000 N (P550 and P400 are 550 and 400 N; PBS TJ100 is 1.2 kN at 17 kg); deleting the firewall ceramic saves 0.05 kg but is the fire barrier; a 0.2 mm shroud saves 0.17 kg but is not weldable by hand reliably; two-ring clamp to a single ring saves 0.07 kg and loses the moment arm. The engine battery share (E2) needs a check: the engine starts at 25 A peak, 220 W for 30 s [JetCat 2023 p.8]; the shared 21700 packs must deliver that at 3S without sagging below 10 V.

## 2. Fuel: idle and part-power flow against vendor data
JetCat data: idle fuel **550 mL/min (0.440 kg/min = 7.3 g/s)**, 2,900 mL/min at maximum (2024 table and Basic Technical Information) or 3,200 mL/min (datasheet V1.2); idle thrust 45 N, rpm 19,000, spool 5 s each way; typical start 35 s; restart 25 s after running; start-fuel volume not stated; data at 15 C, 1013 mbar; Jet A-1 with 3 to 5 % oil, and the sources do not say whether the oil is inside the flow figures. The sim (PR #80) uses 7.3 g/s and the deck SFC of 0.136 kg/N/h (3,200 mL/min), so **both match the vendor**. Three differences remain:

1. **Idle flow falls with altitude.** The vendor figure is sea level. At 13,100 ft the face pressure is about 0.75 of sea level, and the controller holds rpm, so flow drops roughly with face pressure and the square root of temperature. Using the sim's own trajectory:
{idle_rows}
Saving {I['saving_kg']:.2f} kg. (ASSUMED scaling; the rig measures it at B-points with the controller at idle.)
2. **Maximum flow is 9 % lower in two JetCat documents** (2,900 against 3,200 mL/min). The deck cannot reproduce the lower SFC (0.127 kg/N/h) at all with its calibration (the turbine efficiency reaches its bound near 0.131); if it is right the power-phase burn ({MF['power_phase_kg']:.2f} kg) falls {MF['saving_at_2900_kg']:.2f} kg. Not credited.
3. **Oil.** If the oil is premixed and carried in the same tank, a 5.4 kg fuel burn needs about 0.22 kg more liquid at 4 %.

Mission burn by phase (sim baseline, 4 km, 12 s dash):
{burn_rows}
Best landed burn 5.39 kg (PR #80) less the {I['saving_kg']:.2f} kg altitude effect is {5.39-I['saving_kg']:.2f} kg, plus a 0.10 kg reserve = {5.39-I['saving_kg']+0.10:.2f} kg of fuel, plus 4 % oil = **{(5.39-I['saving_kg']+0.10)*1.04:.2f} kg liquid, about 5.5 kg**. A reserve of 60 s idle (0.44 kg) lifts that to 5.96 kg.
{'![FIG W2](figs/fig_w2_tornado_fuel.png)'}

**What the rig must measure for fuel:** (a) idle fuel flow at ambient, then at B-run face pressures with the ECU at idle (the altitude scaling), (b) fuel flow at 30, 50, 70, 85, 100 % rpm (a part-power SFC curve, not the two end points), (c) start fuel quantity and the cool-down fuel and time, (d) whether the quoted flows include the oil, (e) the idle thrust and drag effect in flight, and (f) the in-flight restart time and altitude. These are added to Phase A steps A1 to A3 and B8 of `propulsion/rig/`.

**Ways to need less fuel.** Idle time is the lever: 60 s less idle in the pattern saves 0.4 kg; **shutting the engine down for the glide (about 120 s) and airstarting for landing saves about 0.75 kg**, but it needs the airstart envelope (JetCat lists air restart, with no limits given; 25 s after previous operation) and a go-around plan: risk H, rig test Q7.

## 3. Tank volume on the 2.5 m fuselage for 5.5 kg
Requirement: 5.5 kg liquid at 0.80 kg/L plus 3 % ullage = **{T['need_5p5_L']:.1f} L** (4.5 kg needs {T['need_4p5_L']:.1f} L).
{'![FIG W4](figs/fig_w4_tank.png)'}
| Option | Volume L | Liquid kg | Cost | Verdict |
|---|---|---|---|---|
| Annulus x 0.3-1.3 m, 3 mm wall (as built, engine face 1.45 m) | 4.18 | {4.18/T['need_5p5_L']*5.5:.1f} | none | does not hold even the 4.5 kg bill load |
| Shell bump +2 mm | 5.43 | {5.43/T['need_5p5_L']*5.5:.1f} | +4 N | holds the 4.5 kg bill load only with the wall at 3 mm |
| Shell bump +4 mm | 6.71 | {6.71/T['need_5p5_L']*5.5:.1f} | +8 N | 5.2 kg |
| **Shell bump +5.3 mm** | **7.1** | **5.5** | **+10.5 N, T/D -0.013** | **closes 5.5 kg** |
| Shell bump +6 mm | 8.01 | {8.01/T['need_5p5_L']*5.5:.1f} | +12 N | closes 5.5 kg and a 60 s reserve |
| Bag wall 3 to 2 mm (thin bag, no CFRP lid) | +0.6 | +0.45 | 0.08 kg less lids | helps; amateur-buildable only with welded TPU |
| Diffuser half-angle 2.4 to 2.8 deg | about +1 to 3 | +0.8 to 2.3 | -1.2 % duct recovery (about -10 N) | only if RANS separation is checked at F.1 geometry |
| Wing tank (0.25 m2, 4 % t/c) | about 1.2 usable of 3.4 | +0.9 | wet-wing seals, spar cuts | rejected: leak risk, small |
| Longer fuselage | about 0.06 per 0.1 m | negligible | | the duct fills the body: length does not help |
Drag per mm of bump over 1 m of body is scaled from the fuel/thermal result (+6 N for +2.25 mm over 1.3 m); treat as an estimate. Recommended: **+5.3 mm bump, or 4 mm plus shutdown-glide (5.5 kg to 4.75 kg)**. The F.1 compaction (engine face at 1.45 m) is what removed the volume: in Rev E.3 the bag reached x = 1.6 m.

## 4. Uncertainty distributions for the performance Monte-Carlo
Module: `propulsion/weight/engine_uncertainty.py` (`draw(n, seed)` returns sampled deck parameters and engine callables; samples for M1.1, 4 km in `out/samples.csv`).

| Parameter | Distribution | Basis |
|---|---|---|
| Compressor flow exponent | U(1.15, 1.6) | deck ensemble; rig Q3 |
| Compressor efficiency | U(0.70, 0.78) | deck ensemble |
| Static SFC | U(0.131, 0.140) kg/N/h | datasheet 0.136; 0.127 not reachable by the deck |
| Probe EGT limit | 720 C (p 0.4), 750 C (p 0.6) | 2024 table 480-720 C; datasheet 480-750 C |
| EGT offset vs calibrated | N(0, 20) K, clipped +-45 | unmeasured, rig Q2 |
| Installation factor | N(0.935, 0.025), 0.86-0.98 | duct loss 2.0-4.6 % |
| Unit thrust vs rated | N(0.975, 0.015) | AIAA P140-RX test 136-139 N vs 142 N rated |
| Idle fuel flow | U(0.85, 1.10) x 550 mL/min | ASSUMED |
| Oil premix | U(3, 5) % | JetCat 2024 table |
| Engine mass | triangular 10.9 / 11.0 / 11.6 kg | datasheet vs 2024 table |
| CFD drag | N(1, 0.06) | ASSUMED |

n = 400 decks per condition (solver failures under 3 %, dropped):
{mc_rows}
{'![FIG W3](figs/fig_w3_mc_td.png)'}
**Reading it.** The median thrust is 8 to 14 % below the bare deterministic value because the baseline sits at the optimistic end of the flow-exponent range (1.2 in a 1.15 to 1.6 prior) and the EGT limit and unit scatter only subtract. With the exponent at 1.3 or less (the rig result that the model assumes) P(T/D >= 1) at M1.1 and 13,100 ft is {cond*100:.0f} %. The prior is wide and ASSUMED, so the **median T/D of {MC['4000_1.1']['TD_P50']:.2f} is a statement about what is unknown, not about what is likely**; Phase B measurements collapse it. It does mean the dash margin cannot be shown without either the rig or the reheat option (PR #82, T/D 1.41).

## 5. Sensitivity of T/D (one at a time)
{'![FIG W1](figs/fig_w1_tornado_td.png)'}
The compressor flow exponent dominates (-0.20), then CFD drag (-0.06 to +0.07), installation factor, the EGT limit and offset (together -0.05 each), and unit thrust. SFC matters because the deck ties it to the EGT offset: a lower SFC lowers the calibrated offset to 82 K and with it the thrust at the limit.

## 6. Numbers for the mass owner
| Item | kg | Note |
|---|---:|---|
| Engine group, bill | 12.95 | |
| Engine group, bottom-up | {G['new_group_kg']:.2f} | saving {G['saving_kg']:.2f}; H1 becomes -0.14 |
| Engine mass risk | +0.35 / +0.6 | if unit is 11.35 / 11.6 kg |
| Fuel load, minimum mission | 5.5 (liquid) | 5.3 fuel + 0.2 oil; bill has 4.5, so +1.0 kg MTOW |
| Fuel load with 60 s idle reserve | 5.96 | |
| If glide shutdown adopted | 4.75 | needs airstart |
| Tank bump for 5.5 kg | +5.3 mm shell | +10.5 N drag; fuel system bag +0.05 kg |

The net propulsion effect on MTOW is about **+0.4 kg**: -{G['saving_kg']:.2f} kg (hot section) + 1.0 kg (fuel 4.5 to 5.5). The mass owner should expect the airplane to end near 27.0 kg unless the idle-time or glide-shutdown levers are accepted.

## 7. Open items and sources
Vendor casing drawing; weigh-on-receipt; rig fuel measurements (Sec. 2); the Rev F.1 shell-bump drag by CFD; airstart envelope. Sources: JetCat Basic Technical Information 2023-01-02 and datasheet V1.2 (hepf.com mirrors), JetCat PRO Engines 2024 table (jetcat.de); Rev F.1 bill (`docs/revF/MASS_BUDGET.md`, tracker, branch `claude/project-thread-ayqwgu`); six-DOF fuel study (`analysis/sixdof/fuel_study.json`, PR #80); fuel/thermal handoff; PR #82 rig and reheat packages; AIAA P140-RX test (`propulsion/SOURCES.md` S4).
"""
open(f"{HERE}/SSRC1_RevF1_Propulsion_Weight_Fuel.md", "w").write(MD)
CSS = open(f"{ROOT}/propulsion/rig/build_report_rig.py").read().split('CSS = """')[1].split('"""')[0]
html = markdown.markdown(MD, extensions=["tables"])
html = re.sub(r'src="(figs/[^"]+)"', lambda m: 'src="data:image/png;base64,' + base64.b64encode(open(f"{HERE}/{m.group(1)}", "rb").read()).decode() + '"', html)
open(f"{HERE}/SSRC1_RevF1_Propulsion_Weight_Fuel.html", "w").write(f"<!doctype html><meta charset=utf-8><title>SSRC-1 Rev F.1 propulsion weight and fuel</title>{CSS}<body>{html}<footer><b>Benny</b> · 2026-12-22 · SSRC-1 Rev F.1 · propulsion/weight</footer></body>")
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Engine group"; ws.append(["ID", "Row", "kg", "Basis"]); [ws.append(list(r)) for r in G["rows"]]; ws.append(["", "Bill total", "=SUM(C2:C11)"]); ws.append([]); ws.append(["Bottom-up", "", "", ""]); [ws.append(["", a, b_, c]) for a, b_, c in G["bottom_up"]]
w2 = wb.create_sheet("MC"); w2.append(["case", "mult P10", "P50", "P90", "TD P10", "P50", "P90", "P(TD>=1)", "P(TD>=1.05)"]); [w2.append([k, v["mult_P10"], v["mult_P50"], v["mult_P90"], v["TD_P10"], v["TD_P50"], v["TD_P90"], v["P_TD_ge_1"], v["P_TD_ge_1p05"]]) for k, v in MC.items()]
wb.save(f"{HERE}/SSRC1_RevF1_Propulsion_Weight_Workbook.xlsx"); print("ok", G["saving_kg"], cond)
