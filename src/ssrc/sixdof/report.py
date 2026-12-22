"""Builds the 6-DOF results report + interactive review page (benny-brand, light mode, self-contained HTML).  python3 -m ssrc.sixdof.report -> sixdof/SSRC1_RevF_SixDOF_Report.html, sixdof/figs/*.png"""
import json, os, io, base64, math, datetime, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from . import vehicle as V
ROOT = V.ROOT; A = os.path.join(ROOT, "analysis", "sixdof"); FIG = os.path.join(ROOT, "sixdof", "figs"); os.makedirs(FIG, exist_ok=True)
FT, KT, LB, PSF = 3.28084, 1.94384, 2.20462, 0.0208854
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", mut="#5B6068", bd="#E3E5E9", sf="#F6F7F9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["bd"], "axes.labelcolor": C["mut"], "xtick.color": C["mut"], "ytick.color": C["mut"], "axes.grid": True, "grid.color": C["bd"], "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 8.5, "legend.frameon": False})
def L(n):
    p = os.path.join(A, n+".json"); return json.load(open(p)) if os.path.exists(p) else None
def save(fig, name): p = os.path.join(FIG, name+".png"); fig.savefig(p, dpi=170, bbox_inches="tight"); plt.close(fig); return "data:image/png;base64,"+base64.b64encode(open(p, "rb").read()).decode()
def f1(x, n=1): return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:,.{n}f}"
def fig_mission(tr):
    t = np.array(tr["t"]); fig, ax = plt.subplots(3, 1, figsize=(7.2, 6.0), sharex=True)
    ax[0].plot(t, np.array(tr["h"])*FT, color=C["blue"], lw=1.6); ax[0].set_ylabel("Altitude, ft"); ax[1].plot(t, np.array(tr["M"]), color=C["amber"], lw=1.6); ax[1].axhline(1.02, color=C["coral"], lw=0.8, ls="--"); ax[1].set_ylabel("Mach"); ax[1].text(t[-1], 1.03, "M 1.02 rule", ha="right", color=C["coral"], fontsize=7)
    ax[2].plot(t, np.array(tr["fuel"])*LB, color=C["teal"], lw=1.6); ax[2].set_ylabel("Fuel, lb"); ax[2].set_xlabel("Time, s"); return fig
def fig_bode(mar):
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 4.6), sharex=True)
    for nm, col in (("dash_1.1_60", C["blue"]), ("trans_0.95", C["amber"]), ("approach_125kt", C["coral"]), ("takeoff", C["teal"])):
        m = next((x for x in mar if x["name"] == nm), None)
        if not m: continue
        for j, lp in enumerate(("pitch", "lat")):
            r = m[lp+"_resp"]; w = np.array(r["w"]); ax[0, j].loglog(w, r["mag"], color=col, lw=1.3, label=nm); ax[1, j].semilogx(w, np.array(r["ph"]), color=col, lw=1.3)
    for j, t in enumerate(("Pitch loop (canard)", "Roll/yaw loop (elevon)")): ax[0, j].axhline(1, color=C["mut"], lw=0.7); ax[0, j].set_title(t, fontsize=9, color=C["text"]); ax[1, j].set_xlabel("rad/s"); ax[1, j].axhline(-180, color=C["mut"], lw=0.7)
    ax[0, 0].set_ylabel("|L|"); ax[1, 0].set_ylabel("phase, deg"); ax[0, 0].legend(fontsize=7); return fig
def fig_pm(mar):
    n = [m["name"] for m in mar]; x = np.arange(len(n)); fig, ax = plt.subplots(figsize=(7.2, 3.0))
    a = [m["pitch"]["PM_deg"] or 0 for m in mar]; b = [m.get("linear_pitch", {}).get("PM_deg", np.nan) for m in mar]
    ax.bar(x-0.2, a, 0.4, color=C["blue"], label="6-DOF sim (nonlinear, in the loop)"); ax.bar(x+0.2, b, 0.4, color=C["amber"], label="Linear SAS analysis"); ax.axhline(45, color=C["coral"], lw=0.8, ls="--")
    ax.set_xticks(x); ax.set_xticklabels(n, rotation=60, ha="right", fontsize=7); ax.set_ylabel("Pitch phase margin, deg"); ax.legend(fontsize=7); return fig
def fig_resp(rt):
    names = [n for n in rt][:6]; fig, ax = plt.subplots(2, 3, figsize=(7.4, 4.2))
    for a, n in zip(ax.flat, names):
        d = rt[n]; a.plot(d["t"], d["nz"], color=C["blue"], lw=1.3, label="n$_z$ (g)"); a2 = a.twinx(); a2.plot(d["t"], d["alpha"], color=C["amber"], lw=1.2); a.set_title(n[:38], fontsize=7, color=C["text"]); a2.set_ylabel("α, deg", fontsize=7); a2.spines["right"].set_visible(True); a.set_xlabel("s", fontsize=7)
    fig.tight_layout(); return fig
def fig_fail(F):
    n = list(F); x = np.arange(len(n)); fig, ax = plt.subplots(figsize=(7.2, 4.4)); a = [min(F[k]["max_alpha"], 40) for k in n]; col = [C["coral"] if F[k]["departed"] else C["teal"] for k in n]
    ax.barh(x, a, color=col); ax.set_yticks(x); ax.set_yticklabels(n, fontsize=6.5); ax.invert_yaxis(); ax.set_xlabel("Peak α, deg (clipped at 40; red = departed)"); ax.axvline(12, color=C["mut"], lw=0.7, ls="--"); return fig
def fig_mc(d, l):
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.6))
    if d: ax[0].hist([x["t_M102"] for x in d], bins=12, color=C["blue"]); ax[0].axvline(5, color=C["coral"], ls="--", lw=0.8); ax[0].set_xlabel("time above M1.02, s"); ax[0].set_ylabel("runs")
    if l:
        s = [x["sink"]*FT for x in l if x["sink"] is not None]; y = [x["y_td"]*FT for x in l if x["y_td"] is not None]; ax[1].hist(s, bins=12, color=C["amber"]); ax[1].set_xlabel("touchdown sink, ft/s"); ax[2].hist(y, bins=12, color=C["teal"]); ax[2].set_xlabel("centreline offset, ft")
    fig.tight_layout(); return fig
def fig_fuel(fs):
    n = list(fs); fig, ax = plt.subplots(figsize=(7.2, 3.0)); x = np.arange(len(n)); b0 = [fs[k]["burn_to_dash_kg"]*LB for k in n]; b1 = [max(fs[k]["burn_dash_to_final_kg"], 0)*LB for k in n]; b2 = [fs[k]["burn_final_kg"]*LB for k in n]
    ax.bar(x, b0, color=C["blue"], label="takeoff to dash"); ax.bar(x, b1, bottom=b0, color=C["amber"], label="dash, turn, descent"); ax.bar(x, b2, bottom=np.array(b0)+np.array(b1), color=C["teal"], label="final and landing")
    ax.axhline(4.5*LB, color=C["coral"], lw=0.9, ls="--"); ax.text(len(n)-0.5, 4.5*LB+0.2, "4.5 kg tank", ha="right", fontsize=7, color=C["coral"]); ax.set_xticks(x); ax.set_xticklabels([k.replace(", ", "\n") for k in n], fontsize=6.5); ax.set_ylabel("Fuel burned, lb"); ax.legend(fontsize=7); return fig
CSS = """:root{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:40px 24px 80px}.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--bl)}h1,h2{font-family:'IBM Plex Serif',Georgia,serif;font-weight:500}h1{font-size:30px;margin:6px 0 4px}h2{font-size:22px;margin:42px 0 6px}h3{font-size:15px;margin:22px 0 4px}
.name{font:700 14px 'Instrument Sans',system-ui;letter-spacing:-.025em}.rule{width:48px;border-top:1.5px solid var(--bf);margin:10px 0 18px}table{border-collapse:collapse;width:100%;font-size:12.5px;margin:8px 0}th,td{border-bottom:1px solid var(--bd);padding:4px 6px;text-align:right}th:first-child,td:first-child{text-align:left}th{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase;letter-spacing:.06em}
.fig{margin:14px 0}.fig img{max-width:100%}.cap{font:11px 'IBM Plex Mono',monospace;color:var(--mu)}.pill{display:inline-block;border:1px solid var(--bd);border-radius:99px;padding:1px 9px;font:11px 'IBM Plex Mono',monospace;margin-right:6px}.bad{color:#D8492F}.ok{color:#139C84}.hl{color:var(--am);font-weight:600}
.note{color:var(--mu);font-size:12.5px}canvas{width:100%;border:1px solid var(--bd);border-radius:12px;background:var(--sf)}button,input{font:12px 'IBM Plex Mono',monospace}button{border:1px solid var(--bd);background:#fff;border-radius:8px;padding:5px 12px;cursor:pointer;transition:transform .15s}button:hover{transform:translateY(-1px)}
.sec{opacity:0;transform:translateY(10px);transition:all .6s}.sec.in{opacity:1;transform:none}@media(prefers-reduced-motion:reduce){.sec{opacity:1;transform:none;transition:none}}footer{margin-top:50px;border-top:1px solid var(--bd);padding-top:10px;color:var(--mu)}"""
JS = """const D=JSON.parse(document.getElementById('anim').textContent);const cv=document.getElementById('cv'),cx=cv.getContext('2d');let i=0,play=false,sp=2;const n=D.t.length;const sl=document.getElementById('sl');sl.max=n-1;
function draw(){const W=cv.width,H=cv.height;cx.clearRect(0,0,W,H);const xs=D.x,hs=D.h;const xm=Math.max(...xs)*1.05,hm=Math.max(...hs)*1.15;const X=v=>40+(W-60)*v/xm,Y=v=>H-30-(H-60)*v/hm;
cx.strokeStyle='#E3E5E9';cx.beginPath();cx.moveTo(40,Y(0));cx.lineTo(W-20,Y(0));cx.stroke();cx.strokeStyle='#2F6FEB';cx.lineWidth=1.5;cx.beginPath();for(let k=0;k<=i;k++){k?cx.lineTo(X(xs[k]),Y(hs[k])):cx.moveTo(X(xs[k]),Y(hs[k]))}cx.stroke();
cx.save();cx.translate(X(xs[i]),Y(hs[i]));cx.rotate(-D.th[i]*Math.PI/180);cx.fillStyle='#0B0C0E';cx.beginPath();cx.moveTo(18,0);cx.lineTo(-14,-4);cx.lineTo(-14,4);cx.closePath();cx.fill();cx.fillStyle='#E0900A';cx.fillRect(-10,-8,10,2);cx.restore();
cx.fillStyle='#5B6068';cx.font='12px IBM Plex Mono,monospace';const L=['t '+D.t[i].toFixed(0)+' s','Mach '+D.M[i].toFixed(2),'alt '+(D.h[i]*3.28084).toFixed(0)+' ft','V '+(D.V[i]*1.94384).toFixed(0)+' kt','alpha '+D.al[i].toFixed(1)+' deg','nz '+D.nz[i].toFixed(2)+' g','bank '+D.phi[i].toFixed(0)+' deg','fuel '+(D.fu[i]*2.20462).toFixed(1)+' lb'];L.forEach((s,k)=>cx.fillText(s,50+(k%4)*150,22+Math.floor(k/4)*16));sl.value=i}
function tick(){if(play){i=Math.min(i+sp,n-1);if(i>=n-1)play=false;draw()}requestAnimationFrame(tick)}document.getElementById('pp').onclick=()=>{play=!play;if(i>=n-1)i=0};sl.oninput=()=>{i=+sl.value;draw()};document.getElementById('sp').onchange=e=>sp=+e.target.value;draw();tick();
const io=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('in')),{threshold:.05});document.querySelectorAll('.sec').forEach(s=>io.observe(s));"""
def build():
    mis = L("mission"); mt = L("mission_traces"); lin = L("linear_modes"); mar = L("margins"); resp = L("response"); rt = L("response_traces"); fail = L("failures"); fm = L("failures_mission"); fs = L("fuel_study"); mcd = L("mc_dash"); mcl = L("mc_land")
    db = json.load(open(V.DB_PATH)); imgs = {}
    nom = "nominal_extended_fuel" if mis and "nominal_extended_fuel" in mis else None
    if nom: imgs["mission"] = save(fig_mission(mt[nom]), "mission")
    if mar: imgs["bode"] = save(fig_bode(mar), "bode"); imgs["pm"] = save(fig_pm(mar), "pm")
    if rt: imgs["resp"] = save(fig_resp(rt), "resp")
    if fail: imgs["fail"] = save(fig_fail(fail), "fail")
    if mcd or mcl: imgs["mc"] = save(fig_mc(mcd, mcl), "mc")
    if fs: imgs["fuel"] = save(fig_fuel(fs), "fuel")
    anim = {}
    if nom:
        tr = mt[nom]; anim = dict(t=tr["t"], x=tr["xN"], h=tr["h"], th=tr["theta"], M=tr["M"], V=tr["V"], al=tr["alpha"], nz=tr["nz"], phi=tr["phi"], fu=tr["fuel"])
    today = datetime.date.today().isoformat(); S = []
    def sec(tag, title, body): S.append(f'<section class="sec"><div class="tag">{tag}</div><h2>{title}</h2>{body}</section>')
    def fig(k, n, cap, src=""): return f'<div class="fig"><img src="{imgs[k]}" alt="{cap}"><div class="cap">FIG {n} · {cap}</div><div class="note">{src}</div></div>' if k in imgs else ""
    # summary
    m0 = mis[nom] if nom else {}; m1 = mis.get("nominal_4p5kg", {}) if mis else {}
    nd = sum(1 for v in (fail or {}).values() if v["departed"]); nf = len(fail or {})
    mcs = ""
    if mcd: mcs += f"<li>Dash Monte-Carlo (N={len(mcd)}): ≥5 s above M 1.02 in <span class='hl'>{100*np.mean([x['boom'] for x in mcd]):.0f}%</span> overall ("+", ".join(f"{100*np.mean([x['boom'] for x in mcd if x['h_dash']==h]):.0f}% at {h*FT/1000:.0f},000 ft ({h/1000:.0f} km)" for h in (3000.0, 4000.0, 5000.0))+f"); departures {sum(x['departed'] for x in mcd)}; peak α {max(x['max_alpha'] for x in mcd):.1f}°. Rev E.6 point-mass MC: 75 / 90 / 93 %.</li>"
    if mcl: mcs += f"<li>Landing Monte-Carlo (N={len(mcl)}): within limits (sink &lt; 12 ft/s (3.7 m/s), offset &lt; 40 ft (12 m), θ &lt; 14°) in <span class='hl'>{100*np.mean([x['ok'] for x in mcl]):.0f}%</span>; sink alone passes {100*np.mean([x['sink']<3.7 for x in mcl if x['sink'] is not None]):.0f}%, offset alone {100*np.mean([abs(x['y_td'])<12 for x in mcl if x['y_td'] is not None]):.0f}% (the autopilot has no wind drift correction); median touchdown {np.median([x['V_td'] for x in mcl if x['V_td']])*KT:.0f} kt.</li>"
    summ = f"""<p><span class="pill">REV F</span><span class="pill">DRAFT</span><span class="pill">NOT VALIDATED AGAINST FLIGHT DATA</span></p>
<ul><li>Full mission flown in the nonlinear 6-DOF with the SAS in the loop: takeoff, climb, M 1.1 dash, deceleration, return, approach, landing. All inputs flow from <code>params/ssrc1_revE.json</code> ({db['hash']}) through <code>sixdof/vehicle_db.json</code>.</li>
<li>The <b>{db["fuel_full"]*LB:.1f} lb (4.5 kg)</b> tank does <b class="bad">not</b> close this mission profile: fuel is exhausted before touchdown ({f1((m1.get('fuel_end') or 0)*LB)} lb left; crashes at {f1(-(m1.get('touchdown',{}).get('sink',0))*FT)} ft/s sink). Burn with the 1.6× what-if tank is {f1(fs['baseline 4 km, 12 s dash']['fuel_burn_kg']*LB) if fs else '—'} lb ({f1(fs['baseline 4 km, 12 s dash']['fuel_burn_kg']) if fs else '—'} kg) at {f1(m0.get('m0',0)*LB)} lb start mass; see section 8.</li>
<li>Failure cases: {nf-nd} of {nf} hold-condition cases stay controlled, {nd} depart (section 9). Loss of the pitch rate gyro on approach, a frozen alpha vane on approach and a flameout at dash are the critical ones.</li>{mcs}</ul>"""
    sec("SECTION 1", "Summary", summ)
    sec("SECTION 2", "Model and inputs", f"""<table><tr><th>Subsystem</th><th>Source</th><th>Fidelity / assumption</th></tr>
<tr><td>Rigid body</td><td>this work</td><td>Quaternion, RK4, 400 Hz, flat earth, body axes; I<sub>xz</sub> = 0</td></tr>
<tr><td>Mass, CG, inertia vs fuel</td><td>ssrc.reve (bottom-up bill, PR #17)</td><td>7 fuel points, linear in between, fuel burn moves CG</td></tr>
<tr><td>Aero derivatives vs Mach (13 nodes)</td><td>ssrc.sas.plant, CFD-calibrated pitch (PR #34)</td><td>Neutral point stored, so CG motion feeds C<sub>mα</sub> and C<sub>mδc</sub></td></tr>
<tr><td>Canard and elevon control</td><td>CFD PR #34</td><td>Canard C<sub>mδ</sub> 0.33 /rad at M 1.1 (plant model gives 0.04); elevon C<sub>Lδ</sub> 0.40, C<sub>mδ</sub> −0.51 /rad</td></tr>
<tr><td>Lateral M ≥ 0.9</td><td>CFD M 1.1 anchors</td><td>C<sub>nβ</sub> 0.42, C<sub>yβ</sub> −1.66, C<sub>lβ</sub> −0.19, C<sub>lδa</sub> 0.114, blended over M 0.9–1.0</td></tr>
<tr><td>Alpha nonlinearity</td><td>Low-speed RANS table</td><td>Pitch-up above α ≈ 9°; canard fades 12–25°; faded out above M 0.9 (ASSUMED)</td></tr>
<tr><td>Drag</td><td>ssrc.aero + mission CFD correction</td><td>C<sub>D</sub>(M, C<sub>L</sub>); gear 0.02; retracted-gear blisters 63 lb·… {63*0.2248:.0f} lbf (63 N) at M 1.1 (PR #81 option B)</td></tr>
<tr><td>Engine</td><td>P1000 deck (mission/ tables)</td><td>Spool lag 1.6 s up / 0.9 s down (ASSUMED), idle 7.3 g/s, installation 0.935</td></tr>
<tr><td>Servos</td><td>avionics PR #78</td><td>HV70 class: 300°/s rate (derated from 667°/s), 100 rad/s bandwidth (ASSUMED, bench pass is 60), q-scheduled hinge-moment limit, 7.5 ms delay</td></tr>
<tr><td>Sensors</td><td>ASSUMED MEMS class</td><td>Gyro 0.12°/s noise, 0.25°/s bias; accel 0.004 g; alpha vane 0.15° + 0.2° bias; lags 400/200/157 rad/s</td></tr>
<tr><td>Gear</td><td>gear_f/out/geom_f.json (PR #81)</td><td>Nose x {db['gear']['x_nose_m']*FT:.2f} ft ({db['gear']['x_nose_m']:.2f} m), mains x {db['gear']['x_main_m']*FT:.2f} ft ({db['gear']['x_main_m']:.2f} m); spring-damper tyres, brakes μ 0.45</td></tr>
<tr><td>Turbulence, wind</td><td>MIL-F-8785C Dryden</td><td>Light/moderate, power-law wind shear</td></tr></table>
<p class="note">Uncertainty (1σ): ΔSM 0.05 MAC, C<sub>Lα</sub> 10 %, canard effectiveness 15 %, C<sub>mq</sub> 30 %, lateral derivatives 20 %, elevon roll power 25 %, drag 8 %, thrust 4 %, mass 0.3 kg (ASSUMED from calibration residuals and CFD spread).</p>""")
    if lin:
        rows = "".join(f"<tr><td>{d['name']}</td><td>{d['M']:.2f}</td><td>{d['h']*FT:,.0f}</td><td>{d['SM']*100:.0f}%</td><td>{d['alpha_trim']:.1f}</td><td>{d['canard_trim']:.1f}</td><td>{d.get('sp',{}).get('wn',float('nan')):.1f}</td><td>{d.get('sp',{}).get('zeta',float('nan')):.2f}</td><td>{d.get('dr',{}).get('wn',float('nan')):.1f}</td><td>{d.get('dr',{}).get('zeta',float('nan')):.2f}</td></tr>" for d in lin)
        sec("SECTION 3", "Open-loop modes from the nonlinear sim", f"""<p>Finite-difference linearisation of the same code that flies the mission. At M ≥ 0.6 the short period and Dutch roll agree with the SAS plant eigenvalues to about 1 % (unit test). Below M 0.4 the sim differs from the plant by design: lateral moments are rotated through the trim α (stability axes), which matters at α ≈ 10°.</p>
<table><tr><th>Condition</th><th>M</th><th>Alt ft</th><th>SM</th><th>α trim °</th><th>Canard trim °</th><th>ω<sub>sp</sub> rad/s</th><th>ζ<sub>sp</sub></th><th>ω<sub>dr</sub></th><th>ζ<sub>dr</sub></th></tr>{rows}</table><div class="note">Open loop, no SAS. MIL-F-8785C Level 1: ζ<sub>sp</sub> 0.35–1.30, ζ<sub>dr</sub> ≥ 0.19. Thrust at trim: dash 3 km needs {f1(next((d['thr_trim'] for d in lin if d['name']=='dash_1.1_60'),0)*100,0)} % of full thrust.</div>""")
    if mar:
        rows = "".join(f"<tr><td>{m['name']}</td><td>{f1(m['pitch']['PM_deg'],0)}</td><td>{f1(m['pitch']['GM_up_dB'],1)}</td><td>{f1(m['pitch']['Ms'],2)}</td><td>{f1(m.get('linear_pitch',{}).get('PM_deg'),0)}</td><td>{f1(m.get('linear_pitch',{}).get('GM_up_dB'),1)}</td><td>{f1(m['lat']['Ms'],2)}</td><td>{f1(m['lat']['GM_up_dB'],1)}</td></tr>" for m in mar)
        sec("SECTION 4", "SAS margins measured in the nonlinear loop", f"""<p>Multisine injection at the SAS output (Middlebrook), 0.15° rms, no noise or turbulence. The measurement includes sensor lags, notch, delay, servo bandwidth and rate limits. Targets: GM ≥ 6 dB, PM ≥ 45°.</p>
<table><tr><th>Condition</th><th>Pitch PM °</th><th>Pitch GM↑ dB</th><th>Pitch M<sub>s</sub></th><th>Linear PM °</th><th>Linear GM↑</th><th>Roll/yaw M<sub>s</sub></th><th>Roll/yaw GM↑ dB</th></tr>{rows}</table>{fig('bode',1,'Return ratio L(jω), measured in the sim','Source: scenarios.margins_group.')}{fig('pm',2,'Pitch phase margin, sim vs linear SAS analysis','Linear: analysis/sas/linear_checks.json, 150 rad/s servo; sim uses 100 rad/s servo and Rev F gains, so differences are expected.')}""")
    if resp:
        rows = "".join(f"<tr><td>{k}</td><td>{v['max_alpha']:.1f}</td><td>{v['max_nz']:.2f}</td><td>{v['max_beta']:.1f}</td><td>{v['max_canard']:.1f}</td><td>{v['max_elevon']:.1f}</td></tr>" for k, v in resp.items())
        sec("SECTION 5", "Handling and response at condition", f"<table><tr><th>Case</th><th>Peak α °</th><th>Peak n<sub>z</sub> g</th><th>Peak β °</th><th>Canard °</th><th>Elevon °</th></tr>{rows}</table>{fig('resp',3,'Load factor and angle of attack, first six cases')}<p class='note'>Approach at 125 kt trims at α ≈ 11–12°, inside the 12° limiter band, so there is no pitch margin before the limiter acts. Approach roll commands need 14° of elevon (limit 20°).</p>")
    if mis:
        rows = "".join(f"<tr><td>{k}</td><td>{'yes' if v['landed'] and abs(v['touchdown'].get('sink',0))<4.5 else '<span class=bad>no</span>'}</td><td>{v['max_M']:.2f}</td><td>{v['time_above_M102']:.0f}</td><td>{v['max_alpha']:.0f}</td><td>{v['max_nz']:.1f}</td><td>{f1(v['touchdown'].get('V',0)*KT,0)}</td><td>{f1(-v['touchdown'].get('sink',0)*FT,1)}</td><td>{f1(v['fuel_end']*LB,1)}</td></tr>" for k, v in mis.items())
        sec("SECTION 6", "Full mission", f"""{fig('mission',4,'Nominal mission with 1.35× tank (what-if), takeoff to landing','Source: scenarios.mission_group; autopilot in mission.py.')}
<h3>Interactive replay</h3><canvas id="cv" width="820" height="300"></canvas><div><button id="pp">play / pause</button> <input id="sl" type="range" min="0" max="1" value="0" style="width:55%"> speed <select id="sp"><option>1</option><option selected>2</option><option>4</option></select></div>
<table><tr><th>Run</th><th>Landed OK</th><th>Max M</th><th>s above M1.02</th><th>Max α °</th><th>Max n<sub>z</sub></th><th>TD kt</th><th>Sink ft/s</th><th>Fuel left lb</th></tr>{rows}</table>
<p class='note'>"Landed OK" requires sink under 15 ft/s (4.5 m/s) with the run ending on the runway. Time above M 1.02 counts all samples above 1.02 in the run.</p>""")
    fd = L("field")
    if fd:
        g = db["gear"]
        lr = "".join(f"<tr><td>{x['V_app']*KT:.0f}</td><td>{x['V_td']*KT:.0f}</td><td>{x['sink']*FT:.1f}</td><td>{x['theta']:.1f}</td><td>{x['alpha_max']:.1f}</td><td>{'brakes' if x['brakes'] else 'no brakes'}</td><td>{x['roll_m']*FT:,.0f} ({x['roll_m']:,.0f} m)</td></tr>" for x in fd["landing"])
        tr_ = "".join(f"<tr><td>{x['V_R']*KT:.0f}</td><td>{x['thr_roll']*100:.0f}%</td><td>{x['theta_rot']:.0f}° at {x['rate']:.0f}°/s</td><td>{x['V_lof']*KT:.0f}</td><td>{x['x_lof']*FT:,.0f} ({x['x_lof']:.0f} m)</td></tr>" for x in fd["takeoff"] if x["V_lof"])
        sec("SECTION 7", "Takeoff and landing: settling the gear models", f"""<p>The gear thread (PR #81) carries two touchdown models that disagree: <b>{g['V_td_mps_12deg']*KT:.0f} kt</b> and {g['landing_roll_nochute_m']*FT:,.0f} ft ({g['landing_roll_nochute_m']:.0f} m) landing roll, from a lift-only model at α = 12°, against 110 kt and about 1,035 ft in the earlier layout. The 6-DOF flies both ends with the real flare law, Rev F gear stations (nose {g['x_nose_m']*FT:.2f} ft, mains {g['x_main_m']*FT:.2f} ft), tyre springs, brakes (μ = 0.45) and the SAS alpha limiter.</p>
<h3>Landing, 15 % fuel ({fd['landing'][0]['m']*LB:.0f} lb)</h3><table><tr><th>Approach kt</th><th>Touchdown kt</th><th>Sink ft/s</th><th>θ °</th><th>Peak α °</th><th>Braking</th><th>Roll-out ft</th></tr>{lr}</table>
<p class="note">Slower approaches than 119 kt touch down with the α limiter active (peak α above 12°) and a nose-high attitude close to the tail-scrape angle of {g['tail_scrape_deg']:.1f}°. The usable floor is about 125 kt approach, 130 kt touchdown. Roll-out 2,400 ft (730 m) with brakes, no parachute. Without brakes the model rolls over 10,000 ft (3,000 m): rolling resistance alone does not stop it.</p>
<h3>Takeoff, full fuel ({fd['takeoff'][0]['m']*LB:.0f} lb)</h3><table><tr><th>V<sub>R</sub> kt</th><th>Roll throttle</th><th>Rotation</th><th>Lift-off kt</th><th>Lift-off distance</th></tr>{tr_}</table>
<p class="note"><span class="hl">Lift-off speed is set by pitch authority, not by wing lift.</span> The mains sit {(g['x_main_m']-1.72)*FT:.1f} ft ({g['x_main_m']-1.72:.2f} m) behind the CG, so the canard and elevons have to overcome about 70 ft·lbf (95 N·m) of weight moment, and the canard is torque-limited at low q. The aircraft does not reach 11° pitch until 160 to 170 kt, against {g['V_lof_mps']*KT:.0f} kt in the gear model. Pulling the throttle back to 50–60 % does not help (lift-off 160 kt): rotation speed barely moves. Levers: mains closer to the CG, larger canard or elevon trailing-edge reflex at low speed, or a tyre rated above 170 kt.</p>""")
    if fs:
        rows = "".join(f"<tr><td>{k}</td><td>{'yes' if v['landed'] else '<span class=bad>no</span>'}</td><td>{v['fuel_burn_kg']*LB:.1f} ({v['fuel_burn_kg']:.2f} kg)</td><td>{v['burn_to_dash_kg']*LB:.1f}</td><td>{v['burn_dash_to_final_kg']*LB:.1f}</td><td>{v['burn_final_kg']*LB:.1f}</td></tr>" for k, v in fs.items())
        ok = [v["fuel_burn_kg"] for v in fs.values() if v["landed"]]
        sec("SECTION 8", "Fuel load the mission needs", f"""<p>Burn is measured with a 1.6× what-if tank so every variant can land; mass is therefore higher than the real vehicle and the burns are slightly pessimistic. Idle fuel flow is 7.3 g/s (0.016 lb/s), so time at idle dominates the descent. Mission thread: 3.94 kg burn, 4.5 kg load with reserve. Best landed variant here: <span class="hl">{min(ok)*LB:.1f} lb ({min(ok):.2f} kg)</span> plus a reserve of 0.10 kg and 60 s idle (0.54 kg): <span class="hl">{(min(ok)+0.54)*LB:.1f} lb ({min(ok)+0.54:.2f} kg)</span>, against a 4.5 kg tank.</p>
<table><tr><th>Profile</th><th>Lands</th><th>Burn lb</th><th>To dash lb</th><th>Dash→final lb</th><th>Final lb</th></tr>{rows}</table>{fig('fuel',5,'Fuel burn by phase','Two variants run out of fuel on the return leg (no landing).')}
<p class='note'>Why more than the mission thread: this autopilot turns 180° at M 0.62 (3 mi radius), returns to a 4,000 ft final and flies a full-length approach at 125 kt, about 230 s at idle. The mission thread glides back in a straight line with 60 s idle. The sim says the geometry of the return, not the dash, sets the fuel load.</p>""")
    if fail:
        rows = "".join(f"<tr><td>{k}</td><td>{'<span class=bad>departs</span>' if v['departed'] else '<span class=ok>controlled</span>'}</td><td>{v['max_alpha']:.1f}</td><td>{v['max_beta']:.1f}</td><td>{v['max_nz']:.1f}</td><td>{v['max_phi']:.0f}</td></tr>" for k, v in fail.items())
        mr = "".join(f"<tr><td>{k}</td><td>{'yes' if v['landed'] and abs(v['touchdown'].get('sink',0))<4.5 else '<span class=bad>no</span>'}</td><td>{v['max_alpha']:.0f}</td><td>{v['max_nz']:.1f}</td></tr>" for k, v in (fm or {}).items())
        sec("SECTION 9", "Failure cases", f"""<p>Hold cases: trimmed at the condition with light turbulence, sensor noise and a load-factor step at 3 s; fault at 2 s. "Departs" means α &gt; 16°, β &gt; 15°, n<sub>z</sub> &gt; 7 or &lt; −3, or bank &gt; 60°.</p><table><tr><th>Case</th><th>Result</th><th>Peak α °</th><th>Peak β °</th><th>Peak n<sub>z</sub></th><th>Peak bank °</th></tr>{rows}</table>{fig('fail',6,'Peak angle of attack by failure case')}
<h3>Faults in the full mission</h3><table><tr><th>Case</th><th>Lands</th><th>Peak α °</th><th>Peak n<sub>z</sub></th></tr>{mr}</table><p class="note">No fault detection or reconfiguration is modelled; the SAS keeps using the failed sensor. The avionics thread's 3-gyro voting (PR #78) is the mitigation and is not in the loop here.</p>""")
    if mcd or mcl:
        sec("SECTION 10", "Monte-Carlo", f"""{fig('mc',7,'Dispersed runs: dash time above M 1.02, touchdown sink rate and offset','Dispersions per section 2, plus turbulence (light/moderate), wind 0–22 mph, dash altitude 3/4/5 km.')}<ul>{mcs}</ul>""")
    sec("SECTION 11", "Limits of this model", "<ul><li>No flight data validate the model. It checks the control law and the airframe database, not the aircraft.</li><li>Canard and elevon effectiveness above M 1.1, the alpha-dependent pitch-up at M &gt; 0.3 and the engine spool times are ASSUMED.</li><li>I<sub>xz</sub>, ground effect, fuel slosh, flexible modes and inlet unstart are not modelled.</li><li>The autopilot is a test harness, not a flight-qualified guidance law.</li></ul>")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRC-1 Rev F six-DOF simulation</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>{CSS}</style></head><body><main>
<div class="tag">SSRC-1 · FLIGHT SIMULATION</div><h1>Six-DOF flight simulation, Rev F</h1><div class="rule"></div><div class="note">Nonlinear model with the SAS in the loop. US customary units, SI in parentheses where useful.</div>
{''.join(S)}<footer><span class="name">Benny</span> · <span class="cap">{today} · SIXDOF-1</span></footer></main><script id="anim" type="application/json">{json.dumps(anim)}</script><script>{JS}</script></body></html>"""
    out = os.path.join(ROOT, "sixdof", "SSRC1_RevF_SixDOF_Report.html"); open(out, "w").write(html); return out
if __name__ == "__main__": print(build())
