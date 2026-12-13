from common import *
import charts as C
TR = J("layout_trade.json"); TS = J("trade_score.json"); ACD = J("acd_trade.json")
LT = {r["key"]: r for r in TR}; K = TS["keys"]; NM = TS["names"]; W = TS["weights"]; SC = TS["scores"]; TOT = TS["total"]
CAP = 24.9
def f(x, d=2): return f"{x:.{d}f}"
best_per_row = {}
CRIT = [  # (name, unit text, direction, lo, hi, why)
 ("T/D M1.1, 3 km", "thrust ÷ drag", "higher", "Level acceleration through Mach 1.1 at the 3 km test altitude. Boom bars dives, so T/D must exceed 1 with positive excess power."),
 ("T/D M1.1, 5 km", "thrust ÷ drag", "higher", "Same, at the 5 km fallback altitude. Lower weight than 3 km because it is a test option, not the baseline."),
 ("Mass margin (kg)", "lb (kg)", "higher", "Distance under the 24.9 kg (54.9 lb) cap, which keeps 0.1 kg under the 25 kg MTOW."),
 ("Approach speed (kt)", "kt", "lower", "1.3 × trim-limited stall speed at landing mass. Lower is safer on a short runway and kinder to the gear."),
 ("Pitch authority left at 3 g", "fraction of travel", "higher", "Share of the 20° surface travel still free while holding a 3 g pull at M1.1."),
 ("Static-margin miss at M1.1 (pts)", "% MAC", "closer to 0", "Distance of the supersonic static margin from a 40 % MAC target. Too much margin costs trim drag and authority."),
 ("Short-period damping M1.1", "ζ", "higher", "Airframe pitch damping before any SAS. Low values load the SAS."),
 ("Min flutter ratio", "V_f ÷ V_dive", "higher", "Smallest NACA TN 4197 flutter-speed ratio across wing, tail and canard panels at baseline skin thickness."),
 ("Hinge moment at 3 g (N m)", "lbf·in (N·m)", "lower", "Servo torque needed for the control surface at 3 g, M1.1."),
 ("ACD constraint margin (T/W)", "fraction", "higher", "Worst thrust-to-weight margin from the Constraint-Optimization constraint diagram (M1.1, M1.02, 2 g turn)."),
 ("Integration / mfg risk (qual.)", "0–1", "higher", "Judgement score: extra surfaces, inlet and engine integration, build complexity."),
 ("Design maturity (qual.)", "0–1", "higher", "Judgement score: how much of the design is already analysed and how well known the layout is.")]

def exec_summary():
    tot = sorted(TOT.items(), key=lambda kv: -kv[1])
    kp = '<div class="kpi">' + "".join(f'<div><b>{TOT[k]:.3f}</b><span>{C.SHORT[k]}</span></div>' for k in ("C", "D", "R", "A", "B")) + '</div>'
    return sec("summary", "SECTION 0 · SUMMARY", "What was decided, and why",
     f'''<p class="lede">Benny rejected the Rev D wing and tail layout. This study replaces that choice with a scored comparison of five layouts, so the next configuration follows from numbers and not from preference.</p>
     <p><span class="pill">REV A</span><span class="pill am">DRAFT</span> Scores use first-order models for A and B and 3-D Euler CFD corrections for R, C and D (Section 10).</p>
     {kp}
     <p>Weighted scores, 0 to 1 (higher is better). C leads D by 0.032 and R by 0.059. A and B were not CFD-checked and trail by 0.09 or more.</p>
     <ul>
     <li><b>C canard-delta leads</b> at {TOT["C"]:.3f}, then D (engine 0.5 m forward) at {TOT["D"]:.3f} and R (Rev D) at {TOT["R"]:.3f}. C wins {TS["dirichlet_win_frac"]["C"]*100:.0f} % of random-weight trials (R {TS["dirichlet_win_frac"]["R"]*100:.0f} %, D {TS["dirichlet_win_frac"]["D"]*100:.0f} %), {TS["qual_noise_win"]["C"]*100:.0f} % when the two judgement scores move by ±0.2, and every one-at-a-time weight swing.</li>
     <li><b>CFD supports C.</b> Euler drag at M1.1, 3 km: R {lbf(618.5):.0f} lbf (619 N), C {lbf(560.3):.0f} lbf (560 N), D {lbf(555.4):.0f} lbf (555 N). Corrected thrust-to-drag is {TS["rows"]["T/D M1.1, 3 km"]["vals"]["C"]:.2f} for C and {TS["rows"]["T/D M1.1, 3 km"]["vals"]["D"]:.2f} for D, against {TS["rows"]["T/D M1.1, 3 km"]["vals"]["R"]:.2f} for R.</li>
     <li><b>C’s risks are real.</b> Static margin is 3 % at M0.3 and 52 % at M1.1 ({abs(TS["rows"]["Static-margin miss at M1.1 (pts)"]["vals"]["C"]):.1f} points over target). Canard downwash on the wing is an assumed value. C has the lowest maturity score (0.30). The CFD is inviscid.</li>
     <li><b>B tailless delta is out.</b> It has the lowest score ({TOT["B"]:.3f}) because the elevons run out of pitch authority and need {inlbf(LT["B"]["stab"]["H3g_Nm"]):.0f} lbf·in ({LT["B"]["stab"]["H3g_Nm"]:.1f} N·m) at 3 g, 6 to 24 times the other layouts.</li>
     <li><b>Every layout is Dutch-roll unstable at M1.1</b> (ζ from −0.028 to −0.053). A stability augmentation system (SAS) is mandatory whichever layout is chosen.</li>
     </ul>
     {callout("DECISION NEEDED", "The study recommends C, pending Benny’s choice. If schedule and known risk outweigh a 0.059 score lead and about 60 N less drag, keep R. D is the conventional-tail fallback.")}
     <p class="mu">Reading guide: Sections 1–4 set up the problem and method. Section 5 derives the equations. Sections 6–8 give results and robustness. Every concept links to the <a href="wiki/index.html">wiki</a>.</p>''')

def why():
    return sec("why", "SECTION 1 · BACKGROUND", "Why a layout study",
     '''<p>SSRC-1 is a single-engine supersonic RC aircraft for the Boom Supersonic prize. Revision D cut aft-body drag by 235 N at M1.1 and put thrust-to-drag at 1.04 (3 km) and 1.14 (5 km), but it also moved the wing 0.14 m forward and trimmed the fin, and the resulting wing and tail layout was rejected.</p>
     <p>The objection was about method as much as geometry. The layout had been tuned by hand against one drag number. A layout should be chosen by comparing alternatives on every consequence: drag, mass, trim, stability, flutter and risk.</p>
     <p>The trade uses Benny’s <a href="https://github.com/bennygodwinm/constraint-optimization">Constraint-Optimization</a> (ACD) tool for the constraint diagram and sizing margins, and the SSRC models for everything layout-specific.</p>''')

def reqs():
    rows = [("Prize", "$800,000 to the first verified attempt."), ("Speed", "True Mach ≥ 1.0 for ≥ 5 s on each of two flights. Protocol nominally wants indicated Mach ≥ 1.02."),
      ("Mass", "MTOW ≤ 25 kg (55 lb) including fuel and gear. Only fuel may be shed."), ("Propulsion", "Air-breathing only. No rockets, oxidizer or stored high-pressure gas."),
      ("Transonic phase", "From M0.8 to the end of the supersonic segment, altitude may not fall more than 10 m below its peak. Dives disqualify the run."),
      ("Reflight", "Controlled landing, then reflight the same day. Wing, fuselage, empennage, engine and flight computer may not be replaced."),
      ("Control", "Remote pilot with continuous authority. Autopilot is allowed, which permits an SAS.")]
    t = "<table><tr><th>Topic</th><th style='text-align:left'>Requirement</th></tr>" + "".join(f"<tr><td>{a}</td><td style='text-align:left'>{b}</td></tr>" for a, b in rows) + "</table>"
    return sec("requirements", "SECTION 2 · REQUIREMENTS", "Requirements and design point",
     tbl(2, t, "Boom prize rules that drive layout.", "Source: Boom Supersonic prize page, https://boomsupersonic.com/prize, as summarised in the project research note. The full Measurement &amp; Verification Protocol is not public.") +
     '''<h3>Design point</h3><p>Benny set M1.1 as the design point on 2026-12-12, to be flown at 4–5 km. The study scores M1.1 at 3 km and 5 km, and checks M1.02 and a 2 g turn in the constraint diagram.</p>
     <p>The consequence for layout: the airframe must trim and stay controllable from M0.3 (landing) through M1.2, while the aerodynamic centre moves aft by roughly a quarter of the chord. See <a href="wiki/static-stability.html">static stability</a>.</p>
     <div class="kpi"><div><b>M1.1</b><span>design point</span></div><div><b>54.9 lb</b><span>mass cap (24.9 kg)</span></div><div><b>1 × P1000</b><span>JetCat-class turbojet</span></div><div><b>9.2 ft</b><span>fuselage (2.8 m)</span></div></div>''')

def method():
    steps = [("1", "Fix the common parts", "Same engine, fuselage, fin, mass model, drag model and cycle model for every layout."),
             ("2", "Size each layout", "Place the wing root so the subsonic static margin is 10 % (8 % tailless, 3 % canard). Scale component masses with Raymer area and aspect-ratio exponents."),
             ("3", "Evaluate", "Drag with trim drag, thrust at altitude, stability derivatives at M0.3, 0.95, 1.1 and 1.2, flutter, hinge moment, landing."),
             ("4", "Constraint diagram", "Feed CD0, K1, CLmax, masses and thrust lapse to the ACD tool for each layout."),
             ("5", "Score", "Normalise each criterion to 0–1, weight, sum. Test the ranking against random weights."),
             ("6", "Check with CFD", "3-D Euler CFD on R, C and D corrects the model thrust-to-drag. A and B stay uncorrected.")]
    t = "<table><tr><th>#</th><th style='text-align:left'>Step</th><th style='text-align:left'>What happens</th></tr>" + "".join(f"<tr><td>{a}</td><td style='text-align:left'>{b}</td><td style='text-align:left'>{c}</td></tr>" for a, b, c in steps) + "</table>"
    return sec("method", "SECTION 3 · METHOD", "Method and fairness rules",
     f'''<p>Each layout gets the same treatment. The trade is only as good as that equality, so the rules are explicit.</p>{tbl(3, t, "Study pipeline.", "Source: LAYOUT_TRADE.md and layout_trade.py in the SSRC-Design-Buildup repository.")}
     <h3>Known first-order simplifications</h3>
     <ul><li>No sweep credit on wave drag. This slightly favours the straight-trailing-edge A and D layouts over deltas.</li>
     <li>Canard upwash (+10 %) and elevon effectiveness (τ = 0.5, 0.85 transonic) are assumed values, not measured.</li>
     <li>The ACD tool’s own layout multipliers are subsonic-transport placeholders, so they are not used. ACD supplies the constraint solver only.</li>
     <li>Two criteria (integration risk, maturity) are judgement scores. They carry 16 % of the weight, and Section 8 tests them.</li></ul>
     <p>Tool background: <a href="wiki/constraint-analysis.html">constraint analysis</a>, <a href="wiki/scoring.html">scoring methods</a>.</p>''')

def candidates():
    G = {k: LT[k]["geom"] for k in K}
    taper = {"R": 0.17, "A": 0.25, "B": 0.10, "C": 0.10, "D": 0.25}; tail_ar = {"R": 1.8, "A": 2.2, "D": 2.2}
    svgs = "".join(f'<div>{C.planform(k, G[k], taper=taper[k], tail_ar=tail_ar.get(k), xcg=LT[k]["x_cg"])}</div>' for k in K)
    grid = f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:6px">{svgs}</div>'
    rows = ["wing_area", "span", "ar", "cr", "wing_x_le", "htail_area", "tail_arm"]
    def cell(k, key):
        v = G[k][key]
        if v is None or v == 0: return "–"
        if key in ("wing_area", "htail_area"): return f"{ft2(v):.2f} ft² ({v:.3f} m²)"
        if key == "ar": return f"{v:.1f}"
        return f"{ft(v):.2f} ft ({v:.2f} m)"
    lab = {"wing_area": "Wing area", "span": "Span", "ar": "Aspect ratio", "cr": "Root chord", "wing_x_le": "Wing root LE, from nose", "htail_area": "Tail area", "tail_arm": "Tail arm"}
    t = "<table><tr><th></th>" + "".join(f"<th>{k}</th>" for k in K) + "</tr>" + "".join(f"<tr><td>{lab[r]}</td>" + "".join(f"<td>{cell(k, r)}</td>" for k in K) + "</tr>" for r in rows)
    t += "<tr><td>Wing loading at takeoff</td>" + "".join(f"<td>{G[k]['wing_load_psf']:.1f} psf</td>" for k in K) + "</tr>"
    t += "<tr><td>Mass</td>" + "".join(f"<td>{lb(LT[k]['mass']):.1f} lb ({LT[k]['mass']:.2f} kg)</td>" for k in K) + "</tr>"
    t += "<tr><td>CG from nose</td>" + "".join(f"<td>{ft(LT[k]['x_cg']):.2f} ft ({LT[k]['x_cg']:.2f} m)</td>" for k in K) + "</tr></table>"
    desc = [("R", "Rev D. Clipped delta wing and an all-moving aft tail. The reference: the most analysed layout and the one Benny rejected."),
            ("A", "Larger trapezoid wing (F-104 and missile style) with a small aft tail. Lower wing loading, higher aspect ratio, more tail arm."),
            ("B", "Tailless delta. Elevons only. Fewest parts and lightest, but one surface must trim, pitch and roll."),
            ("C", "Canard-delta. A small forward surface and a large delta. Canard lifts in trim, so it adds lift instead of subtracting it. Relaxed static margin (3 %)."),
            ("D", "A with the engine 0.5 m (1.6 ft) forward. Moves the CG forward and lengthens the tail arm to 0.83 m. Aft-body CFD was re-run for this case.")]
    d = "<ul>" + "".join(f"<li><b>{k}.</b> {t}</li>" for k, t in desc) + "</ul>"
    return sec("candidates", "SECTION 4 · CANDIDATES", "The five layouts",
     d + fig(4, grid, "Planform of each layout, top view, nose left. Amber dashed box: engine position. Red dot: CG.", "Source: layout_trade.json geometry. Fuselage outline schematic. Tail tapers: R 0.30, A and D 0.30. Wing taper R 0.17 (inferred from planform), A and D 0.25, B and C 0.10.") +
     tbl(4, t, "Layout geometry and mass.", "Mass is roll-up plus flutter-driven additions. Cap 54.9 lb (24.9 kg). Source: layout_trade.json.") +
     '<p>Concepts and flying examples are on the <a href="wiki/layouts.html">layouts wiki page</a>.</p>')

def equations():
    b = []
    b.append("<p>These are the relations behind the scores. Symbols are defined where they first appear. Each has a <a href='wiki/index.html'>wiki page</a> with derivation context and an interactive.</p>")
    b.append("<h3>5.1 Atmosphere and dynamic pressure</h3>")
    b.append(step("Dynamic pressure", r"q=\frac{1}{2}\rho V^2=\frac{1}{2}\gamma\,p\,M^2"))
    b.append(step("At 3 km, M1.1 (ISA: a = 328.6 m/s, ρ = 0.909 kg/m³)", r"V=M\,a=1.1\times1078\,\mathrm{ft/s}=1186\,\mathrm{ft/s}\;\;(361\,\mathrm{m/s})"))
    b.append(step("", r"q=\frac{1}{2}(0.909)(361.4)^2=59{,}370\,\mathrm{Pa}=1240\,\mathrm{psf}"))
    b.append("<h3>5.2 Thrust-to-drag and the constraint diagram</h3><p>Level flight at constant speed needs thrust equal to drag. The study scores margin as T/D. The ACD tool uses the Mattingly master equation:</p>")
    b.append(step("Constraint (level, unaccelerated, load factor n)", r"\frac{T_{SL}}{W_{TO}}=\frac{\beta}{\alpha}\left[K_1\frac{n^2\beta}{q}\frac{W_{TO}}{S}+\frac{C_{D0}\,q}{\beta\,(W_{TO}/S)}\right]"))
    b.append(step("Drag polar behind it", r"C_D=C_{D0}+K_1C_L^2,\qquad C_L=\frac{n\beta W_{TO}}{qS}"))
    b.append(step("Approach (stall) limit on wing loading", r"\frac{W}{S}\le\frac{1}{2}\rho V_s^2\,C_{L,\max}"))
    b.append("<p>Worked check, layout R at M1.1, 3 km, n = 1, β = 0.9 and thrust lapse α = 0.868 (= 955 N installed ÷ 1100 N static):</p>")
    b.append(step("Parasite term", r"\frac{C_{D0}\,q}{\beta (W/S)}=\frac{0.0905\times59{,}370}{0.9\times1397}=4.27"))
    b.append(step("Induced term", r"K_1\frac{\beta}{q}\frac{W}{S}=0.2539\times\frac{0.9\times1397}{59{,}370}=0.0054"))
    b.append(step("Sum, then lapse factor", r"\frac{T_{SL}}{W}=\frac{0.9}{0.868}\,(4.27+0.0054)=4.43"))
    b.append("<p>The ACD tool reports 4.90 for the same case. The hand check is 10 % lower; the ACD tool applies its own throttle-ratio and lapse convention, and the difference has not been traced. The ranking uses the ACD value, which is the same tool for all five layouts. See Section 9.</p>")
    b.append("<h3>5.3 Wave drag and the area rule</h3>")
    b.append(step("Slender-body (von Kármán–Ward) wave drag from the cross-section area distribution S(x)", r"\frac{D_w}{q}=-\frac{1}{2\pi}\int_0^{l}\!\!\int_0^{l}S''(x)\,S''(\xi)\,\ln|x-\xi|\,dx\,d\xi"))
    b.append(step("Sears–Haack body, minimum for a given volume V and length l", r"\frac{D_w}{q}=\frac{9\pi}{2}\left(\frac{S_{\max}}{l}\right)^2=\frac{128\,V^2}{\pi\,l^4}"))
    b.append(step("Fourier form, with x = (l/2)(1 − cos θ) and S = Σ Aₙ sin nθ", r"\frac{D_w}{q}=\frac{6\pi}{l^2}\sum_{n=1}^{\infty}n\,A_n^2"))
    b.append("<p>The Fourier form is checked here against the Sears–Haack closed form (14.137 for l = 1, S<sub>max</sub> = 1; a numeric double integral gives 14.136). Truncating the series under-predicts blunt closures. That is the solver error the CFD found in Rev B, where boat-tail drag was 4× low.</p>")
    b.append("<h3>5.4 Static stability and trim</h3>")
    b.append(step("Static margin (positive = stable)", r"\mathrm{SM}=-\frac{C_{m\alpha}}{C_{L\alpha}}=\frac{x_{ac}-x_{cg}}{\bar c}"))
    b.append(step("Pitch moment about the CG, wing-body plus a control surface (tail, canard or elevon)", r"C_m=C_{m0}+C_{m\alpha}\,\alpha+C_{m\delta}\,\delta"))
    b.append(step("Level trim at a given C_L: two equations, two unknowns", r"\begin{pmatrix}C_{L\alpha}&C_{L\delta}\\C_{m\alpha}&C_{m\delta}\end{pmatrix}\begin{pmatrix}\alpha\\\delta\end{pmatrix}=\begin{pmatrix}C_L\\0\end{pmatrix}"))
    b.append(step("Trim drag from the surface lift L_s on its span b_s (e = 0.7)", r"D_{trim}=\frac{L_s^2}{q\,\pi\,b_s^2\,e}"))
    b.append(step("Control surface lever arm and effectiveness", r"C_{m\delta}=-C_{L\delta}\,\frac{x_s-x_{cg}}{\bar c}"))
    b.append("<h3>5.5 Dynamic stability</h3>")
    b.append(step("Short period, from the 2×2 pitch system with Z_α, M_α, M_q", r"A_{sp}=\begin{pmatrix}Z_\alpha&1\\M_\alpha&M_q\end{pmatrix},\qquad \omega_{sp}=\sqrt{|\det A_{sp}|},\quad\zeta_{sp}=-\frac{\mathrm{tr}A_{sp}}{2\,\omega_{sp}}"))
    b.append(step("Pitch derivatives, dimensional", r"M_\alpha=\frac{q S \bar c\,C_{m\alpha}}{I_{yy}},\quad M_q=\frac{q S \bar c^2\,C_{mq}}{2V\,I_{yy}},\quad Z_\alpha=-\frac{q S\,C_{L\alpha}}{m V}"))
    b.append(step("Weathercock stiffness and the Dutch-roll frequency", r"N_\beta=\frac{q S b\,C_{n\beta}}{I_{zz}},\qquad \omega_{DR}\approx\sqrt{N_\beta}"))
    b.append(step("SAS rate feedback adds damping", r"\zeta_{aug}=\zeta+\frac{K_q\,|C_{m\delta}|\,qS\bar c/I_{yy}}{2\,\omega_n}"))
    b.append("<h3>5.6 Approach speed and hinge moment</h3>")
    b.append(step("Stall and approach speed", r"V_s=\sqrt{\frac{2\,m\,g}{\rho\,S\,C_{L,\max}}},\qquad V_{app}=1.3\,V_s"))
    b.append(step("Layout R: m = 21.1 kg, S = 0.17 m², C_Lmax = 1.30, ρ = 1.225 kg/m³", r"V_s=\sqrt{\frac{2(206.7\,\mathrm{N})}{1.225\times0.17\times1.30}}=39.1\,\mathrm{m/s}=76.0\,\mathrm{kt},\quad V_{app}=98.7\,\mathrm{kt}"))
    b.append(step("All-moving surface, hinge at 40 % chord, centre of pressure at 45 %", r"H=q\,\frac{S_s}{2}\,C_{L\alpha,s}\,\alpha_s\,(0.45-0.40)\,\bar c_s"))
    b.append("<h3>5.7 Flutter screen</h3>")
    b.append(step("NACA TN 4197 (Martin 1958) flutter speed of a panel; AR panel aspect ratio, λ taper, p static pressure", r"V_f=a\sqrt{\frac{G_E}{\dfrac{1.337\,AR^3\,p\,(\lambda+1)}{2\,(AR+2)\,(t/c)^3}}}"))
    b.append(step("Effective shear modulus of a sandwich skin, with 0.8 knock-down", r"G_E=0.8\cdot\frac{8}{3}\,G_{skin}\,\frac{t_s}{h},\qquad G_{skin}=\frac{E}{2(1+\nu)}=26.9\,\mathrm{GPa}"))
    b.append("<p>Flutter ratio = V<sub>f</sub> ÷ V<sub>dive</sub> at M1.3 (3 km) and M1.2 (sea level), lowest of the two. This is a screen, not an analysis. It ignores the transonic dip and needs a ground vibration test.</p>")
    return sec("equations", "SECTION 5 · GOVERNING EQUATIONS", "Governing equations with worked steps", "".join(b))

def criteria():
    rows = ""
    for i, (n, u, d, why) in enumerate(CRIT):
        rw = TS["rows"][n]; rows += f"<tr><td>{n}</td><td>{W[i]*100:.1f}%</td><td>{rw['lo']:g} → {rw['hi']:g}</td><td style='text-align:left'>{why}</td></tr>"
    t = f"<table><tr><th>Criterion</th><th>Weight</th><th>0 → 1 anchors</th><th style='text-align:left'>Why it matters</th></tr>{rows}</table>"
    wsvg = C.hbars([n for n in NM], [w*100 for w in W], "weight, % of total", fmtf="{:.1f}%", xmax=15)
    return sec("criteria", "SECTION 6 · CRITERIA", "Scoring criteria and weights",
     "<p>Twelve criteria, each normalised to 0–1 by linear anchors and clipped. Weights sum to 1.</p>" +
     step("Normalised score for criterion i, layout k", r"s_{ik}=\mathrm{clip}\!\left(\frac{v_{ik}-lo_i}{hi_i-lo_i},\,0,\,1\right)") + step("Total", r"S_k=\sum_{i=1}^{12}w_i\,s_{ik}") +
     fig(6, wsvg, "Criterion weights. Performance 18.8 %, mass and landing 20.8 %, stability, structure and ACD 43.8 %, risk and maturity 16.7 %.", "Source: trade_score.json. Weights as set in the study; reasons in TBL 6.1 are this report’s reading.") +
     tbl(6, t, "Criteria, weights, anchors and rationale.", "Anchors for ‘lower is better’ criteria are reversed (hi &lt; lo). Mass margin and hinge-moment anchors are scored in SI: 0 to 0.9 kg and 15 to 0 N·m."))

def results():
    b = []
    # heat table
    t = "<table><tr><th>Criterion</th><th>w</th>" + "".join(f"<th>{k}</th>" for k in K) + "</tr>"
    for i, n in enumerate(NM):
        rw = TS["rows"][n]; vals = rw["vals"]
        def fm(k):
            v = vals[k]
            if "Mass margin" in n: return f"{lb(v):.2f} lb"
            if "Hinge" in n: return f"{inlbf(v):.1f} lbf·in"
            if "Approach" in n: return f"{v:.1f} kt"
            if "Static" in n: return f"{abs(v):.1f} pts"
            if "qual" in n: return f"{v:.2f}"
            return f"{v:.3f}" if "damping" in n or "ACD" in n else f"{v:.2f}"
        best = max(range(5), key=lambda j: SC[i][j])
        cells = "".join(f'<td class="{"best" if j == best else ""}" style="background:color-mix(in srgb,var(--bf) {SC[i][j]*30:.0f}%,transparent)" title="score {SC[i][j]:.2f}">{fm(k)}</td>' for j, k in enumerate(K))
        t += f"<tr><td>{n}</td><td>{W[i]*100:.0f}%</td>{cells}</tr>"
    t += '<tr class="tot"><td>Weighted score</td><td>100%</td>' + "".join(f'<td class="{"best" if TOT[k]==max(TOT.values()) else ""}">{TOT[k]:.3f}</td>' for k in K) + "</tr></table>"
    b.append(tbl(7, t, "Score matrix. Raw values; shading shows the normalised score; amber marks the best layout per row.", "Source: trade_score.json, layout_trade.json. Mass margin in lb (1 kg = 2.205 lb). Hinge moment in lbf·in (1 N·m = 8.85 lbf·in)."))
    b.append(fig(7, C.stacked_h(K, NM, W, SC, TOT), "Weighted score built up criterion by criterion. Each bar segment is w × s; colours group the twelve criteria into four families.",
       "Source: trade_score.json. Axis truncated at 0.8."))
    b.append("<h3>7.1 Performance</h3>")
    ser = {k: [LT[k]["perf"]["3000_1.1"], TS["rows"]["T/D M1.1, 3 km"]["vals"][k], LT[k]["perf"]["5000_1.1"], TS["rows"]["T/D M1.1, 5 km"]["vals"][k]] for k in K}
    b.append(fig(7, C.grouped_bars(["M1.1, 3 km|model", "M1.1, 3 km|CFD-corrected", "M1.1, 5 km|model", "M1.1, 5 km|CFD-corrected"], ser, "thrust ÷ drag", "T/D", ymin=0.8, ymax=1.35) + C.legend(K),
       "Thrust-to-drag including trim drag, from the model and after the 3-D CFD correction. Above 1.0 the aircraft accelerates. A and B are not CFD-corrected.", "Source: layout_trade.json (model), trade_score.json (corrected). Correction: drag<sub>k</sub> = model drag of R + (CFD<sub>k</sub> − CFD<sub>R</sub>); 5 km scaled by dynamic-pressure ratio. Scores use the corrected values."))
    tdv = TS["rows"]["T/D M1.1, 3 km"]["vals"]
    b.append(f"<p>The model alone gave a 5 % spread (D 1.10, R 1.04). The CFD widens it: C ({tdv['C']:.2f}) and D ({tdv['D']:.2f}) are about 7 % above R ({tdv['R']:.2f}), because the CFD finds smaller fin and horizontal-surface drag for them (C −58 N, D −63 N against R). Altitude still matters as much as layout: 5 km adds about 0.10.</p>")
    b.append("<p>Where the saving comes from: body drag is 426 N for R, 410 N for C and 387 N for D (D’s aft body is shorter because the engine sits 0.5 m forward). Fin drag falls from 108 N (R) to 84 N and 83 N. Details in Section 10.</p>")
    b.append("<h3>7.2 Mass and landing</h3>")
    b.append(fig(7, C.hbars([C.SHORT[k] for k in K], [lb(LT[k]["margin"]) for k in K], "margin under 54.9 lb cap, lb", colors=[C.KC[k] for k in K], fmtf="{:.2f} lb", xmax=2.2),
       "Mass margin under the 24.9 kg cap. D has the least margin (0.76 lb, 0.35 kg).", "Source: layout_trade.json; includes flutter-driven skin additions (none needed)."))
    b.append(fig(7, C.hbars([C.SHORT[k] for k in K], [LT[k]["landing"]["Vapp_kt"] for k in K], "approach speed 1.3 V_s at landing mass, kt", colors=[C.KC[k] for k in K], fmtf="{:.1f} kt", xmax=115),
       "Approach speed. The canard and tailless layouts land 10 to 11 kt slower than R because wing loading is lower (20 and 17 psf against 29).", "Trim-limited C_Lmax: R 1.30, A 1.20, B 0.91, C 1.13, D 1.20. B is limited by elevon authority, not by the wing."))
    b.append("<h3>7.3 Stability and control</h3>")
    ser = {k: [LT[k]["stab"][m]["SM"] for m in ("0.3", "0.95", "1.1", "1.2")] for k in K}
    b.append(fig(7, C.lines([0.3, 0.95, 1.1, 1.2], ser, "Mach", "static margin, % MAC", "SM vs Mach", ymin=0, ymax=60, xmin=0.2, xmax=1.3, hlines=[(40, "40 % target at M1.1")], xfmt=lambda v: f"{v:g}") + C.legend(K),
       "Static margin against Mach. Between M0.3 and M1.2 the margin grows by 35 to 55 points MAC as the aerodynamic centre moves aft.", "Source: layout_trade.json. Subsonic point set at 10 % (B 8 %, C 3 %) by wing placement. M0.3 sea level; others 3 km."))
    b.append("<p>The shift is the main stability problem. At M0.3 the canard C sits at 3 % margin, almost neutral. By M1.1 it is at 51.6 %, 12 points over the target and the largest of any layout. That large margin costs pitch authority and trim drag. R, A and D end between 43 and 44 %. B ends at 37.6 %.</p>")
    zs = {k: [LT[k]["stab"]["1.1"]["sp_zeta"]] for k in K}
    b.append(fig(7, C.grouped_bars(["short period ζ", "Dutch roll ζ"], {k: [LT[k]["stab"]["1.1"]["sp_zeta"], LT[k]["stab"]["1.1"]["dr_zeta"]] for k in K}, "damping ratio at M1.1, 3 km", "damping", ymin=-0.1, ymax=0.2) + C.legend(K),
       "Damping ratios at M1.1. Dutch roll is negative for every layout: all need a yaw damper.", "Source: layout_trade.json. Short period from the 2×2 pitch model; Dutch roll from the 4×4 lateral model with a single central fin."))
    b.append("<p>D has the most negative Dutch-roll damping (−0.053 against −0.028). The cause was not traced; D is the only layout whose CG moved (1.86 m against 1.96 m). Every value is unstable, so the practical requirement is the same: a yaw damper.</p>")
    b.append(fig(7, C.hbars([C.SHORT[k] for k in K], [inlbf(LT[k]["stab"]["H3g_Nm"]) for k in K], "hinge moment at 3 g, M1.1, lbf·in", colors=[C.KC[k] for k in K], fmtf="{:.1f}", xmax=130),
       "Hinge moment at 3 g. B needs 120 lbf·in (13.5 N·m), 6 times R’s 20 lbf·in (2.3 N·m). The canard needs 5 lbf·in (0.57 N·m).", "Source: layout_trade.json. All-moving surfaces hinged at 40 % chord; elevon uses an assumed hinge coefficient −0.45."))
    b.append("<p>Pitch authority left at 3 g is 94 to 96 % for R, A, C and D, and 74 % for B (it uses 26 % of its travel). B also has a trim-limited C<sub>L,max</sub> of 0.91 against 1.2–1.3.</p>")
    b.append("<h3>7.4 Structures and constraint margin</h3>")
    b.append(fig(7, C.hbars([C.SHORT[k] for k in K], [LT[k]["flutter"]["min_ratio"] for k in K], "minimum flutter ratio V_f / V_dive", colors=[C.KC[k] for k in K], fmtf="{:.2f}", xmax=3.6),
       "Flutter ratio at baseline skin thickness (0.026 in, 0.66 mm). A and D’s larger, thinner wing falls to 1.87.", "Required ≥ 1.30 in this study (the fin screen elsewhere uses 1.15). No layout needed added skin: 0.2–0.32 mm per face meets the requirement."))
    b.append(fig(7, C.hbars([C.SHORT[k] for k in K], [-ACD[k]["min_tw_margin"] for k in K], "T/W shortfall at the worst constraint (2 g turn, M1.1, 3 km); smaller is better", colors=[C.KC[k] for k in K], fmtf="{:.3f}", xmax=0.07),
       "Constraint-diagram shortfall from the ACD tool. All five layouts are short of thrust at the 2 g turn, and the M1.1 cruise point is short too; D is closest to closing (0.019).", "Source: acd_trade.json. Worst-constraint margin is the 2 g turn at M1.1: −0.059 (R), −0.055 (A), −0.059 (B), −0.035 (C), −0.019 (D). At the M1.1 cruise constraint alone: −0.056, −0.052, −0.054, −0.031, −0.016."))
    b.append("<p>That every layout is short means M1.1 at 3 km sits just beyond the constraint boundary for this engine. It matches the T/D values near 1.05 and is why the test altitude is 4–5 km.</p>")
    return sec("results", "SECTION 7 · RESULTS", "Results", "".join(b))

def sensitivity():
    dw = TS["dirichlet_win_frac"]; qn = TS["qual_noise_win"]
    ser = {k: [dw[k]*100, qn[k]*100] for k in K}
    oat = TS["oat_winner"]; flips = {}
    for key, w in oat.items(): flips.setdefault(w, []).append(key)
    t = "<table><tr><th>Winner</th><th>#</th><th style='text-align:left'>Cases</th></tr>" + "".join(f"<tr><td>{w}</td><td>{len(v)}</td><td style='text-align:left'>{'; '.join(v)}</td></tr>" for w, v in sorted(flips.items(), key=lambda kv: -len(kv[1]))) + "</table>"
    return sec("sensitivity", "SECTION 8 · SENSITIVITY", "How robust is the ranking?",
     "<p>Three tests.</p><ol><li><b>Random weights.</b> 20,000 weight vectors from a Dirichlet distribution (concentration 2), centred on the base weights. Count how often each layout wins.</li><li><b>Judgement noise.</b> The two qualitative scores move by ±0.2 (uniform) over 5,000 trials, base weights kept.</li><li><b>One at a time.</b> Each weight doubled or halved, renormalised.</li></ol>" +
     step("Win fraction", r"P_k=\frac{1}{N}\sum_{j=1}^{N}\mathbb{1}\left[k=\arg\max_{k'}\;\mathbf{w}_j\cdot\mathbf{s}_{k'}\right],\qquad \mathbf{w}_j\sim\mathrm{Dirichlet}(2\,\mathbf{1})") +
     fig(8, C.grouped_bars(["random weights|(20,000)", "judgement noise|±0.2 (5,000)"], ser, "share of trials won, %", "wins", ymin=0, ymax=60) + C.legend(K),
         "Win share by test, after the CFD correction. C leads in both: 58 % of random-weight trials and 95 % when the judgement scores move.", "Source: trade_score.json. A and B win under 0.3 % of trials in both tests.") +
     "<p>Reading: after the CFD correction C’s lead no longer depends on the weights. It wins every one-at-a-time swing, and the qualitative scores that favour R (maturity 0.8, integration 0.6) cannot overturn it unless they dominate. R still takes 24 % of random-weight trials, almost all with a heavy maturity or integration weight. D takes 18 % and A and B under 1 %.</p>" +
     tbl(8, t, "Winner under each one-at-a-time weight change (24 cases).", "C wins all 24 cases after the CFD correction.") +
     '<p>Try the weights yourself: <a href="wiki/scoring.html">interactive scoring page</a>.</p>')

def reco():
    t = TS["total"]
    return sec("recommendation", "SECTION 9 · RECOMMENDATION", "Recommendation and open items",
     f'''<div class="callout"><b class="k">RECOMMENDATION · PENDING BENNY’S CHOICE</b>Adopt layout C, the canard-delta, as the SSRC-1 configuration. It scores {t["C"]:.3f} against {t["D"]:.3f} for D and {t["R"]:.3f} for R, wins {TS["dirichlet_win_frac"]["C"]*100:.0f} % of random-weight trials, and has the lowest CFD drag ({lbf(560.3):.0f} lbf, 560 N).</div>
     <h3>What the study supports</h3><ul>
     <li><b>Drop A and B.</b> A is dominated by D (same wing, engine moved forward). B fails on authority and hinge load. Neither was CFD-checked, and both trail by 0.09 or more.</li>
     <li><b>C over D and R.</b> C’s lead survives every weight test. D is the conventional-tail fallback (0.693) and R remains the schedule-safe option.</li>
     <li><b>Plan for an SAS on every layout.</b> Dutch roll is unstable in all five. Budget the yaw damper now.</li></ul>
     <h3>What C costs</h3>
     <div class="tw"><table><tr><th>Layout</th><th style="text-align:left">Choose it if</th><th style="text-align:left">What you accept</th></tr>
     <tr><td>C</td><td style="text-align:left">Transonic performance and low landing speed matter most.</td><td style="text-align:left">3 % static margin at M0.3 needs a fast, redundant SAS; 51.6 % at M1.1 (12 points over target). Canard downwash on the wing is assumed. Lowest maturity (0.30). Inviscid CFD only.</td></tr>
     <tr><td>D</td><td style="text-align:left">You want a conventional tail with CFD drag within 5 N of C.</td><td style="text-align:left">Least mass margin (0.76 lb, 0.35 kg). Flutter ratio 1.87. Worst Dutch-roll damping (−0.053).</td></tr>
     <tr><td>R</td><td style="text-align:left">Schedule and known risk outweigh a 0.059 score gap.</td><td style="text-align:left">58 N (13 lbf) more drag than C, highest approach speed (98.7 kt), and a layout Benny rejected.</td></tr></table></div>
     <h3>Open items</h3><ul><li><b>Benny’s choice</b> of C, D or R.</li><li>Replace the assumed canard downwash and elevon effectiveness with panel-method or CFD values, and run a viscous CFD on C.</li><li>Check C’s stability across the transonic range: static margin goes from 3 % to 52 %, and the SAS must cover it.</li><li>Trace the 10 % gap between the hand constraint check and the ACD output.</li><li>Run a full flutter analysis for the chosen layout; the TN 4197 screen is not enough.</li><li>Re-score with Benny’s own weights. The weights here were set by the study.</li></ul>''')

def cfd():
    cf = TS["cfd_total_N"]; rows = [("R Rev D", 618.5, 425.9, 108.3, 84.4), ("C canard-delta", 560.3, 410.5, 83.8, 66.0), ("D trapezoid, engine fwd", 555.4, 387.5, 83.2, 84.7)]
    t = "<table><tr><th>Layout</th><th>Total</th><th>Body</th><th>Fin</th><th>Horizontal surface</th><th>vs R</th></tr>" + "".join(f"<tr><td>{n}</td><td>{lbf(a):.0f} lbf ({a+0.01:.0f} N)</td><td>{b:.0f} N</td><td>{c:.0f} N</td><td>{d:.0f} N</td><td>{a-618.5:+.0f} N</td></tr>" for n, a, b, c, d in rows) + "</table>"
    old = {"R": 0.666, "A": 0.631, "B": 0.585, "C": 0.678, "D": 0.671}
    t2 = "<table><tr><th></th>" + "".join(f"<th>{k}</th>" for k in K) + "</tr><tr><td>Model drag only</td>" + "".join(f"<td>{old[k]:.3f}</td>" for k in K) + "</tr><tr class='tot'><td>CFD-corrected</td>" + "".join(f"<td class='{'best' if k=='C' else ''}'>{TOT[k]:.3f}</td>" for k in K) + "</tr><tr><td>Random-weight wins</td>" + "".join(f"<td>{TS['dirichlet_win_frac'][k]*100:.1f}%</td>" for k in K) + "</tr><tr><td>Wins, judgement ±0.2</td>" + "".join(f"<td>{TS['qual_noise_win'][k]*100:.1f}%</td>" for k in K) + "</tr></table>"
    svg = C.grouped_bars(["body", "fin", "horizontal|surface"], {"R": [425.9, 108.3, 84.4], "C": [410.5, 83.8, 66.0], "D": [387.5, 83.2, 84.7]}, "drag, N (1 lbf = 4.45 N)", "CFD drag components", ymin=0, ymax=480) + C.legend("RCD")
    return sec("cfd", "SECTION 10 · CFD", "3-D CFD results",
     "<p><span class='pill'>REV A</span>3-D Euler CFD (inviscid) of the three finalists at M1.1, 3 km, on the same 12.5 mm mesh as Rev D. Drag is reported for the body, the fin and the horizontal surface (canard for C, tail for R and D).</p>" +
     tbl(10, t, "CFD drag at M1.1, 3 km.", "Source: analysis/cfd3d_runs.json (runs revD_L3, tradeC, tradeD). Inviscid, so skin friction is not in these numbers.") +
     fig(10, svg, "CFD drag by component. C and D cut fin drag by about 25 N (92 lbf per 100 N …)".replace(" (92 lbf per 100 N …)", "") + " and C also cuts horizontal-surface drag by 18 N.", "Source: cfd3d_runs.json.") +
     "<h3>10.1 How the CFD enters the scores</h3><p>Only the thrust-to-drag criteria change. Each layout’s drag is the model drag of R plus the CFD difference from R:</p>" +
     step("CFD correction", r"D_k=D_{R,\mathrm{model}}+\left(D_{k,\mathrm{CFD}}-D_{R,\mathrm{CFD}}\right)") +
     "<p>At 5 km the difference is scaled by the dynamic-pressure ratio. A and B have no CFD and keep their model values. C and D move up, because their CFD drag is 58 N and 63 N below R’s.</p>" +
     tbl(10, t2, "Weighted scores before and after the CFD correction.", "Source: trade_score.json; earlier scores from the first-order study. Corrected T/D at 3 km: R 1.04, C 1.12, D 1.12.") +
     "<h3>10.2 Reading the CFD</h3><ul><li>C and D are within 5 N of each other. The CFD cannot separate them; the scores do, through C’s better stability, mass and approach numbers weighed against its risk scores.</li><li>R’s fin and horizontal surface cost 192 N between them. C needs 150 N and D 168 N.</li><li><b>Limits:</b> Euler only (inviscid), one Mach number and altitude, and no CFD for A or B. Static margin and downwash for C are model assumptions.</li></ul>")

def limits():
    src = [("Mattingly, J. D., Heiser, W. H., Pratt, D. T. <i>Aircraft Engine Design</i>, 2nd ed., AIAA, 2002. Constraint analysis; turbojet lapse.", ""),
      ("Raymer, D. P. <i>Aircraft Design: A Conceptual Approach</i>, AIAA. Mass-estimation exponents; wing and tail sizing.", ""),
      ("Martin, D. J. “Summary of Flutter Experiences as a Guide to the Preliminary Design of Lifting Surfaces on Missiles.” NACA TN 4197, 1958.", ""),
      ("Whitcomb, R. T. “A Study of the Zero-Lift Drag-Rise Characteristics of Wing-Body Combinations Near the Speed of Sound.” NACA RM L52H08, 1952.", ""),
      ("Jones, R. T. “Theory of Wing-Body Drag at Supersonic Speeds.” NACA Report 1284, 1956.", ""),
      ("Sears, W. R. “On Projectiles of Minimum Wave Drag.” Q. Appl. Math. 4, 1947; Haack, W. 1941.", ""),
      ("Boom Supersonic. Boom Prize rules. https://boomsupersonic.com/prize", ""),
      ("Benny Godwin M. Constraint-Optimization (ACD). https://github.com/bennygodwinm/constraint-optimization", ""),
      ("SSRC-Design-Buildup repository: layout_trade.py, trade_score.py, acd_trade.py, layout_study.py and their JSON outputs, branch claude/project-thread-men1xh.", "")]
    return sec("limits", "SECTION 11 · LIMITS AND SOURCES", "Assumptions, limitations and sources",
     '''<h3>Limitations</h3><ul><li>A and B use the Rev D fuselage CFD table with a scaled wing increment, not their own CFD. C’s wing is 47 % larger and B’s 76 % larger, so their wing-body interference is scaled, not computed. R, C and D are CFD-corrected (inviscid).</li>
     <li>Static margin at M1.1 uses the model’s own aerodynamic-centre shift. Slender-body and panel methods disagree by several points near M1.</li>
     <li>Engine thrust versus Mach is a cycle-model prediction; no hobby-turbojet flight data exist at M1.</li>
     <li>The 40 % MAC supersonic margin target is a design choice, not a requirement.</li>
     <li>Weights and criteria were set in the trade study; this report documents them, it did not choose them.</li></ul>
     <h3>Sources</h3><ol>''' + "".join(f"<li>{s}</li>" for s, _ in src) + "</ol><p class='mu'>Photographs on wiki pages are public domain or openly licensed, credited in captions via Wikimedia Commons.</p>")

def build():
    body = f'<div class="tag">SSRC-1 · LAYOUT TRADE STUDY</div><h1>Wing and tail layout: what we chose and why</h1><p class="mu"><span class="pill">REV A</span><span class="pill am">DRAFT</span> <span class="mono">{DATE}</span></p>'
    body += exec_summary() + why() + reqs() + method() + candidates() + equations() + criteria() + results() + sensitivity() + reco() + cfd() + limits()
    toc = [("g", "Report"), ("summary", "0 Summary"), ("why", "1 Background"), ("requirements", "2 Requirements"), ("method", "3 Method"), ("candidates", "4 Candidates"), ("equations", "5 Equations"),
           ("criteria", "6 Criteria"), ("results", "7 Results"), ("sensitivity", "8 Sensitivity"), ("recommendation", "9 Recommendation"), ("cfd", "10 CFD results"), ("limits", "11 Limits and sources"),
           ("g", "Wiki"), ("wiki/index.html", "Wiki index")]
    toc = [(("../" if False else "") + a, b) for a, b in toc]
    html = page("Layout trade study", body, 0, "report", toc=[t if t[0] != "wiki/index.html" else t for t in toc])
    return html
