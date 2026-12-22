"""Builds engine_survey/figs/fig_survey.png and ENGINE_SURVEY.md from out/survey.json. python3 engine_survey/build_report.py"""
import json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{H}/out/survey.json")); N = json.load(open(f"{H}/out/survey_nobody.json"))
nb = {r["id"]: r for r in N["cands"]}; KG = 2.20462; BLUE = "#2f6bff"
fig, ax = plt.subplots(figsize=(9, 5.4), dpi=130); ax.axhline(25, color="#c0392b", lw=1); ax.axvline(0.8, color="#888", lw=1, ls="--")
ax.text(0.02, 25.15, "Boom rule 25 kg (55 lb)", color="#c0392b", fontsize=8)
for r in S["cands"]:
    x = r["p"]["1.1_4000"]; y = r["mtow"]; rh = r["id"].endswith("+RH")
    ax.scatter(x, y, s=46, color=("#e67e22" if rh else BLUE), zorder=3); ax.annotate(r["id"], (x, y), fontsize=6.5, xytext=(3, 3), textcoords="offset points")
ax.set_xlabel("P(T/D >= 1) at Mach 1.1, 13,100 ft (4 km), model distribution"); ax.set_ylabel("MTOW after mass spiral, kg"); ax.set_xlim(-0.02, 1.05)
ax.set_title("SSRC-1 Rev F.2 engine candidates: nothing is lighter than 25 kg and above 80 % (blue dry, orange with dash reheat)", fontsize=8.5); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(f"{H}/figs/fig_survey.png")
def lb(k): return f"{k*KG:.1f} lb ({k:.2f} kg)"
rows = ["| Candidate | Static thrust lbf (N) | Engine mass incl. accessories | Fuel | MTOW | vs 25 kg | P(T/D>=1) M1.1 at 3 / 4 / 5 km | same, no body-width penalty (4 km) | Availability |", "|---|---|---|---|---|---|---|---|---|"]
for r in sorted(S["cands"], key=lambda r: r["mtow"]):
    p = r["p"]; rows.append(f"| {r['label']} | {r['F_static']*0.2248:.0f} ({r['F_static']:.0f}) | {lb(r['m_engines'])} | {lb(r['fuel_kg'])} | {lb(r['mtow'])} | {(r['mtow']-25)*KG:+.1f} lb | {p['1.1_3000']*100:.0f} / {p['1.1_4000']*100:.0f} / {p['1.1_5000']*100:.0f} % | {nb[r['id']]['p']['1.1_4000']*100:.0f} % | {r['avail']} |")
b = S["bound"]; hy = S["hyp"]
md = f"""# SSRC-1 Rev F.2 engine survey: can a different engine close 25 kg (55 lb)?
Branch claude/project-thread-j9q780, `engine_survey/` (calc `survey_calc.py`, report `build_report.py`, data `out/survey.json`). US customary with SI in parentheses.

## Answer
**No engine on the market closes 25 kg (55 lb) with margin and a dash probability above 80 %.** The only candidates that reach 80 % at Mach 1.1 and 13,100 ft (4 km) are heavier than the P1000 (PBS TJ150, 3 x TJ40 with reheat, P1000 with reheat), and every candidate that is lighter loses the dash. The closest dry-and-light case is 2 x PBS TJ40-G1: {lb(25.08)} MTOW but P(dash) about 1 %. The P1000 itself stays the best dry choice (62 lb / 27.5 kg, P(dash) 35 % at 4 km).
Why: engine thrust-to-weight is about the same across makers (90-130 N/kg bare). Small engines have worse fuel consumption (0.15-0.18 kg/N/h against 0.127), so the fuel needed grows faster than the engine mass shrinks, and a cluster of engines widens the fuselage (area-rule drag). Getting P(dash) = 80 % dry needs about {b['F_P80']*0.2248:.0f} lbf ({b['F_P80']:.0f} N) installed-equivalent P1000 thrust; at the best thrust-to-weight seen (125 N/kg, PBS TJ40) that engine would still leave {lb(next(h['mtow'] for h in hy if h['TW']==125 and h['target']=='P80'))} MTOW. Only an engine at about 150 N/kg including accessories (no such unit exists) reaches {lb(next(h['mtow'] for h in hy if h['TW']==150 and h['target']=='P80'))}.

![survey](figs/fig_survey.png)

## Ranking (sorted by MTOW; Mach 1.1 dash, P(T/D >= 1) from the same 400-sample Monte-Carlo as PR #82)
{chr(10).join(rows)}

"+RH" = dash-only reheat (x1.19-1.31 thrust at Tt7 1550 K, PR #82 propulsion/reheat), mass +1.92 kg net and +0.78 kg dash fuel for a 1,100 N engine, scaled with thrust and +15 % per extra engine (ASSUMED).

## Survey of makers (published data only; no vendor was contacted; prices need a quote unless shown)
| Maker / model | Thrust N | Mass kg | Length x dia mm | Fuel | Source |
|---|---|---|---|---|---|
| JetCat P250 / P300 / P350 / P400 / P500 / P550 / P1000 | 250 / 300 / 360 / 425 / 492 / 550 / 1100 | 2.16 / 2.87 / 2.89 / 4.01 / 4.9 / 4.9-5.3 / 11.35 (11.0 with accessories, 2023) | 322-505 x 121-234 (P1000 444, GH 505) | 0.66-2.32 kg/min, EGT 480-720/750 C | [JetCat PRO table 2024](https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf) |
| PBS TJ40-G1 / G2 | 395-425 | 3.4 / 3.8 | 304 / 373 x 147 | SFC 0.147 | [PBS brochure 24-01](https://pbs.cz/getmedia/c7ac4445-2169-4588-a25f-b2412627e24f/PBS-Brochure-Turbine-Engines-24-01.pdf.aspx?ext=.pdf) |
| PBS TJ80-90 / TJ80-120 / TJ100 / TJ150 | 900 / 900-1200 / 1100-1250 / 1500 | 12.5 / 12.8 / 17.6 / 17.1 | 511-636 x 235-272 | SFC 0.120-0.126 | brochure above; [TJ80-90](https://www.pbs.cz/en/Aerospace/Aircraft-Engines/Jet-Engine-PBS-TJ80-90) |
| AMT Netherlands Nike | 784 | 8.77 dry | 524 x 201 | not published | [AMT Nike (Wikipedia)](https://en.wikipedia.org/wiki/AMT_Nike); AMT Olympus HP is 230 N ([listing](https://barnardmicrosystems.com/UAV/engines/turbine.html)) |
| USMT-400 (United States Micro Turbine, founded 2026) | 400 | 3.75 | 355 x 150 | not published | [Janes, AFA 2026](https://www.janes.com/defence-intelligence-insights/defence-news/defence/afa-2026-united-states-micro-turbine-targets-us-small-jet-engine-market): no price or dates yet |
| Swiwin SW220B / SW240B | 216 / 235 | 1.70 (bare) / not read | 275 x 116 | 660 g/min, EGT 650 C, GBP 2,899.99 | [Sussex Model Centre](https://sussex-model-centre.co.uk/products/sw220b-turbine-jet-22kg-thrust), [TJD Models](https://www.tjdmodels.com/product-category/engines/jet-turbines/) |
| KingTech K-210G4 / K-260G4 | 206 / 255 | 1.74 / 2.2 | 280-299 x 113-120 | 590 / 760 g/min, EGT 650-700 C, EUR 3,299 / USD 3,730 | [Aerobertics](https://aerobertics.be/en_be/k210g4), [Helidirect](https://www.helidirect.com/products/kingtech-k-260g4-turbine-engine) |
| Xicoy | X90 90, X120 120 | not published | not published | | [rc-network](https://www.rc-network.de/threads/neue-xicoy-turbinen-x90-und-x120.11821166/): nothing above 120 N found |
| Jet Central, Frank Turbine, Hawk, Kolibri | Mammoth 25.5 kgf (250 N), FT-250 about 250 N, no larger found | FT-250 1.9 kg bare | | | [Chief Aircraft](https://chiefaircraft.com/jct-mammoth.html), [RCU FT-250](https://www.rcuniverse.com/forum/rc-jets/11679079-new-beast-has-arrived-frank-turbine-ft-250-a-print.html). Kolibri and Hawk: no data page found |
| Military drone engines (Williams WR24 190-240 lbf, Microturbo TRS 18) | | | | | not available to hobbyists; not run |
Gap: between 550 N (JetCat P550, 5 kg) and the P1000 there is only the AMT Nike (784 N, 8.8 kg bare) and PBS TJ80-90 (900 N, 12.5 kg); nothing at 1,000-1,100 N lighter than the P1000.

## Method and caveats (read before quoting)
- Thrust = n x generic-cycle thrust ratio to the P1000 (src/ssrc/engine.py, each cycle calibrated to its own static thrust, pr0 3.3-4.0 ASSUMED by class) applied to the P1000 Monte-Carlo draws (PR #82), x N(1, 0.04-0.06) extrapolation scatter for non-JetCat engines, x 0.99 per extra engine. The model's own stated uncertainty is +-15 % at Mach > 1 and small engines have no map: treat probabilities as relative ranks, not predictions.
- Mass: F.2 bill 27.52 kg + 1.12 x (engine change + install group change + fuel change); install group scales with engine count and diameter; ECU/pump allowance added where only bare mass is published (0.4-0.8 kg, ASSUMED). Fuel scales with published fuel flow per thrust; idle share (43 % of burn) scaled the same way (ASSUMED). Fuel tank volume is not rechecked: higher-SFC cases need more volume that the annulus does not have.
- Drag: P1000 CFD drag x body-width factor from equivalent cluster area (area rule, packing 0.82 for 2 engines, 0.74 for 5). The right-hand column removes it; twin and triple layouts then match the P1000 but still weigh the same or more, so the ranking does not change.
- Multi-engine layouts add inlets, ECUs, start sequencing, engine-out asymmetric thrust and a bigger tail cone; none of that is costed except the install-group scaling. JetCat's rated envelope is Mach 0.9 / 33,000 ft: Mach 1.1 is outside it for every JetCat part (vendor statement needed, not requested).
- Results file `out/survey.json`; the no-penalty sensitivity is `out/survey_nobody.json` (`NO_BODY_PENALTY=1`).
"""
open(f"{H}/ENGINE_SURVEY.md", "w").write(md); print(md[:1500])
