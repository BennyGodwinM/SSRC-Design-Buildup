# SSRC-1 Rev F.2 engine survey: can a different engine close 25 kg (55 lb)?
Branch claude/project-thread-j9q780, `engine_survey/` (calc `survey_calc.py`, report `build_report.py`, data `out/survey.json`). US customary with SI in parentheses.

## Answer
**No engine on the market closes 25 kg (55 lb) with margin and a dash probability above 80 %.** The only candidates that reach 80 % at Mach 1.1 and 13,100 ft (4 km) are heavier than the P1000 (PBS TJ150, 3 x TJ40 with reheat, P1000 with reheat), and every candidate that is lighter loses the dash. The closest dry-and-light case is 2 x PBS TJ40-G1: 55.3 lb (25.08 kg) MTOW but P(dash) about 1 %. The P1000 itself stays the best dry choice (62 lb / 27.5 kg, P(dash) 35 % at 4 km).
Why: engine thrust-to-weight is about the same across makers (90-130 N/kg bare). Small engines have worse fuel consumption (0.15-0.18 kg/N/h against 0.127), so the fuel needed grows faster than the engine mass shrinks, and a cluster of engines widens the fuselage (area-rule drag). Getting P(dash) = 80 % dry needs about 277 lbf (1233 N) installed-equivalent P1000 thrust; at the best thrust-to-weight seen (125 N/kg, PBS TJ40) that engine would still leave 57.9 lb (26.25 kg) MTOW. Only an engine at about 150 N/kg including accessories (no such unit exists) reaches 53.8 lb (24.41 kg).

![survey](figs/fig_survey.png)

## Ranking (sorted by MTOW; Mach 1.1 dash, P(T/D >= 1) from the same 400-sample Monte-Carlo as PR #82)
| Candidate | Static thrust lbf (N) | Engine mass incl. accessories | Fuel | MTOW | vs 25 kg | P(T/D>=1) M1.1 at 3 / 4 / 5 km | same, no body-width penalty (4 km) | Availability |
|---|---|---|---|---|---|---|---|---|
| JetCat P550-GH (single) | 124 (550) | 10.8 lb (4.90 kg) | 13.0 lb (5.92 kg) | 46.3 lb (21.02 kg) | -8.8 lb | 0 / 0 / 0 % | 0 % | hobby dealers |
| JetCat P550-GH (single) + dash reheat | 124 (550) | 10.8 lb (4.90 kg) | 13.9 lb (6.31 kg) | 49.7 lb (22.54 kg) | -5.4 lb | 0 / 0 / 0 % | 0 % | hobby dealers |
| 2 x PBS TJ40-G1 | 191 (850) | 17.2 lb (7.80 kg) | 13.3 lb (6.04 kg) | 55.3 lb (25.08 kg) | +0.2 lb | 0 / 1 / 0 % | 0 % | OEM/defence; quote |
| AMT Nike (single) | 176 (784) | 21.1 lb (9.57 kg) | 13.1 lb (5.96 kg) | 58.3 lb (26.43 kg) | +3.2 lb | 0 / 0 / 2 % | 0 % | AMT; quote |
| JetCat P1000-PRO (baseline) | 247 (1100) | 24.3 lb (11.00 kg) | 11.5 lb (5.20 kg) | 60.7 lb (27.52 kg) | +5.6 lb | 16 / 35 / 61 % | 35 % | hobby dealers; quote |
| 2 x JetCat P550-PRO-GH | 247 (1100) | 21.6 lb (9.80 kg) | 13.0 lb (5.92 kg) | 60.7 lb (27.54 kg) | +5.6 lb | 1 / 4 / 9 % | 39 % | hobby dealers |
| 2 x JetCat P500-PRO-GH | 221 (984) | 21.6 lb (9.80 kg) | 13.1 lb (5.96 kg) | 60.8 lb (27.59 kg) | +5.7 lb | 0 / 0 / 1 % | 8 % | hobby dealers |
| PBS TJ80-120 | 270 (1200) | 30.0 lb (13.60 kg) | 11.3 lb (5.14 kg) | 66.6 lb (30.22 kg) | +11.5 lb | 42 / 69 / 89 % | 71 % | OEM/defence; quote |
| 3 x PBS TJ40-G1 | 287 (1275) | 25.8 lb (11.70 kg) | 13.3 lb (6.04 kg) | 66.8 lb (30.29 kg) | +11.7 lb | 9 / 20 / 43 % | 83 % | OEM/defence; quote |
| JetCat P1000-PRO (baseline) + dash reheat | 247 (1100) | 24.3 lb (11.00 kg) | 13.2 lb (5.98 kg) | 67.3 lb (30.54 kg) | +12.2 lb | 94 / 100 / 100 % | 100 % | hobby dealers; quote |
| 2 x JetCat P550-PRO-GH + dash reheat | 247 (1100) | 21.6 lb (9.80 kg) | 14.8 lb (6.70 kg) | 68.1 lb (30.89 kg) | +13.0 lb | 59 / 77 / 93 % | 99 % | hobby dealers |
| 4 x JetCat P300-PRO-GH | 270 (1200) | 25.3 lb (11.48 kg) | 14.2 lb (6.45 kg) | 68.4 lb (31.01 kg) | +13.2 lb | 0 / 3 / 8 % | 66 % | hobby dealers |
| 3 x JetCat P400-PRO-GH-LN | 287 (1275) | 27.4 lb (12.42 kg) | 13.3 lb (6.04 kg) | 68.6 lb (31.12 kg) | +13.5 lb | 7 / 14 / 36 % | 84 % | hobby dealers |
| 5 x Swiwin SW220B | 243 (1080) | 23.1 lb (10.50 kg) | 16.6 lb (7.52 kg) | 69.2 lb (31.41 kg) | +14.1 lb | 0 / 1 / 0 % | 29 % | hobby, GBP 2,900 each |
| 3 x USMT-400 | 270 (1200) | 28.1 lb (12.75 kg) | 13.6 lb (6.17 kg) | 69.8 lb (31.66 kg) | +14.7 lb | 3 / 6 / 16 % | 59 % | new US maker 2026, no price/dates |
| 5 x KingTech K-260G4 | 287 (1275) | 28.7 lb (13.00 kg) | 16.2 lb (7.36 kg) | 75.3 lb (34.14 kg) | +20.1 lb | 1 / 6 / 20 % | 87 % | hobby, USD 3,730 each (back-order) |
| 3 x PBS TJ40-G1 + dash reheat | 287 (1275) | 25.8 lb (11.70 kg) | 15.3 lb (6.95 kg) | 76.2 lb (34.55 kg) | +21.0 lb | 88 / 97 / 100 % | 100 % | OEM/defence; quote |
| PBS TJ150 | 337 (1500) | 39.5 lb (17.90 kg) | 10.9 lb (4.93 kg) | 77.2 lb (35.02 kg) | +22.1 lb | 76 / 92 / 100 % | 99 % | OEM/defence; quote |
| 3 x JetCat P400-PRO-GH-LN + dash reheat | 287 (1275) | 27.4 lb (12.42 kg) | 15.3 lb (6.95 kg) | 78.0 lb (35.38 kg) | +22.9 lb | 84 / 95 / 99 % | 100 % | hobby dealers |
| PBS TJ100 | 264 (1175) | 40.6 lb (18.40 kg) | 11.4 lb (5.18 kg) | 79.0 lb (35.85 kg) | +23.9 lb | 8 / 18 / 35 % | 65 % | OEM/defence; quote |
| 2 x AMT Nike | 352 (1568) | 42.2 lb (19.14 kg) | 13.1 lb (5.96 kg) | 84.5 lb (38.31 kg) | +29.3 lb | 43 / 64 / 87 % | 100 % | AMT; quote |
| 2 x AMT Nike + dash reheat | 352 (1568) | 42.2 lb (19.14 kg) | 15.6 lb (7.07 kg) | 95.0 lb (43.08 kg) | +39.9 lb | 99 / 100 / 100 % | 100 % | AMT; quote |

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

## Addendum 2026-12-22: dash at 6-10 km, idle fuel scaled with core size (`ALT=1 SSRC_REV=F2 python3 engine_survey/survey_calc.py` -> out/survey_alt.json)
Drag at altitude = CFD drag at 4 km x main-chain drag ratio (F.2 params); fuel = 5.2 kg x (0.43 x total rated thrust/1100 N x 1.1 for non-P1000 + 0.57 x SFC/0.1265); no glide shutdown or tank resizing (baseline F.2 bill, so not comparable with Rev G's lever-stacked MTOW). P(T/D>=1) at M1.1 for 6/7/8/9/10 km:
P1000 88/97/100/100/100 % at 27.5 kg; 2xP550 19/42/69/84/92 % at 27.5 kg (fuel 5.83); 2xTJ40 5/11/28/51/67 % at 24.3 kg; 3xTJ40 69/87/97/99/100 % at 30.6 kg; 4xP300 22/48/74/87/95 % at 30.9 kg; AMT Nike 7/13/32/49/62 % at 25.5 kg; 5xSW220B 3/14/32/47/65 %; P1000+reheat 100 %. Dry thrust for 80 % at 8 km: 965 N P1000-equivalent. Corrected idle scaling helps the small cores (2xTJ40 fuel 5.34 kg, was 6.04) but not enough: the lightest cases lose the dash even at 9-10 km.
