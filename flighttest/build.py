"""Build flight-test / compliance deliverables from data.py.
Run from repo root: python3 -m flighttest.build   (needs numpy openpyxl matplotlib markdown)
Outputs in flighttest/out/: plan.html, Rev_E_Flight_Test_Compliance.xlsx; chapter*.json, figures in flighttest/figs/.
"""
import json, math, os, html
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from . import data as D

HERE = os.path.dirname(__file__); OUT = os.path.join(HERE, "out"); FIG = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True); os.makedirs(FIG, exist_ok=True)
REPO = os.path.dirname(HERE)
P = json.load(open(os.path.join(REPO, "params/ssrc1_revE.json")))
PERF = json.load(open(os.path.join(REPO, "analysis/revE_perf.json")))
MC = json.load(open(os.path.join(REPO, "analysis/revE_mc.json")))
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
TXT, MUT, BOR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": BOR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": BOR, "grid.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False})
FT, PSF, LB, KT = 3.28084, 47.8803, 2.20462, 1.94384

def isa(h):
    T = 288.15 - 0.0065 * h; p = 101325 * (T / 288.15) ** 5.25588
    return T, p, math.sqrt(1.4 * 287.053 * T), p / (287.053 * T)

# ---------- sonic boom estimate (Whitham, Sears-Haack body) ----------
def boom(M, h, L=2.8, R=0.11, refl=1.9):
    Amax = math.pi * R * R; xs = np.linspace(0, L, 4001); dx = xs[1] - xs[0]
    A = Amax * np.clip(1 - (2 * xs / L - 1) ** 2, 0, None) ** 1.5
    app = np.gradient(np.gradient(A, dx), dx)
    def F(y):
        s = np.linspace(0, math.sqrt(y), 2000); return np.trapezoid(np.interp(y - s * s, xs, app) * 2, s) / (2 * math.pi)
    Fm = max(F(y) for y in np.linspace(0.05, L - 0.05, 120))
    T, p, a, rho = isa(h); b = math.sqrt(M * M - 1)
    return 1.4 * M * M / math.sqrt(2 * b * h) * p * Fm * refl  # Pa at ground, nadir
BOOM = {(M, h): boom(M, h) for M in (1.02, 1.1) for h in (3000, 4000, 5000)}

# ---------- range box ----------
def range_box(h=4000, M_lo=0.8, M_hi=1.02, a_lo=2.0, a_hi=3.0, dash_s=10, M_dash=1.1, n_turn=3.0, M_turn=0.9):
    T, p, a, rho = isa(h); dV = (M_hi - M_lo) * a; Vm = 0.5 * (M_hi + M_lo) * a
    out = {}
    for lab, ac in (("optimistic", a_hi), ("conservative", a_lo)):
        t = dV / ac; out[lab] = dict(t_accel=t, d_accel_km=Vm * t / 1e3)
    d_dash = dash_s * M_dash * a / 1e3
    r_turn = (M_turn * a) ** 2 / (9.80665 * math.sqrt(n_turn ** 2 - 1)) / 1e3
    return out, d_dash, r_turn, a
RB, D_DASH, R_TURN, A4 = range_box()

# ---------- derived numbers used in text ----------
mass = 24.60; cap = 24.9
V_land = math.sqrt(2 * mass * 9.80665 / (1.225 * P["wing"]["area"] * 0.9))  # full fuel, CLmax 0.9 assumed
pboth = {h: MC[str(h)]["P_boom"] ** 2 for h in (3000, 4000, 5000)}
def row(h, M):
    return [r for r in PERF["rows"] if r["h"] == h and abs(r["M"] - M) < 1e-6][0]
td = {h: row(h, 1.1)["TD_cfd"] for h in (3000, 4000, 5000)}

# ---------- figures ----------
def fig_ladder():
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    mach = [0.25, 0.5, 0.7, 0.8, 0.88, 0.95, 1.0, 1.02, 1.08, 1.1]
    cnt = np.cumsum([int(l[3].split()[0]) for l in D.LADDER])
    ax.step(range(1, 11), mach, where="mid", color=BL, lw=2.2)
    ax.fill_between(range(1, 11), mach, step="mid", color=BL, alpha=.18)
    ax.axhline(1.0, color=CO, lw=1); ax.text(1.0, 1.015, "M1.0", color=CO, fontsize=8)
    ax.axhline(1.02, color=AM, lw=1, ls="--"); ax.text(5.1, 1.035, "M1.02 (indicated, Boom protocol)", color=AM, fontsize=8)
    for i, (m, c) in enumerate(zip(mach, cnt), 1): ax.text(i, m + .03, f"F{i}", ha="center", fontsize=8, color=TXT)
    ax.set_xticks(range(1, 11)); ax.set_xticklabels([f"{c}" for c in cnt]); ax.set_xlabel("cumulative flights (planned)"); ax.set_ylabel("target Mach"); ax.set_ylim(0, 1.25)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ladder.png"), dpi=170); plt.close(fig)

def fig_risk():
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    for l in range(1, 6):
        for c in range(1, 6):
            s = l * c; col = "#E7F3EE" if s <= 6 else ("#FBF0DA" if s <= 12 else "#F8DDD7")
            ax.add_patch(plt.Rectangle((c - .5, l - .5), 1, 1, color=col, ec="white"))
    cells = {}
    for r in D.RISKS: cells.setdefault((r[4], r[3]), []).append(r[0][1:])
    for (c, l), ids in cells.items(): ax.text(c, l, "\n".join([" ".join(ids[i:i + 3]) for i in range(0, len(ids), 3)]), ha="center", va="center", fontsize=7, color=TXT)
    ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5); ax.set_xlabel("consequence (1 low - 5 loss of aircraft or prize)"); ax.set_ylabel("likelihood (1 - 5)"); ax.grid(False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "risk_matrix.png"), dpi=170); plt.close(fig)

def fig_boom():
    fig, ax = plt.subplots(figsize=(6.2, 3.2)); hs = np.linspace(2500, 6000, 15)
    for M, col in ((1.1, BL), (1.02, AM)): ax.plot(hs * FT / 1e3, [boom(M, h) / PSF for h in hs], color=col, lw=2.2, label=f"M{M}")
    ax.axhline(0.11, color=CO, lw=1.2); ax.text(8.5, .13, "0.11 psf (FAA NPRM interim limit [R6])", color=CO, fontsize=8)
    ax.set_xlabel("height above ground [kft]"); ax.set_ylabel("nadir overpressure [psf]"); ax.legend(frameon=False); ax.set_yscale("log")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "boom.png"), dpi=170); plt.close(fig)
fig_ladder(); fig_risk(); fig_boom()

# ---------- risk scoring ----------
def band(s): return "HIGH" if s >= 15 else ("MED" if s >= 8 else "LOW")
RISK = [(r[0], r[1], r[2], r[3], r[4], r[3] * r[4], band(r[3] * r[4]), r[5], r[6], r[7]) for r in D.RISKS]
FM = []
for r in D.FMEA:
    s, o, d = int(r[5]), int(r[6]), int(r[7]); FM.append(r + (s * o * d,))
FM.sort(key=lambda r: -r[-1])

fmt = lambda x, n=1: f"{x:,.{n}f}"
boom_tbl = [[f"M{M}", f"{h * FT:,.0f} ({h / 1e3:.0f} km)", f"{BOOM[(M, h)] / PSF:.2f} ({BOOM[(M, h)]:.0f} Pa)", f"{BOOM[(M, h)] / PSF / 0.11:.0f} x"] for M in (1.1, 1.02) for h in (3000, 4000, 5000)]
box_len_lo = RB["optimistic"]["d_accel_km"] + D_DASH + 2.0
box_len_hi = RB["conservative"]["d_accel_km"] + D_DASH + 2.0
range_txt = (f"At M0.8 to 1.02 and {4 * FT:.1f} kft the speed of sound is {A4:.0f} m/s ({A4 * 3.28084:.0f} ft/s). Accelerating at 2 to 3 m/s^2 (assumed; "
 f"model excess acceleration at M1.02 is 4 to 6 m/s^2 but falls near M1.0) takes {RB['conservative']['t_accel']:.0f} to {RB['optimistic']['t_accel']:.0f} s and "
 f"{RB['optimistic']['d_accel_km']:.1f} to {RB['conservative']['d_accel_km']:.1f} km ({RB['optimistic']['d_accel_km'] * .6214:.1f} to {RB['conservative']['d_accel_km'] * .6214:.1f} mi). A 10 s dash at M1.1 covers {D_DASH:.1f} km. "
 f"With 2 km to slow down, one straight run is {box_len_lo:.0f} to {box_len_hi:.0f} km. A 3 g turn at M0.9 has radius {R_TURN:.1f} km, so the box is about "
 f"{box_len_hi + 2 * R_TURN:.0f} x {2 * R_TURN + 2:.0f} km ({(box_len_hi + 2 * R_TURN) * .6214:.0f} x {(2 * R_TURN + 2) * .6214:.0f} mi) before safety buffers [derived].")
SUMMARY = [
 f"Rev E has 0.30 kg ({0.30 * LB:.2f} lb, 1.2 %) of mass margin and a single-flight prize probability of {MC['3000']['P_boom']:.0%} / {MC['4000']['P_boom']:.0%} / {MC['5000']['P_boom']:.0%} at 3 / 4 / 5 km. Both flights, if independent: {pboth[3000]:.0%} / {pboth[4000]:.0%} / {pboth[5000]:.0%} [derived from R10].",
 "Biggest compliance gap: no authorization path is yet known for supersonic flight at 13,000 to 16,000 ft AGL. 14 CFR 91.817 bans civil supersonic flight; the SFA under 91.818 has only been issued to aircraft companies; recreational (44809) and Part 107 limits (400 ft, VLOS) do not fit.",
 f"Estimated nadir boom is {BOOM[(1.1, 5000)] / PSF:.1f} to {BOOM[(1.1, 3000)] / PSF:.1f} psf at M1.1, roughly 10 to 20 times the FAA NPRM's 0.11 psf overland limit, so a controlled range is needed [derived, order of magnitude].",
 f"Flight test is a 10-step envelope ladder (about 23 flights) that holds CG forward until the measured neutral point and SAS margins are known. Required first: thrust rig (EGT 842 C model vs 750 C limit), GVT, HIL fault injection, link and termination test.",
 "Decisions for Benny: (1) hosting range and legal path; (2) wheeled gear vs cradle (+1.25 kg); (3) when to register with Boom; this thread did not contact Boom.",
]

# ---------- HTML ----------
CSS = """:root{--bg:#fff;--s:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:40px 28px 60px}h1,h2{font-family:'IBM Plex Serif',Georgia,serif;font-weight:500}h1{font-size:30px;margin:6px 0 4px}h2{font-size:22px;margin:42px 0 6px;border-top:1px solid var(--bd);padding-top:22px}h3{font-size:15px;font-weight:600;margin:20px 0 6px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}.mono{font-family:'IBM Plex Mono',ui-monospace,monospace}
.pill{display:inline-block;border:1px solid var(--bd);border-radius:99px;padding:1px 9px;font:11px 'IBM Plex Mono',monospace;color:var(--mu)}
.brand{font:700 20px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em}.rule{width:48px;height:1.5px;background:var(--bf);margin:6px 0 14px}
table{border-collapse:collapse;width:100%;margin:8px 0 4px;font-size:12.5px}th{font:600 11px 'IBM Plex Mono',monospace;letter-spacing:.05em;text-transform:uppercase;text-align:left;color:var(--mu);border-bottom:1px solid var(--tx);padding:5px 6px}td{border-bottom:1px solid var(--bd);padding:5px 6px;vertical-align:top}
.cap{font:11px 'IBM Plex Mono',monospace;color:var(--mu);margin:2px 0 14px}.note{color:var(--mu);font-size:12px}.hi{color:var(--am);font-weight:600}
.s-MET,.s-LOW{color:#139C84}.s-AT{color:var(--am)}.s-OPEN,.s-MED{color:var(--bl)}.s-GAP,.s-HIGH{color:#D8492F}.s-MET,.s-AT,.s-OPEN,.s-GAP,.s-HIGH,.s-MED,.s-LOW{font-weight:600}
img{max-width:100%}footer{margin-top:48px;border-top:1px solid var(--bd);padding-top:12px;display:flex;gap:12px;align-items:baseline}li{margin:3px 0}"""
def tbl(head, rows, cls=None):
    h = "<tr>" + "".join(f"<th>{html.escape(x)}</th>" for x in head) + "</tr>"
    b = ""
    for r in rows:
        b += "<tr>" + "".join(f"<td{(' class=s-' + str(c).split()[0] ) if (cls is not None and i == cls and str(c).split()[0] in ('MET','AT','OPEN','GAP','HIGH','MED','LOW')) else ''}>{html.escape(str(c))}</td>" for i, c in enumerate(r)) + "</tr>"
    return f"<table>{h}{b}</table>"
def b64(path):
    import base64; return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()
def src_list(keys): return " ".join(f"[{k}]" for k in keys)
sec = []
sec.append(("Summary", "<ul>" + "".join(f"<li>{html.escape(s)}</li>" for s in SUMMARY) + "</ul>"))
sec.append(("1 Boom compliance matrix", f"<p class=note>Status: MET = satisfied by design; AT RISK = design or margin concern; OPEN = not yet addressed; GAP = unresolved with no path. Verification: T test, A analysis, I inspection, D demonstration. Sources: {src_list(['R1','R2','R10','R12'])}. This project does not contact Boom.</p>" + tbl(["ID", "Rule", "Requirement", "Rev E status and evidence", "Verif.", "Status", "Action"], [r[:7] for r in D.COMPLIANCE], cls=5)))
sec.append(("2 FAA, airspace and range", "<h3>2.1 Rules that bear on a supersonic RC jet</h3>" + tbl(["Rule", "What it says", "Consequence for SSRC-1", "Src"], D.AIRSPACE) +
  "<p class=note>This is research, not legal advice. Legal confirmation of whether an unmanned aircraft is a 'civil aircraft' under 91.817, and whether a prize flight is 'strictly recreational' under 44809, is open item O1.</p>"
  "<h3>2.2 Altitude and Class A</h3><p>The test altitude of 4 to 5 km AGL is 13,100 to 16,400 ft AGL. Add the ground elevation of a desert range (about 2,500 to 4,000 ft MSL for many candidates): the top of the 5 km run can reach 18,000 ft MSL, the base of Class A airspace, which needs ATC coordination. Choose a site and altitude so that the profile stays inside special-use airspace [derived].</p>"
  f"<h3>2.3 Path to authorization (recommended order)</h3><ol><li>Pick two or three candidate hosts (a restricted-area or spaceport range with UAS experience); ask them what authorization they would issue and for what lead time. Benny approves any contact.</li><li>Get a written legal opinion on 91.817 / 91.818 applicability to a 55 lb unmanned test aircraft and on whether an SFA can be issued to an individual.</li><li>Prepare the NEPA input (boom footprint, noise, wildlife) once the range is chosen; ask about a categorical exclusion.</li><li>Prepare the safety case: FMEA (Sec. 4), flight termination, range safety plan, insurance.</li><li>Watch the 2026 NPRM final rule; its SFA carve-out for test areas stays.</li></ol>"
  f"<h3>2.4 Range box</h3><p>{html.escape(range_txt)}</p><p>Line of sight: a 2.8 m aircraft subtends about 0.28 mrad at 10 km (one tenth of the eye's resolution), so the pilot flies on telemetry and a first-person view. This conflicts with VLOS rules and must be handled by the authorization (risk R09, Sec. 5).</p>"))
sec.append(("3 Sonic boom estimate", f"<p>{html.escape(' '.join(D.BOOM_EST['assumptions']))}</p>" + tbl(["Mach", "Height above ground, ft", "Nadir overpressure, psf (Pa)", "vs 0.11 psf"], boom_tbl) + f"<img src='{b64(os.path.join(FIG, 'boom.png'))}'><div class=cap>FIG 3.1 Estimated nadir overpressure vs height, M1.02 and M1.1. Assumptions above. Source: Whitham F-function [R9], this thread's script flighttest/build.py.</div><p class=note>Implication: the boom is audible and may rattle windows (order of 1 to 2 psf). It is well above the FAA's proposed 0.11 psf. Keep the ground track over unpopulated land, no turns while supersonic, and re-estimate with the actual area distribution and a focusing check before a site is selected.</p>"))
sec.append(("4 Hazard analysis and FMEA", "<p class=note>RPN = severity x occurrence x detectability (each 1 to 10, higher is worse), ranked. Scores are engineering judgement [assumed], to be reviewed with the chief engineer. Source for failure causes: " + src_list(['R10', 'R11']) + ".</p>" + tbl(["ID", "Item", "Failure mode", "Effect", "Cause", "S", "O", "D", "Mitigation", "Verified by", "RPN"], FM)))
sec.append(("5 Risk register", f"<p class=note>Score = likelihood x consequence (1 to 5). HIGH >= 15, MED 8 to 14, LOW <= 7.</p><img src='{b64(os.path.join(FIG, 'risk_matrix.png'))}' style='max-width:430px'><div class=cap>FIG 5.1 Risk matrix, numbers are risk IDs (R01 to R18).</div>" + tbl(["ID", "Risk", "Category", "L", "C", "Score", "Band", "Owner", "Mitigation", "Review"], sorted(RISK, key=lambda r: -r[5]), cls=6)))
sec.append(("6 Ground test plan", "<p class=note>Complete the engine rig phases A to D from " + src_list(['R11']) + " first. The tests below are for the integrated aircraft.</p>" + tbl(["ID", "Test", "Purpose", "Method", "Pass criterion", "Resolves"], D.GROUND)))
sec.append(("7 Flight test plan: envelope expansion", f"<img src='{b64(os.path.join(FIG, 'ladder.png'))}'><div class=cap>FIG 7.1 Planned ladder, Mach vs cumulative flights.</div><h3>7.1 Steps</h3>" + tbl(["Step", "Mach", "CG", "Flights", "Objective", "Exit gate"], D.LADDER) +
  "<h3>7.2 Rules for every step</h3>" + tbl(["Topic", "Rule"], D.LIMITS) +
  f"<h3>7.3 Why forward CG first</h3><p>Dash static margin is about -4 % at 60 % fuel and the model neutral point is 0.32 m forward of the older VLM estimate (CFD at alpha 3 deg) [R10]. The first flights therefore carry ballast or fuel so the CG is forward and the aircraft is statically stable; the CG moves aft in 2 % MAC steps only after the measured neutral point is within 0.1 m of the model and SAS gain margin is at least 6 dB.</p>"
  f"<h3>7.4 Landing</h3><p>Landing speed at full-fuel mass is about {V_land:.0f} m/s ({V_land * KT:.0f} kt) with CLmax 0.9 [assumed]. Plan low-speed passes at F1 and F2, a long paved runway, and an arrestment or skid pad for the belly-skid option.</p>"
  "<h3>7.5 Cost and schedule variants</h3><p>Minimum: skip the airframe-level F3 and F5 repeats (-4 flights). Full: add an instrumented flutter excitation system and a second airframe (not allowed for the prize attempt itself, which needs one airframe). Budget is a variable; this plan is the full variant.</p>"))
sec.append(("8 Measurement and verification plan", tbl(["Item", "Method", "Weakness"], D.MV)))
sec.append(("9 Open items", "<ol><li><b>O1</b> Legal opinion on 91.817 / 91.818 / 44809 applicability.</li><li><b>O2</b> Hosting range and authorization lead time.</li><li><b>O3</b> Gear decision (wheels vs cradle) and any Boom query, reserved for Benny.</li><li><b>O4</b> Engine start system compliance (gas start).</li><li><b>O5</b> Refine boom estimate using the real Rev E area distribution and an N-wave focusing check.</li><li><b>O6</b> Thrust rig result; EGT.</li><li><b>O7</b> Pitch model refinement (RANS) before F6.</li><li><b>O8</b> Obtain Boom's M&V protocol (public text not available).</li></ol>"))
src = "".join(f"<li class=mono>[{k}] {html.escape(v[0])} {('<a href=' + chr(34) + v[1] + chr(34) + '>' + v[1] + '</a>') if v[1].startswith('http') else html.escape(v[1])}</li>" for k, v in D.SRC.items())
body = "".join(f"<h2>{t}</h2>{c}" for t, c in sec)
open(os.path.join(OUT, "plan.html"), "w").write(f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>SSRC-1 Rev E Flight Test and Boom Compliance Plan</title>
<link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap' rel=stylesheet><style>{CSS}</style><main>
<div class=tag>Rev E / Test and compliance <span class=pill>DRAFT</span></div><h1>Flight test and Boom compliance plan</h1><div class=mono style='color:var(--mu)'>SSRC-1 Rev E canard-delta, M1.1 design point, 54.2 lb (24.6 kg), cap 54.9 lb (24.9 kg)</div>
{body}<h2>Sources</h2><ul style='font-size:12px'>{src}</ul><footer><span class=brand>Benny</span><span class=mono>{D.DATE}</span><span class=mono style='margin-left:auto'>rev E / test plan / draft</span></footer></main></html>""")

# ---------- XLSX ----------
wb = Workbook(); thin = Side(style="thin", color="E3E5E9")
def sheet(name, head, rows, widths):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(list(r))
    for c in ws[1]: c.font = Font(name="IBM Plex Sans", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="0B0C0E")
    for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = Border(bottom=thin); c.font = Font(name="IBM Plex Sans", size=10)
    ws.freeze_panes = "A2"; return ws
wb.remove(wb.active)
sheet("Compliance", ["ID", "Rule", "Requirement", "Rev E status / evidence", "Verif.", "Status", "Action", "Source"], D.COMPLIANCE, [6, 9, 48, 52, 7, 11, 52, 8])
sheet("Airspace", ["Rule", "What it says", "Consequence", "Src"], D.AIRSPACE, [26, 60, 60, 8])
ws = sheet("FMEA", ["ID", "Item", "Failure mode", "Effect", "Cause", "S", "O", "D", "Mitigation", "Verified by", "RPN"], [r[:5] + (int(r[5]), int(r[6]), int(r[7])) + r[8:10] + (None,) for r in FM], [6, 14, 28, 36, 34, 5, 5, 5, 50, 26, 7])
for i in range(2, ws.max_row + 1): ws[f"K{i}"] = f"=F{i}*G{i}*H{i}"
ws = sheet("Risks", ["ID", "Risk", "Category", "L", "C", "Score", "Owner", "Mitigation", "Review"], [(r[0], r[1], r[2], r[3], r[4], None, r[7], r[8], r[9]) for r in RISK], [6, 56, 14, 5, 5, 7, 16, 60, 26])
for i in range(2, ws.max_row + 1): ws[f"F{i}"] = f"=D{i}*E{i}"
sheet("Ground tests", ["ID", "Test", "Purpose", "Method", "Pass criterion", "Resolves"], D.GROUND, [6, 26, 36, 50, 44, 18])
sheet("Flight ladder", ["Step", "Mach", "CG", "Flights", "Objective", "Exit gate"], D.LADDER, [6, 14, 28, 8, 50, 52])
sheet("M&V", ["Item", "Method", "Weakness"], D.MV, [24, 80, 30])
sheet("Boom estimate", ["Mach", "Height ft", "Height m", "Nadir psf", "Nadir Pa", "x 0.11 psf"], [(M, h * FT, h, BOOM[(M, h)] / PSF, BOOM[(M, h)], BOOM[(M, h)] / PSF / 0.11) for M in (1.02, 1.1) for h in (3000, 4000, 5000)], [8, 12, 10, 11, 10, 11])
wb.save(os.path.join(OUT, "Rev_E_Flight_Test_Compliance.xlsx"))

# ---------- chapters ----------
def md_table(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows)
srcs = [{"key": k, "cite": v[0], "url": v[1] if v[1].startswith("http") else ""} for k, v in D.SRC.items()]
def chap(id_, title, abstract, results, tables, figs, body, opens):
    return {"id": id_, "title": title, "owner": "Plan Rev E flight tests and Boom compliance", "status": "draft", "abstract": abstract, "results": results, "tables": tables, "figures": figs, "animations": [], "body_md": body, "sources": srcs, "open_items": opens}
OPEN = ["O1 legal opinion on 91.817/91.818/44809 for an unmanned prize flight", "O2 hosting range and authorization lead time", "O3 gear decision and any Boom query (Benny)", "O4 engine start system vs 'stored gas' rule", "O5 refine boom estimate with real area distribution", "O6 thrust rig EGT result", "O7 RANS check of pitch model before F6", "O8 Boom M&V protocol"]
res_t = [{"name": "Single-flight prize probability (3/4/5 km)", "us": f"{MC['3000']['P_boom']:.0%} / {MC['4000']['P_boom']:.0%} / {MC['5000']['P_boom']:.0%}", "si": "", "source": "analysis/revE_mc.json"},
 {"name": "Both flights, independent (3/4/5 km)", "us": f"{pboth[3000]:.0%} / {pboth[4000]:.0%} / {pboth[5000]:.0%}", "si": "", "source": "derived from revE_mc.json"},
 {"name": "Nadir boom, M1.1, 3/4/5 km", "us": " / ".join(f"{BOOM[(1.1, h)] / PSF:.1f}" for h in (3000, 4000, 5000)) + " psf", "si": " / ".join(f"{BOOM[(1.1, h)]:.0f}" for h in (3000, 4000, 5000)) + " Pa", "source": "flighttest/build.py (Whitham, R9)"},
 {"name": "Range box", "us": f"{(box_len_hi + 2 * R_TURN) * .6214:.0f} x {(2 * R_TURN + 2) * .6214:.0f} mi", "si": f"{box_len_hi + 2 * R_TURN:.0f} x {2 * R_TURN + 2:.0f} km", "source": "flighttest/build.py"},
 {"name": "Landing speed, full fuel (CLmax 0.9 assumed)", "us": f"{V_land * KT:.0f} kt", "si": f"{V_land:.0f} m/s", "source": "derived"},
 {"name": "Planned envelope-expansion flights", "us": "23", "si": "", "source": "flighttest/data.py"}]
test = chap("test", "Test and flight operations", " ".join(SUMMARY[:1] + SUMMARY[3:4]) + " Ground tests G1 to G11, a 10-step flight ladder (F1 to F10), range box and FAA path are given.", res_t,
  [{"caption": "Ground tests", "head": ["ID", "Test", "Purpose", "Method", "Pass criterion", "Resolves"], "rows": [list(r) for r in D.GROUND]}, {"caption": "Flight envelope-expansion ladder", "head": ["Step", "Mach", "CG", "Flights", "Objective", "Exit gate"], "rows": [list(r) for r in D.LADDER]}, {"caption": "Measurement and verification chain", "head": ["Item", "Method", "Weakness"], "rows": [list(r) for r in D.MV]}, {"caption": "Estimated sonic boom (Whitham)", "head": ["Mach", "Height ft (m)", "psf (Pa)", "vs 0.11 psf"], "rows": boom_tbl}],
  [{"path": "../figs/ladder.png", "caption": "Planned flight envelope ladder", "source": "flighttest/build.py"}, {"path": "../figs/boom.png", "caption": "Estimated nadir sonic boom overpressure", "source": "flighttest/build.py"}],
  "## Airspace and range\n" + md_table(["Rule", "What it says", "Consequence", "Src"], D.AIRSPACE) + "\n\n" + range_txt + "\n\n## Rules for every flight step\n" + md_table(["Topic", "Rule"], D.LIMITS) + "\n\nFull plan: flighttest/out/plan.html.", OPEN)
reqs = chap("requirements", "Requirements and compliance", "Boom Prize rules checked item by item against Rev E. Most design items are met or at risk; the open gap is the regulatory path for supersonic flight at 4 to 5 km. Mass margin is 0.30 kg (0.66 lb).", res_t[:2],
  [{"caption": "Boom compliance matrix", "head": ["ID", "Rule", "Requirement", "Rev E status and evidence", "Verif.", "Status", "Action"], "rows": [list(r[:7]) for r in D.COMPLIANCE]}], [], "", OPEN)
risks = chap("risks", "Risk register and open issues", f"{len(D.RISKS)} ranked risks and {len(D.FMEA)} FMEA rows. Top risks: regulatory path, thrust margin, engine temperature, pitch stability, flutter margin, mass margin.", [],
  [{"caption": "Risk register", "head": ["ID", "Risk", "Category", "L", "C", "Score", "Band", "Owner", "Mitigation", "Review"], "rows": [list(r) for r in sorted(RISK, key=lambda r: -r[5])]}, {"caption": "FMEA ranked by RPN", "head": ["ID", "Item", "Failure mode", "Effect", "Cause", "S", "O", "D", "Mitigation", "Verified by", "RPN"], "rows": [list(r) for r in FM]}],
  [{"path": "../figs/risk_matrix.png", "caption": "Risk matrix", "source": "flighttest/build.py"}], "", OPEN)
for n, c in (("chapter.json", test), ("chapter_requirements.json", reqs), ("chapter_risks.json", risks)):
    json.dump(c, open(os.path.join(HERE, n), "w"), indent=1)
print("built", sorted(os.listdir(OUT)), "V_land", V_land, "box", box_len_hi, R_TURN, {k: round(v / PSF, 2) for k, v in BOOM.items()})
