"""Builds propulsion/reheat/SSRC1_RevE_Reheat_Option.{md,html}, figures, workbook, out/mass.json. Run after reheat_calc.py and reheat_thermal.py."""
import json, math, os, re, base64
import numpy as np, markdown, openpyxl
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
C = json.load(open(f"{HERE}/out/reheat.json")); TH = json.load(open(f"{HERE}/out/thermal.json"))
BLUE, AMB, TEAL, COR, VIO, TXT, MUT, BOR = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MUT, "text.color": TXT, "xtick.color": MUT, "ytick.color": MUT, "axes.labelcolor": TXT})
N2L = 0.224809; KG2LB = 2.20462
def case(M, h, T, e):
    for r in C["cases"]:
        c = r["case"]
        if r["ok"] and c["M"] == M and c["h"] == h and c["Tt7"] == T and c["eta"] == e: return r
HL = (1550.0, 0.8)
# ---------- mass ----------
L_tot = 0.65; D_gas = 0.140; rho_in, rho_ti, rho_cer = 8440.0, 4430.0, 400.0
A_shell = math.pi*0.147*L_tot
m = {
 "IN625 liner shell 0.3 mm, 0.65 m (replaces 0.50 kg dry shroud)": A_shell*0.0003*rho_in,
 "Ceramic fibre hot face 3 mm x 0.5 m (400 kg/m3, ASSUMED)": math.pi*0.143*0.5*0.003*rho_cer,
 "Flameholder (2 V-gutter rings, IN625 0.6 mm) + 3 struts": 0.10,
 "Spray bar: 2 rings 1/4 in SS tube, 24 jets, feed tube": 0.10,
 "Variable nozzle: 8 IN625 petals 0.4 mm, unison ring, hinges": 0.30,
 "Linear actuator (Actuonix P16 class) + linkage": 0.14,
 "Fuel pump + solenoid + 1.5 m AN-4 line + fittings": 0.45,
 "Controller (Teensy-class), thermocouple amps, wiring": 0.08,
 "Aft body +0.15 m: Ti skin 0.4 mm, frame, blanket, foil": 0.22,
}
dry_shroud = 0.50
m_gross = sum(m.values()); m_net = m_gross-dry_shroud
mf4 = case(1.1, 4000, *HL)["mf_ab"]; fuel20 = 20*mf4; fuel20_lo = 20*case(1.1, 4000, 1550.0, 0.9)["mf_ab"]
json.dump(dict(items=m, gross=m_gross, net_vs_dry_shroud=m_net, fuel_20s_kg=fuel20, total_with_fuel=m_net+fuel20), open(f"{HERE}/out/mass.json", "w"), indent=1)
# ---------- figures ----------
fig, ax = plt.subplots(figsize=(7.4, 3.8)); xs = np.arange(4); w = 0.26
for i, (T, col) in enumerate(((1400.0, BLUE), (1550.0, AMB), (1700.0, TEAL))):
    ax.bar(xs+(i-1)*w, [case(M, 4000, T, 0.8)["ratio"] for M in (0.9, 1.02, 1.1, 1.2)], w, color=col, label=f"Tt7 {T:.0f} K ({T*1.8-459.67:,.0f} F)")
ax.axhline(1.0, color=MUT, lw=0.8); ax.set_xticks(xs); ax.set_xticklabels(["M0.9", "M1.02", "M1.1", "M1.2"]); ax.set_ylim(1.0, 1.55); ax.set_ylabel("wet / dry net thrust, 13,100 ft", family="monospace", fontsize=8)
ax.legend(fontsize=7, frameon=False, loc="upper left"); ax.grid(axis="y", color=BOR, lw=0.6)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(0.01, 0.005, "FIG R1  Thrust augmentation ratio, eta_ab 0.80, cold loss 6 %, nozzle opens to hold turbine back-pressure.  Deck + Rayleigh model, 2026-12-22", fontsize=6.3, color=MUT, family="monospace"); fig.savefig(f"{HERE}/figs/fig_r1_ratio.png", dpi=130); plt.close(fig)
fig, ax = plt.subplots(figsize=(7.4, 3.8)); ts = [5, 10, 15, 20, 30, 45, 60]
for key, lab, col, ls in (("with_ceramic", "IN625 0.3 mm behind 3 mm ceramic, gas 1550 K", BLUE, "-"), ("bare_0p3", "bare IN625 0.3 mm", COR, "-"), ("bare_1p0", "bare IN625 1.0 mm", COR, "--")):
    ax.plot(ts, [TH[key]["hist"][str(t)]["IN625"] for t in ts], color=col, ls=ls, lw=2, label=lab)
ax.plot(ts, [TH["with_ceramic"]["hist"][str(t)]["blanket_hot"] for t in ts], color=AMB, lw=2, label="blanket hot face (ceramic case)"); ax.plot(ts, [TH["with_ceramic"]["hist"][str(t)]["skin"] for t in ts], color=TEAL, lw=2, label="outer Ti skin (ceramic case)")
ax.axhline(1250, color=MUT, ls=":", lw=1); ax.text(46, 1262, "IN625 short-time limit ~1250 K (ASSUMED)", fontsize=6.5, color=MUT); ax.axhline(923, color=MUT, ls=":", lw=1); ax.text(46, 935, "aerogel limit 923 K", fontsize=6.5, color=MUT)
ax.set_xlabel("seconds after light-up", family="monospace", fontsize=8); ax.set_ylabel("K", family="monospace", fontsize=8); ax.legend(fontsize=6.5, frameon=False, loc="center right"); ax.grid(color=BOR, lw=0.6)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(0.01, 0.005, "FIG R2  Liner transient at light-up. 1-D wall model, h_gas 400 W/m2K + gas radiation (eps 0.15), ceramic k 0.25 W/mK (ASSUMED).  2026-12-22", fontsize=6.3, color=MUT, family="monospace"); fig.savefig(f"{HERE}/figs/fig_r2_thermal.png", dpi=130); plt.close(fig)
# section drawing
fig, ax = plt.subplots(figsize=(11, 4.0)); ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(0, 36); ax.set_ylim(-5.2, 5.2)   # inches from engine exit
rg = 140/2/25.4
def tube(x0, x1, r, col, lw=1.6): ax.plot([x0, x1], [r, r], color=col, lw=lw); ax.plot([x0, x1], [-r, -r], color=col, lw=lw)
ax.add_patch(Rectangle((-0.01, -4.61*0.55), 0.01, 4.61*1.1, fc=TXT)); 
ax.add_patch(Polygon([[0, 2.0], [4.0, rg], [4.0, -rg], [0, -2.0]], fc="#E8EAED", ec=TXT)); ax.text(2, 0, "diffuser\n4 in", ha="center", fontsize=7)
tube(4, 28, rg+0.12, BLUE); ax.add_patch(Rectangle((4, rg-0.01), 24, 0.12, fc="#F5D9A8", ec="none", alpha=0.0))
ax.add_patch(Rectangle((8.5, rg-0.12), 19.7, 0.12, fc="#E5C48D", ec=TXT, lw=0.4)); ax.add_patch(Rectangle((8.5, -rg), 19.7, 0.12, fc="#E5C48D", ec=TXT, lw=0.4))
ax.text(18, rg+0.35, "ceramic fibre hot face 3 mm (to x = 28 in)  |  IN625 shell 0.3 mm  |  gap + 4 mm blanket + Ti skin outside", ha="center", fontsize=7, color=BLUE)
for r in (1.25, 3.0): ax.add_patch(Polygon([[6.2, r+0.4], [6.9, r], [6.2, r-0.4]], fc=VIO, ec=TXT, lw=0.6)); ax.add_patch(Polygon([[6.2, -r+0.4], [6.9, -r], [6.2, -r-0.4]], fc=VIO, ec=TXT, lw=0.6))
ax.text(6.5, 4.4, "V-gutter flameholder\nrings (blockage 30 %)", ha="center", fontsize=7, color=VIO)
for xs_ in (4.8,): 
    ax.plot([xs_, xs_], [-rg, rg], color=COR, lw=2.2); ax.text(xs_-0.2, -4.7, "spray bar rings\n24 x 0.44 mm jets", ha="center", fontsize=7, color=COR)
# nozzle petals
ax.add_patch(Polygon([[28, rg], [34, 2.32], [34, 2.0], [28, rg-0.12]], fc="#C9CCD2", ec=TXT)); ax.add_patch(Polygon([[28, -rg], [34, -2.32], [34, -2.0], [28, -rg+0.12]], fc="#C9CCD2", ec=TXT))
ax.text(31, 3.6, "8 petals: dry throat 4.04 in\nwet throat 4.65 in", ha="center", fontsize=7)
ax.annotate("", xy=(36, 0), xytext=(30, 0), arrowprops=dict(arrowstyle="->", color=COR, lw=2)); ax.text(33, 0.6, "jet", color=COR, fontsize=8)
ax.text(1, -3.6, "engine exit\n(stock nozzle removed,\nvendor OK needed)", fontsize=6.5, color=MUT)
ax.annotate("", xy=(4, -5.0), xytext=(34, -5.0), arrowprops=dict(arrowstyle="<->", color=MUT, lw=0.8)); ax.text(19, -5.15, "reheat module 25.6 in (0.65 m) behind engine exit", ha="center", fontsize=7, family="monospace")
fig.text(0.01, 0.005, "FIG R3  Reheat module section (schematic, vertical exaggerated 1:1 here).  Gas duct ID 5.51 in (140 mm); radial stack leaves 2 mm margin inside the 81 mm OML.  2026-12-22", fontsize=6.3, color=MUT, family="monospace"); fig.savefig(f"{HERE}/figs/fig_r3_section.png", dpi=130); plt.close(fig)
# ---------- tables ----------
def tab_perf():
    s = "| Condition | Dry net lbf (N) | Wet net lbf (N), 1550 K (1400 K to 1700 K) | Ratio | Reheat fuel lb/s (kg/s), eta 0.80 (0.65 to 0.90) | SFC dry / wet lb/lbf/h | T/D dry | T/D wet |\n|---|---|---|---|---|---|---|---|\n"
    for h in (3000, 4000, 5000):
        for M in (0.9, 1.02, 1.1, 1.2):
            r = case(M, h, *HL); lo = case(M, h, 1400.0, 0.8); hi = case(M, h, 1700.0, 0.8); fl = case(M, h, 1550.0, 0.65); fh = case(M, h, 1550.0, 0.9)
            td = lambda x: "n/a" if x is None else f"{x:.2f}"
            s += f"| M{M} at {h/0.3048:,.0f} ft ({h/1000:.0f} km) | {r['F_dry']*N2L:.0f} ({r['F_dry']:.0f}) | {r['F_wet']*N2L:.0f} ({r['F_wet']:.0f}) ({lo['F_wet']*N2L:.0f} to {hi['F_wet']*N2L:.0f}) | {r['ratio']:.2f} | {r['mf_ab']*KG2LB:.3f} ({r['mf_ab']:.4f}) ({fh['mf_ab']*KG2LB:.3f} to {fl['mf_ab']*KG2LB:.3f}) | {r['mf_dry']/r['F_dry']*3600*9.807:.2f} / {r['sfc_wet']*9.807:.2f} | {td(r['TD_dry'])} | {td(r['TD_wet'])} |\n"
    return s
def tab_mass():
    s = "| Item | kg | lb |\n|---|---|---|\n" + "".join(f"| {k} | {v:.2f} | {v*KG2LB:.2f} |\n" for k, v in m.items())
    s += f"| **Gross reheat hardware** | **{m_gross:.2f}** | **{m_gross*KG2LB:.2f}** |\n| less dry shroud it replaces | -{dry_shroud:.2f} | -{dry_shroud*KG2LB:.2f} |\n| **Net hardware** | **{m_net:.2f}** | **{m_net*KG2LB:.2f}** |\n| Dash fuel, 20 s at M1.1 / 13,100 ft (eta 0.8) | {fuel20:.2f} | {fuel20*KG2LB:.2f} |\n| **Option total with 20 s of fuel** | **{m_net+fuel20:.2f}** | **{(m_net+fuel20)*KG2LB:.2f}** |\n"
    return s
r4 = case(1.1, 4000, *HL); rr = TH["with_ceramic"]["hist"]
jet_area = r4["mf_ab"]/800/(0.7*math.sqrt(2*6e5/800)); jet_d = math.sqrt(4*jet_area/24/math.pi)*1e3
MD = f"""
<span class="tag">REV A · DRAFT · 2026-12-22</span>

# SSRC-1 dash-only reheat option (P1000)

**Abstract.** Benny's new rules are buildable in an amateur shop and COTS first. A reheat module for the P1000 is feasible on those terms only as a **dash-only, 20 s device**. At M1.1 and 13,100 ft (4 km) it raises bare net thrust from {r4['F_dry']*N2L:.0f} lbf to {r4['F_wet']*N2L:.0f} lbf ({r4['F_dry']:.0f} to {r4['F_wet']:.0f} N, x{r4['ratio']:.2f}) at a 1550 K (2,330 F) reheat temperature and 80 % combustion efficiency, for {r4['mf_ab']*KG2LB:.3f} lb/s ({r4['mf_ab']:.4f} kg/s) of extra fuel: **T/D goes from {r4['TD_dry']:.2f} to {r4['TD_wet']:.2f}**. Hardware adds **{m_net:.2f} kg net** after it replaces the 0.50 kg dry shroud, plus {fuel20:.2f} kg of fuel for 20 s, **{m_net+fuel20:.1f} kg in all**, against the 3.9 kg of the Rev D study. The cost is not mass alone: the module needs a **0.65 m tail gap, 0.15 m more than Rev E**, a 1.3 x larger nozzle throat in reheat, and the vendor must allow the stock nozzle to be removed.

*Everything here is a model, not a test. No commercial micro-reheat exists; efficiency, flame stability and the liner life are the three numbers the rig must produce. Mass at 25 kg is already over the rule, so this option is for the dash margin, not for the mass closure.*

## 1. What changed since the Rev D engine study
The Rev D study (`src/ssrc/engine_study.py`, `analysis/engine_study.json`) put a **P1000AB** at 1450 K, with a 2.4 kg reheat module, 1.2 kg of accessories, 0.45 m extra length and a variable nozzle assumed, for +3.6 kg and +0.35 kg of fuel; total mass 26.9 kg against the 24.9 kg cap, T/D 1.28 at M1.1 and 3 km. It did not fit the cap, so it was dropped.

| | Rev D study | This design |
|---|---|---|
| Philosophy | continuous duty, assumed cooling | **dash-only, 20 s per light-up**, heat-sink liner |
| Liner | not specified | 3 mm ceramic fibre hot face + 0.3 mm IN625 shell |
| Module mass | 3.6 kg (2.4 + 1.2 accessories) | {m_gross:.2f} kg gross, {m_net:.2f} kg net of the dry shroud |
| Added length | 0.45 m | 0.15 m beyond the Rev E 0.5 m tail gap |
| Nozzle | variable, assumed | 8-petal IN625 iris, one linear actuator |
| Reheat temperature | 1450 K | 1550 K reference (1400 to 1700 K studied) |
| Basis | scaling | Rayleigh model on the calibrated deck, wall transient |

The lighter module comes from three changes: no cooling system (the ceramic hot face absorbs the heat for 20 s), reusing the shroud function as the liner, and a shorter module. Reheat still adds weight, so it still does not make the mass cap; it buys T/D. The Rev E tip-fin and canard layout already holds the M1.1 T/D around 1.09 to 1.19 dry; reheat raises that to about 1.4 for 20 s.

## 2. Performance
{tab_perf()}
{'![FIG R1](figs/fig_r1_ratio.png)'}

Model: engine core state (pt5, Tt5, air flow) from the calibrated deck with Rev E duct recovery; heat addition by Rayleigh flow in a 5.51 in (140 mm) duct (Mach {r4['M1']:.2f} at the flameholder, Mach {r4['M2']:.2f} after); cold total-pressure loss 6 %; the nozzle opens so the turbine sees the same pt5 as dry (throat x{r4['area_ratio']:.2f}, {r4['A8_dry_m2']*1550:.1f} to {r4['A8_wet_m2']*1550:.1f} in2); exhaust expanded to ambient. Installed thrust uses the same 0.935 factor and the Rev E CFD drag. **Reference check**: M-DOT's dump afterburner on a Sundstrand TJ-90 (DTIC ADA263727) reached 1.57x at 2,650 F reheat temperature, with a 1.49 area ratio dump flameholder; flameout, not temperature, limited it. This model gives x{case(1.1,4000,1700.0,0.8)['ratio']:.2f} at 1700 K (2,600 F) at M1.1, 13,100 ft, lower than the TJ-90 ratio. The two engines, ducts and loss assumptions differ (TJ-90 turbine exit about 1,630 F), so the model is not validated by this comparison; the rig is.

**Range of the key assumptions.** Thrust depends on the reheat temperature actually reached; combustion efficiency decides how much fuel it takes: at M1.1 and 13,100 ft, {case(1.1,4000,1550.0,0.9)['mf_ab']:.4f} kg/s at 90 % efficiency, {case(1.1,4000,1550.0,0.65)['mf_ab']:.4f} kg/s at 65 %. The duct Mach number at the flameholder is {r4['M1']:.2f}, above the 0.3 usual for stable dump flameholding; R7 on the rig tests blow-off, and 144 mm is the largest duct the radial stack allows (Mach 0.33).

## 3. Fuel
Reheat roughly doubles the fuel burn: {r4['mf_ab']*KG2LB*3600:.0f} lb/h extra at M1.1 and 13,100 ft on top of the dry {r4['mf_dry']*KG2LB*3600:.0f} lb/h; wet SFC about {r4['sfc_wet']*9.807:.2f} lb/lbf/h against {r4['mf_dry']/r4['F_dry']*3600*9.807:.2f} dry. A 20 s dash adds **{fuel20:.2f} kg** ({fuel20_lo:.2f} kg at 90 % efficiency); 10 s adds {fuel20/2:.2f} kg. Reheat shortens the transonic acceleration, which saves dry fuel; that saving is not credited. The fuel bag has no room for more: the extra mass is a Rev F mass-closure item.

## 4. Hardware design (amateur-buildable, COTS first)
{'![FIG R3](figs/fig_r3_section.png)'}
**Layout.** Stock exhaust nozzle removed (vendor must confirm the P1000 nozzle/tail-cone assembly is a separate bolt-on part, and allow a replacement); 4 in conical diffuser to a 5.51 in (140 mm) duct; V-gutter flameholder at 6 in; spray bar upstream at 4.8 in; 20 in combustor; 8-petal nozzle. Total {L_tot} m. Every part below is sheet metal that is rolled, TIG-welded or laser cut, or an off-the-shelf part.

**Flameholder.** Two concentric V-gutter rings, 0.6 mm IN625, 30 % blockage, held by three struts; a flat sheet pattern rolled and welded.

**Spray bar.** Two rings of 1/4 in stainless tube with 24 jets of {jet_d:.2f} mm (flow {r4['mf_ab']:.3f} kg/s at 6 bar, Cd 0.7, 800 kg/m3), fed by one tube through the diffuser wall. Drill with a micro drill press.

**Ignition.** The gas is 1135 K at the flameholder, well above kerosene autoignition, so light-up is by **hot-streak autoignition** with no igniter; a backup glow plug in the flameholder wake is optional. This is a hypothesis for the rig to confirm.

**Liner.** Fig R2: with 3 mm of ceramic board the IN625 shell reaches {rr['20']['IN625']:.0f} K at 20 s and {rr['30']['IN625']:.0f} K at 30 s, the blanket hot face {rr['20']['blanket_hot']:.0f} K and {rr['30']['blanket_hot']:.0f} K (aerogel limit 923 K), the outer Ti skin only {rr['20']['skin']:.0f} K ({rr['20']['skin']*1.8-459.67:.0f} F). A bare IN625 liner reaches 1,500 K in 10 s whatever its thickness (0.3 or 1 mm): it cannot work. Ram air cannot cool the liner: total pressure in the duct is higher than the free-stream pressure at M1.1. **Limit: 20 s per light-up**, then a rpm-idle cool-down of at least 90 s.
{'![FIG R2](figs/fig_r2_thermal.png)'}

**Nozzle.** Dry throat 4.04 in (102.6 mm); in reheat it must open about x{r4['area_ratio']:.2f} (4.65 in dia) to hold the turbine back-pressure. A **fixed nozzle sized for reheat** would put the engine on an oversized nozzle when dry: pt5 falls about 25 %, the turbine over-expands and the ECU sees an unplanned operating point, risking overspeed and a lower dry thrust; a **fixed nozzle sized for dry** would raise turbine back-pressure about 40 % in reheat and surge the compressor. Both are rejected. The recommended nozzle is the 8-petal iris with a unison ring and one linear actuator (about 300 N), two positions only (dry, wet), set by the controller before fuel is injected and confirmed by a limit switch.

**Controls and safety.** Teensy-class controller reading the P1000 ECU (rpm, EGT), a downstream type K probe and the nozzle limit switch. Interlocks: reheat only above 90 % rpm, M above 0.85, not on the ground without the cooling fan and a 10 s limit; nozzle to wet first, then fuel; abort to dry on probe EGT above 750 C for 3 s, flameout (thrust drop), nozzle not at wet, fuel pressure fault, or 20 s elapsed. Fail-safe: normally-closed solenoid, spring-return nozzle to dry.

**COTS parts and prices (all ESTIMATE; get quotes).**

| Item | Part (COTS family) | Qty | Est. $ |
|---|---|---|---|
| Fuel pump 12 V, 3 to 4 L/min | Walbro GSL392 class in-line pump (kerosene lubricity to confirm) | 1 | 90 |
| Solenoid valve, NC | ASCO 8262 class, 24 V | 1 | 160 |
| Fuel line AN-4 PTFE + fittings | Earls / Summit | 1 | 120 |
| Spray tube 1/4 in 316 SS, 6 ft | McMaster-Carr | 1 | 40 |
| IN625 sheet 0.012 in, 12 x 36 in; 0.024 in | McMaster-Carr (nickel alloy 625 sheets; 0.063 in page read, thin gauges to confirm) | 2 | 260 |
| Ceramic fibre board, 1260 C class, 3 mm | Unifrax Duraboard / Cotronics Rescor family | 1 | 80 |
| Linear actuator 12 V, 450 N class | Actuonix P16-P | 1 | 130 |
| Controller, thermocouple amp, K probe | PJRC Teensy 4.1, MAX31856, Omega K probe | 1 | 150 |
| Hinge pins, bolts, rivets | A286 / 310 SS hardware | 1 | 60 |
| Backup glow plug (optional) | Bosch-class | 1 | 25 |
| **Total** | | | **about $1,100** |

**Fabrication.** All hot parts are 0.3 to 0.6 mm IN625 sheet: laser-cut or hand-cut with a pattern, rolled on slip rolls, TIG-welded with argon back-purge; petals are bent on a brake and hinge on 3 mm pins. No casting, no 5-axis machine, no spinning.

## 5. Effect on the airframe
* **Aft fuselage temperature.** Outer Ti skin {rr['20']['skin']:.0f} to {rr['30']['skin']:.0f} K ({rr['20']['skin']*1.8-459.67:.0f} to {rr['30']['skin']*1.8-459.67:.0f} F) at 20 to 30 s, compared with 134 F in dry flight: no change to the Ti 0.4 mm and IN625 aft tube sizing. Ground runs with reheat are limited to 10 s with the fan.
* **Length and CG.** The reheat duct needs a 0.65 m tail gap: either move the engine 0.15 m forward (fuel volume was already short) or lengthen the aft body 0.15 m (+0.22 kg included above, more wetted area, no change to the boat-tail slope). Rev F decides.
* **Nozzle base.** Wet exit diameter 4.65 in (118 mm) against the 6.4 in (162 mm) OML: no base-drag penalty.
* **T/D.** M1.1 at 13,100 ft goes from {r4['TD_dry']:.2f} to {r4['TD_wet']:.2f}; at M1.2 and 9,800 ft (3 km) {case(1.2,3000,*HL)['TD_dry']:.2f} to {case(1.2,3000,*HL)['TD_wet']:.2f}. This removes the T/D risk at the M1.1 point and makes M1.2 usable, for 20 s.
* **Mass closure.** +{m_net:.2f} kg hardware and +{fuel20:.2f} kg fuel go onto a baseline that is already above the rule (25.7 kg best case). If the dash can be done dry at 5 km, reheat is not needed; if not, it is a candidate for the Boom waiver conversation.

## 6. Mass of the option
{tab_mass()}
## 7. Rig test plan (extends `docs/thrust_rig_test_plan.md` and `propulsion/rig/`)
Prerequisite: Phase A calibration, the plenum rig (Phase B) at B4/B5 with the dry shroud baseline, written vendor approval to remove the nozzle.

| Step | Test | Pass criterion | If it fails |
|---|---|---|---|
| R0 | Cold flow: pressure drop of diffuser + flameholder at 1.9 kg/s on the plenum (no fuel) | total-pressure loss under 8 % | thin gutters, reduce blockage |
| R1 | Spray pattern, bench, 6 bar, water or Jet A | 24 jets within 10 % flow; no wall wetting | redrill jets |
| R2 | Nozzle cycle, cold, 100 cycles | 0.3 s travel, stops repeatable | rebuild unison ring |
| R3 | Dry run with the new nozzle (wet-open vs dry-closed) | dry thrust within 3 % of baseline | redesign petal leakage |
| R4 | First light-up at B3 equivalent, 5 s | thrust rise at least 1.15x; engine rpm steady | change flameholder blockage, raise reheat temperature |
| R5 | Sweep Tt7 1400, 1550, 1700 K at B4 and B5, 10 s each | ratio 1.2 to 1.4; no flameout; liner under 1250 K | move to the ceramic board in a longer section |
| R6 | 20 s endurance, then 90 s cool-down, 5 cycles | liner and ceramic intact; blanket below 923 K | cut limit to 10 s |
| R7 | Blow-off map: fuel flow versus face pressure and Mach | no lean blow-off inside the flight points | shorten gap between gutters |
| R8 | Abort tests: kill reheat fuel at full wet; nozzle fails dry | no compressor surge, thrust returns in 1 s | increase nozzle speed |

Added instrumentation: 8 wall thermocouples (ceramic hot face, IN625, blanket), 2 static pressures in the duct, reheat fuel flow (turbine meter or tank scale), UV or thermocouple flame detection. Stop rules add: IN625 above 1250 K, ceramic face above 1650 K, blanket above 923 K, rpm above 105 %, thrust drop greater than 20 % in 0.3 s, EGT probe above 750 C.

**Decisions.** Efficiency below 0.65 or a flameout at B4/B5: reheat does not pay, withdraw it. Ratio above 1.2 with 20 s liner life: adopt as dash option (Rev F decision on tail gap and mass).

## 8. Open items and sources
Vendor: whether the P1000 stock nozzle can be removed or replaced; engine exit flange dimensions. Efficiency, blow-off, hot-streak ignition, ceramic board life are all assumptions. Prices are estimates.

Sources: M-DOT TJ-90 afterburner report (DTIC ADA263727, apps.dtic.mil); inlet/nozzle thermal study (`inlet_nozzle/REPORT.md`); `src/ssrc/engine_study.py` and `analysis/engine_study.json` (Rev D study); deck `propulsion/p1000_deck.py`; drag `analysis/revE_perf.json`; McMaster-Carr nickel alloy 625 sheets (mcmaster.com); JetCat P1000 datasheet (S1, S2). Rayleigh flow, nozzle and Dittus-Boelter relations are textbook (UNVERIFIED primary).
"""
open(f"{HERE}/SSRC1_RevE_Reheat_Option.md", "w").write(MD)
CSS = open(f"{ROOT}/propulsion/rig/build_report_rig.py").read().split('CSS = """')[1].split('"""')[0]
html = markdown.markdown(MD, extensions=["tables"])
html = re.sub(r'src="(figs/[^"]+)"', lambda mm: 'src="data:image/png;base64,' + base64.b64encode(open(f"{HERE}/{mm.group(1)}", "rb").read()).decode() + '"', html)
open(f"{HERE}/SSRC1_RevE_Reheat_Option.html", "w").write(f"<!doctype html><meta charset=utf-8><title>SSRC-1 reheat option</title>{CSS}<body>{html}<footer><b>Benny</b> · 2026-12-22 · SSRC-1 Rev E · propulsion/reheat</footer></body>")
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Performance"
ws.append(["M", "h (m)", "Tt7 (K)", "eta_ab", "Dry net (N)", "Wet net (N)", "Ratio", "Reheat fuel (kg/s)", "Wet SFC (kg/N/h)", "T/D dry", "T/D wet", "Nozzle area ratio", "Duct Mach in", "pt7/pt5"])
for r in C["cases"]:
    if r["ok"]: c = r["case"]; ws.append([c["M"], c["h"], c["Tt7"], c["eta"], r["F_dry"], r["F_wet"], r["ratio"], r["mf_ab"], r["sfc_wet"], r.get("TD_dry"), r.get("TD_wet"), r["area_ratio"], r["M1"], r["pt7_pt5"]])
w2 = wb.create_sheet("Mass"); w2.append(["Item", "kg"]); [w2.append([k, v]) for k, v in m.items()]; w2.append(["Gross", "=SUM(B2:B10)"]); w2.append(["Dry shroud replaced", -dry_shroud]); w2.append(["Net", "=B11+B12"]); w2.append(["20 s fuel", fuel20]); w2.append(["Total", "=B13+B14"])
wb.save(f"{HERE}/SSRC1_RevE_Reheat_Workbook.xlsx"); print("mass", m_gross, m_net, fuel20)
