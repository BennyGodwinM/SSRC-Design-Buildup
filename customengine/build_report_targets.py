import json, os, base64, datetime, markdown
HERE = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(os.path.join(HERE, "out", "p550c.json"))); LB = 2.20462; pc = lambda x: f"{x*100:.0f}"
rows = []
for r in C["rows"]:
    rows.append(f"| {int(r['ob']*100)} % | {r['T']} K | M{r['M']:.2f} | {r['td']:.0f} s{'' if r['reach'] else ' (cap)'} | {r['mtow']*LB:.1f} ({r['mtow']:.2f}) | {r['p90']:.2f} | {pc(r['p25'])} % | {pc(r['p8000'])} / {pc(r['p9000'])} / {pc(r['p10000'])} | {pc(r['j8000'])} / {pc(r['j9000'])} / {pc(r['j10000'])} |")
tab = "\n".join(rows); m = C["meas"]; s = m["sig"]
best = max(C["rows"], key=lambda r: max(r["j8000"], r["j9000"], r["j10000"])); b5 = [r for r in C["rows"] if r["ob"] == 0.06 and r["T"] == 2000 and abs(r["M"]-1.05) < 1e-6][0]
MD = f"""---
status: DRAFT REV A
date: {datetime.date.today().isoformat()}
---
# SSRC-1 P550 reheat: dash target Mach, rating and measurement margin

`SECTION 1  RESULT`

**Highest joint probability: P550 + 2000 K reheat + 6 % rating, target M1.03 ({pc(best['j10000'])} % at 10 km, {pc(best['j9000'])} % at 9 km).** That target has only 0.03 above Mach 1.0, which is not prudent against the measurement error below. The recommended target is **M1.05 with the same hardware: joint {pc(b5['j8000'])} / {pc(b5['j9000'])} / {pc(b5['j10000'])} % at 8 / 9 / 10 km, MTOW {b5['mtow']:.2f} kg P50, P90 {b5['p90']:.2f} kg, P(<= 25 kg) {pc(b5['p25'])} %, reheat budget {b5['td']:.0f} s.** Going to M1.1 costs about 35 points of joint probability (the reheat fuel budget grows from {b5['td']:.0f} s to 59 s, which pushes MTOW up 0.8 kg). Without the 6 % rating the best joint is about 66 % (4 %, M1.03, 9-10 km) and 48 % (no rating); the 45 s budget I used there is a cap because the pessimistic case never reaches the target.

`SECTION 2  TABLE`

Same engine and mass model as the preliminary design (bottom-up module, 0.30 kg relight, 0.25 kg own controller when a rating is used). Reheat budget = time to the target Mach in the pessimistic case (thrust x0.93, reheat gain x0.85, drag +10 %, 22.5 kg, level at 9 km, reheat lit at M0.80) + 5 s hold + 3 s margin. Where the pessimistic case never reaches the target (0 and 4 % ratings) I capped the budget at 45 s. Dash probability = P(T/D >= 1) at the target Mach; thrust and reheat gain interpolated between the M1.02 and M1.10 engine points; drag interpolated between the PR #91 table points. Joint = P(<= 25 kg) x dash.

| Rating | Reheat | Target | Reheat fuel budget | MTOW lb (kg) P50 | P90 kg | P(<= 25 kg) | P(dash) 8 / 9 / 10 km | Joint 8 / 9 / 10 km |
|---|---|---|---|---|---|---|---|---|
{tab}

*TBL 2.1 Interpolation check: the interpolation function reproduces the composer at M1.10 and M1.02 within 0.5 points.*

`SECTION 3  MEASUREMENT MARGIN`

Rule text (docs/research/references-report.md, from the Boom prize page): "true Mach of at least 1.0 for **5 continuous seconds**"; "Mach must be shown above 1.0 net of measurement uncertainty, using calibrated pitot-static data or GNSS with atmospheric data"; the same note says a separate M&V protocol "reportedly" requires a nominal indicated Mach of at least **1.02**, **not retrieved, unverified**. Two reciprocal flights on one day are required.

Error budget, 1-sigma in Mach, all ASSUMED (no calibration data for the airframe exists):

| Source | sigma (Mach) | Basis |
|---|---|---|
| Pitot-static (static-port position error through the transonic range, calibration) | {s['pitot_static']:.3f} | assumed 1.5 % of Mach; to be cut by flight calibration against GNSS in low-wind passes |
| Air temperature for the speed of sound (3 K at 9 km) | {s['air_temperature']:.3f} | a = sqrt(gamma R T) |
| Wind aloft, single run, GNSS ground speed minus wind (8 m/s) | {s['wind_single_run']:.3f} | 8 m/s is an assumed forecast error |
| Wind, mean of two reciprocal runs (2 m/s residual) | {s['wind_reciprocal_mean']:.3f} | first-order wind cancels in the mean of opposite headings |
| GNSS ground speed | {s['gnss_speed']:.3f} | 0.5 m/s |

Combined: pitot-static run {m['rss_pitot_run']:.3f}; GNSS single run {m['rss_gnss_single']:.3f}; GNSS mean of the reciprocal runs {m['rss_gnss_recip']:.3f}. At 2 sigma the margin above 1.0 is therefore about 0.033 (pitot), 0.021 (GNSS reciprocal mean) or 0.061 (GNSS single run). **A target of M1.05 clears the 2-sigma margin of every method; M1.03 clears only the reciprocal-mean and pitot methods and leaves 1.8 sigma on the pitot run; and a 5 s hold needs the whole window above the margin, so the engine must produce the target Mach for 5 s, not 1 s.** Prudent margin: 0.05 (target M1.05); 0.02-0.03 only if the indicated Mach is cross-checked against GNSS with measured winds.

`SECTION 4  WHAT TO DO`

Take M1.05 as the dash target, run reheat at 2000 K from M0.80 with a 30 s budget, and a 6 % rating. If the 6 % rating is refused or fails its test, M1.05 falls to about {pc([r for r in C['rows'] if r['ob']==0.04 and r['T']==2000 and abs(r['M']-1.05)<1e-6][0]['j9000'])} % joint at 9 km with a 4 % rating, so there is no fallback in this engine class. The thrust margin and the measurement margin trade directly: calibrating the pitot-static system on a low-speed GNSS pass program is the cheapest way to move the target from M1.05 toward M1.03 (about +3 points joint).
"""
open(os.path.join(HERE, "REPORT_P550_TARGETS.md"), "w").write(MD)
head = open(os.path.join(HERE, "SSRC1_RevG_Engine_Ranking.html")).read().split("<body>")[0].replace("SSRC-1 Rev G engine ranking", "SSRC-1 P550 dash target and margin")
open(os.path.join(HERE, "SSRC1_P550_Dash_Targets.html"), "w").write(head+"<body>"+markdown.markdown(MD.split("---\n", 2)[2], extensions=["tables"])+"</body></html>")
print("ok")
