"""Rev G report v2 -> REPORT_REVG.md / SSRC1_RevG_Engine_Ranking.html.  python3 customengine/build_report_revg.py"""
import json, os, base64, datetime, markdown
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, "out", "revg_study.json"))); LB = 2.20462
C = {c["id"]: c for c in D["cands"]}
def pc(x): return f"{x*100:.0f}"
def row(i, label=None, cost=""):
    c = C[i]; p = c["p"]; j = c["p25"]*p["1.1_9000"]
    return f"| {i} | {label or c['name']} | {c['mtow']*LB:.1f} ({c['mtow']:.2f}) | {c['mtow_p'][2]:.2f} | {pc(c['p25'])} % | {pc(p['1.1_7000'])} / {pc(p['1.1_8000'])} / {pc(p['1.1_9000'])} / {pc(p['1.1_10000'])} | {pc(p['1.02_9000'])} | {pc(j)} % | {cost} |"
cs = D["cost"]
def cst(k): v = cs[k]; return f"${v['usd'][1]/1e3:.0f}k, {v['months'][1]:.0f} mo (P90 {v['months'][2]:.0f})"
tab = "\n".join([row("G0", cost="none"), row("G1", cost="$22k, 4 mo"), row("G2", "P1000 + 4 % uprate (margin item)", cst("P550 + dash reheat + 2-4 % rating").replace("$93k", "$37k")), row("G3", cost="quote"), row("G3r1550", cost=cst("Nike or 2xTJ40 + 1400 K reheat")),
                 row("G4", cost="quote"), row("G4b", cost="own controller"), row("G4d", cost="own controller"), row("G4r1300", cost=cst("Nike or 2xTJ40 + 1400 K reheat")), row("G4r1400", cost=cst("Nike or 2xTJ40 + 1400 K reheat")), row("G5", cost="COTS"),
                 row("G6_2000_0", cost=cst("P550 + dash reheat (no rating)")), row("G6_2000_2", cost=cst("P550 + dash reheat + 2-4 % rating")), row("G6_2000_4", cost=cst("P550 + dash reheat + 2-4 % rating")), row("G6x", cost="needs fuselage redesign"),
                 row("C80r", cost=cst("Custom 0.85 core + rating")), row("C85r", cost=cst("Custom 0.85 core + rating")), row("C62h", cost=cst("Custom 0.85 core + rating"))])
ops = "\n".join(f"| {o['cond'].replace('_', ' km ').replace('1.1 km', 'M1.1,').replace('0.9 km', 'M0.9,').replace('1.02 km', 'M1.02,')} m | {o['p3_kPa']:.0f} | {o['T4_over_Tt2']:.2f} | {o['n']:.3f} | {o['Nc']:.3f} | {o['RNI']:.2f} | {o['egt_limited']*100:.0f} % | {o['loading_vs_SL_static']:.2f} | {o['loading_vs_vendor_envelope']:.2f} |" for o in D["ops"])
lap = "\n".join(f"| {l['h']//1000} km | {l['deck']:.3f} | {l['deck_re']:.3f} | {l['generic']:.3f} | {l['rho07']:.3f} | {l['drag_chain']:.3f} | {l['RNI']:.2f} |" for l in D["lapse"])
tor = "\n".join(f"| {t['name']} | {t['m_lo']*LB:+.2f} / {t['m_hi']*LB:+.2f} | {t['p_lo']*100:+.0f} / {t['p_hi']*100:+.0f} |" for t in D["tornado"])
costrows = "\n".join(f"| {k} | {v['hours'][1]:,.0f} | ${v['usd'][1]/1e3:,.0f}k (${v['usd'][0]/1e3:,.0f}-{v['usd'][2]/1e3:,.0f}k) | {v['months'][1]:.0f} ({v['months'][0]:.0f}-{v['months'][2]:.0f}) |" for k, v in cs.items())
b = C["G6_2000_4"]; t = C["G4r1400"]; ex = C["G6x"]
MD = f"""---
status: DRAFT REV B
date: {datetime.date.today().isoformat()}
---
# SSRC-1 engine ranking for the Rev G high-altitude dash (v2)

`SECTION 0  SUMMARY`

Basis: Rev G (PR #91): dash at 7-10 km, engine-off glide, 4.1 kg tank class, baseline MTOW distribution P50 25.78 kg with every lever (P(<= 25 kg) 8 %). I swapped only the engine group, tank and thrust. All numbers use the 400-draw engine prior of PR #82, Rev F.2 chain drag from PR #91, and the 1.12 mass spiral.

**Result.** The dash stops being the problem at altitude; mass is. Three routes get under 25 kg with a dash probability above 80 % at 9 km:

1. **COTS JetCat P550 + 2000 K dash-only reheat + 4 % rpm dash rating: {b['mtow']*LB:.1f} lb ({b['mtow']:.2f} kg), 100 % of mass draws under 25 kg, dash {pc(b['p']['1.1_8000'])} / {pc(b['p']['1.1_9000'])} / {pc(b['p']['1.1_10000'])} % at 8 / 9 / 10 km.** 4.5 kg under the cap. The weak point is the rating: without it dash is {pc(C['G6_2000_0']['p']['1.1_9000'])} % at 9 km, with 2 % it is {pc(C['G6_2000_2']['p']['1.1_9000'])} %. Needs our own controller and EGT limit +55 K for the dash. {cst('P550 + dash reheat + 2-4 % rating')}.
2. **Twin PBS TJ40-G1 + 1400 K reheat: {t['mtow']:.2f} kg nominal, {pc(t['p25'])} % under 25 kg, dash {pc(t['p']['1.1_8000'])} / {pc(t['p']['1.1_9000'])} / {pc(t['p']['1.1_10000'])} %.** No rating needed, but PBS publishes M0.8 / 9,000 m, start only below 4,500 m and M0.35, and no price or private-sale terms. {cst('Nike or 2xTJ40 + 1400 K reheat')} plus engine price (unknown).
3. **Custom 0.85-scale core + 4 % rating: {C['C85r']['mtow']:.2f} kg, dash {pc(C['C85r']['p']['1.1_9000'])} % at 9 km** but {cst('Custom 0.85 core + rating')}: only if nothing COTS survives.

The lightened P1000 does not close: stock Rev G P1000 is {C['G0']['mtow']:.2f} kg with {pc(C['G0']['p25'])} % under the cap; every gram I could justify for a lite P1000 is 0.2 kg (range 0-0.5) beyond the Rev G levers (the start motor stays, because in-flight relight needs it), giving {C['G1']['mtow']:.2f} kg. The P1000 uprate is a margin item only (dash already {pc(C['G0']['p']['1.1_9000'])} %).

**Corrections to round 1.** (a) My round-1 model used a Reynolds-index thrust loss only through the deck calibration; here I add it explicitly (it costs 7 % thrust at 8 km, 11-15 % at 9-10 km on the P1000 deck; sampled between none and full). (b) The PR #74 survey formula credits a slimmer fuselage with 8 % less drag for a smaller engine; I removed that credit, which is why single P550 and Nike numbers are lower than a first pass. With the credit (needs a fuselage redesign) the P550 route reaches {pc(ex['p']['1.1_9000'])} % at only 2 % rating.

![map](figs/figR1_map.png)

`SECTION 1  RESULTS`

## 1. Ranking table

`TBL 1.1  Rev G, mass in lb (kg), P80 in kg; dash probability at Mach 1.1, 7 / 8 / 9 / 10 km; joint = P(mass <= 25 kg) x P(dash 9 km)`

| Id | Concept | MTOW | P80 kg | P(<=25 kg) | P(dash) 7 / 8 / 9 / 10 km | M1.02 9 km | Joint | Cost, time (P50) |
|---|---|---|---|---|---|---|---|---|
{tab}

Why the single P550 with reheat beats the twin TJ40: both give about 850 N of dry-equivalent thrust, but the P550 route needs one engine (installation 0.92 kg against 1.5 kg), one ECU and one fuel system, and a 2000 K reheat gives x1.55 against x1.3 at 1400 K. Same reheat on the twin pushes it over the cap ({C['G4r2000']['mtow']:.2f} kg).

## 2. Twin TJ40 specifics (requested)

| Item | Finding | Source / status |
|---|---|---|
| Thrust, mass | 395-425 N, 3.40 kg (G1) / 3.80 kg (G2) bare, 147 mm diameter, 304 / 373 mm long, SFC 0.147 kg/N/h, TBO 50 h | PBS brochure 24-01 |
| Envelope | **Max 9,000 m and Mach 0.8**, ambient -50/+50 C; start to 4,500 m and Mach 0.35; ground or in-flight restart; start under 7 s | PBS brochure 24-01. Mach 1.1 at 9 km is outside the published envelope in Mach; 10 km is outside in altitude |
| Relight | In-flight restart is a published feature, but only below 4,500 m and Mach 0.35 (about 220 kt true): the glide must be slower and lower than for a JetCat (6,000 m, 150 m/s) | PBS; JetCat P1000 datasheet |
| Availability, price | PBS pages and brochure give no price, order terms or export statement; the survey classes it OEM/defence quote. Whether a private US buyer can buy two is **unknown**, and I did not contact PBS | Published information only |
| Installation | Two 147 mm engines side by side: bifurcated nose inlet, two tail pipes, twin nozzles or a shared reheat. Body-width drag from the survey formula is +0 to 1.5 % at this size (fuselage radius 0.162 m already clears the pair); I applied no credit and no penalty | engine_survey method |
| Engine-out | Lateral offset about 0.08 m: at 9 km a failed engine leaves a yaw moment of about 0.08 m x 230 N = 18 N m, and the surviving engine cannot dash (T/D about 0.5). Needs yaw authority from the tip fins or elevons (SAS thread PR #38; not re-run) and a dash abort rule | Estimate, ASSUMED geometry |
| Mass | G1 pair 6.8 kg + 1.0 kg ECUs/pumps; the G2 with starter-generator is 0.8 kg heavier | PBS; ASSUMED accessories |

## 3. High-altitude operability (the engine, then the combustor)

`TBL 3.1  P1000 deck, median draw, full power; vendor-rated condition M0.9 at 10,000 m for reference`

| Condition | p3, kPa | T4 / Tt2 | rpm fraction | Corrected speed | Reynolds index | EGT-limited | Combustor loading vs sea-level static | vs vendor-rated M0.9, 10 km |
|---|---|---|---|---|---|---|---|---|
{ops}

Reading: sea-level static has p3 399 kPa and T4/Tt2 4.51. At M1.1 and 9 km the engine runs at T4/Tt2 4.50 (the same working line as sea-level static), compressor discharge pressure 246 kPa (30 % above the vendor-rated M0.9, 10 km point at 189 kPa), and a combustor loading parameter 24 % below that vendor-rated point (Lefebvre form m / (p3^1.75 exp(T3/300)); lower is more stable). So combustor stability at M1.1, 8-10 km is inside what the vendor already rates, because ram pressure at M1.1 exceeds that at M0.9. The corrected speed reaches 1.00-1.02 (surge margin is not in the deck: the T4/Tt2 match above is the argument, not a measurement). The Reynolds index falls to 0.54-0.69, which is lower than sea level by 30-45 %: efficiencies drop, and the engine becomes EGT-limited in more than half the draws. The reheat flameholder sits at about 0.85 bar static (pt5 is 3.3 times ambient at M1.1 at any altitude) and 1,130 K, so flame holding is not pressure-starved; its combustion efficiency at altitude is not validated.

**Relight.** Engine-off glide needs a restart. JetCat P1000: start to 6,000 m and 150 m/s (datasheet V1.2); P550: no limit stated; TJ40: 4,500 m and 0.35 Mach. The glide must descend through those limits and slow to about 290 kt true (JetCat) or about 220 kt true at 4,500 m (TJ40, Mach 0.35) before the relight. Fuel and oil: Jet A at -44 C ambient at 9 km: ram heating holds the skin near +4 C at M1.1, but the glide at M0.5-0.8 cools it; the tank is a large thermal mass for a 30-minute flight (not modelled).

## 4. Independent lapse check

`TBL 4.1  Thrust at Mach 1.1 relative to 4 km, three methods; drag from the Rev F.2 chain`

| Altitude | PR #82 deck | Deck + Reynolds index | Generic cycle (src/ssrc/engine.py) | Density^0.7 | Drag chain | Reynolds index |
|---|---|---|---|---|---|---|
{lap}

The generic cycle, which shares no calibration with the deck, sits between the deck without and with the Reynolds correction (within 3-6 % of the deck at 8-10 km); density^0.7 agrees with the deck to 2-3 %. Drag follows the static pressure ratio to 0.2 %. So the margin that makes altitude work (drag falls 50 % from 4 to 9 km, thrust 31-38 %) is robust to the lapse model; the Reynolds correction moves the best route's dash probability by +11 / -30 points between none and full (Table 5.1).

![lapse](figs/figR2_lapse.png)

## 5. Sensitivity, cost and schedule for the best route

`TBL 5.1  P550 + 2000 K reheat + 4 % rating: change in MTOW (lb) and dash probability at 9 km (points)`

| Factor (low / high) | MTOW, lb | P(dash 9 km), points |
|---|---|---|
{tor}

![tornado](figs/figR3_tornado.png)

![p550](figs/figR4_p550.png)

`TBL 5.2  Programme cost and time, team of 3 x 20 h/week x 75 % productive, 5,000 draws`

| Programme | Person-hours P50 | Cost P50 (P10-P90) | Months P50 (P10-P90) |
|---|---|---|---|
{costrows}

Task sizes are ASSUMED triangular ranges; engine and hardware prices are placeholders because no vendor was asked. The P550 route includes a high-altitude test preparation task (250-900 h) for a ram-air rig at 0.62 bar, 277 K inlet.

## 6. Recommendation and open items

**Recommend route 1 for the engine decision** (P550 + dash reheat + rating) with route 2 as the hedge if the rating controller proves unwelcome and TJ40 can be bought; both are far cheaper than a custom core and both land 0.6-4.5 kg under the cap. The single biggest uncertainty is the reheat thrust gain (x0.7 costs 41 points of dash) followed by the drag at 9 km (+10 % costs 34 points), so the first tests are a P550 plus reheat on the plenum rig and a drag check of the aft body with the new nozzle ratio.

Does not close or is unverified: (1) the reheat gain is -8 % (J85) to -25 % (TJ-90) against the model, and at altitude the combustion efficiency of a 0.85 bar, 1,130 K flameholder is unvalidated; (2) the 4 % rating needs +55 K EGT and 4 % rpm on a COTS engine whose ECU is locked; (3) P550 high-altitude envelope is not stated by JetCat (P1000: M0.9, 10,000 m); (4) six-DOF takeoff and climb were not re-run: an energy-height estimate gives P550 at 21 kg a 62-68 s climb to 8-9 km burning 1.1-1.2 kg (P1000 at 25.5 kg: 23-25 s, 0.9-1.0 kg), included in the fuel model only through the SFC ratio; (5) twin TJ40 purchase is unverified and engine-out yaw authority has not been checked; (6) fuel volume is no longer limiting with the smaller engine (annulus about 50 L per metre against 6 L needed); (7) a slimmer fuselage around a P550 is an unmodelled upside (-8 % drag gives {pc(ex['p']['1.1_9000'])} % dash at only 2 % rating).

## 7. Sources
PBS brochure 24-01 (TJ40 envelope); JetCat P1000 datasheet V1.2 and P550 datasheet V1.1 (via docs/research); PR #82 deck and reheat model; PR #91 drag, mass baseline and fuel model; Garrett, Wikipedia J85 and Water injection (round 1); this folder's out/revg_study.json.
"""
open(os.path.join(HERE, "REPORT_REVG.md"), "w").write(MD)
CSS = open(os.path.join(HERE, "SSRC1_Custom_Propulsion_Study.html")).read().split("<style>")[1].split("</style>")[0]
body = markdown.markdown(MD.split("---\n", 2)[2], extensions=["tables"])
for f in os.listdir(os.path.join(HERE, "figs")):
    if f.endswith(".png"): body = body.replace(f'src="figs/{f}"', 'src="data:image/png;base64,' + base64.b64encode(open(os.path.join(HERE, "figs", f), "rb").read()).decode() + '"')
open(os.path.join(HERE, "SSRC1_RevG_Engine_Ranking.html"), "w").write(f"<!doctype html><html><head><meta charset='utf-8'><title>SSRC-1 Rev G engine ranking</title><link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap' rel='stylesheet'><style>{CSS}</style></head><body>{body}<footer><b>Benny</b> &nbsp; <code>{datetime.date.today().isoformat()}</code> &nbsp; <code>DRAFT REV B</code></footer></body></html>")
print("ok", len(MD))
