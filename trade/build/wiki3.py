from wiki2 import *
TS = J("trade_score.json")
def p_trim():
    TR = {r["key"]: r for r in J("layout_trade.json")}
    b = '''<p class="lede">Trim means the moments balance at a given lift. With a fixed CG, two unknowns set it: angle of attack and control deflection. The layout decides how much deflection that takes and what is left for manoeuvring.</p>'''
    b += eq(r"\begin{pmatrix}C_{L\alpha}&C_{L\delta}\\C_{m\alpha}&C_{m\delta}\end{pmatrix}\begin{pmatrix}\alpha\\\delta\end{pmatrix}=\begin{pmatrix}C_L\\0\end{pmatrix}", "Level trim: lift balances weight, pitch moment is zero")
    b += eq(r"\alpha=\frac{C_L\,C_{m\delta}}{C_{L\alpha}C_{m\delta}-C_{L\delta}C_{m\alpha}},\qquad\delta=\frac{-C_L\,C_{m\alpha}}{C_{L\alpha}C_{m\delta}-C_{L\delta}C_{m\alpha}}", "Solution by Cramer’s rule")
    b += eq(r"C_{m\delta}=-C_{L\delta}\,\frac{x_s-x_{cg}}{\bar c}", "Control power grows with lever arm x<sub>s</sub> − x<sub>cg</sub> (negative for a canard, whose arm is forward)") + eq(r"D_{trim}=\frac{L_s^2}{q\,\pi\,b_s^2\,e}", "Trim drag: induced drag of the trimming surface, e = 0.7")
    b += eq(r"H=q\,\frac{S_s}{2}\,C_{L\alpha,s}\,\alpha_s\,(x_{cp}-x_{hinge})\,\bar c_s", "Hinge moment of an all-moving surface about its hinge (40 % chord; cp 45 % supersonic)")
    b += "<p>Control surface travel is limited, here 20°. As the airframe tilts to produce a load factor n, the same trim equation applies with C<sub>L</sub> = n × C<sub>L,level</sub>. Pitch authority left at 3 g is 1 − |δ<sub>3g</sub>| ÷ 20°.</p>"
    ap = {k: [abs(TR[k]["landing"]["de_at_approach"]), abs(TR[k]["perf"]["3000_1.1".replace("3000_", "de_3000_")]) if False else abs(TR[k]["perf"]["de_3000_1.1"]), abs(TR[k]["stab"]["de3g"])] for k in "RABCD"}
    svg = C.grouped_bars(["landing approach", "level M1.1, 3 km", "3 g pull, M1.1"], {k: [ap[k][0], ap[k][1], ap[k][2]] for k in "RABCD"}, "trim deflection |δ|, degrees", "trim", ymin=0, ymax=16)
    b += fig(1, svg + C.legend("RABCD"), "Control deflection needed in three conditions. B’s elevons use 11.8° at approach, 59 % of the 20° travel. Sign (up/down) omitted.", "Source: layout_trade.json (de_at_approach, perf.de_3000_1.1, stab.de3g). The 3 g value for B is 5.3°, but it cannot reach that C<sub>L</sub>: trim-limited C<sub>L,max</sub> is 0.91.")
    cl = {k: TR[k]["landing"]["CLmax_trim"] for k in "RABCD"}
    b += fig(2, C.hbars([C.SHORT[k] for k in "RABCD"], [cl[k] for k in "RABCD"], "trim-limited C_Lmax at landing (control travel limits the usable lift)", colors=[C.KC[k] for k in "RABCD"], fmtf="{:.2f}", xmax=1.6), "Trim-limited maximum lift coefficient. A wing’s untrimmed C<sub>L,max</sub> is 1.2–1.3 in the model; the tailless delta can only trim to 0.91.", "Source: layout_trade.json landing.CLmax_trim.")
    b += "<h3>Why the tailless delta struggles</h3><p>Its elevons sit about 0.9 root chords back from the leading edge, near the CG, so the lever arm is short and C<sub>mδ</sub> is small. They must also provide roll control. That is why B shows the largest deflections, the largest hinge moment (13.5 N·m, 120 lbf·in at 3 g) and the lowest trimmed C<sub>L,max</sub>.</p>"
    b += "<h3>Sources</h3><ul><li>Etkin &amp; Reid, <i>Dynamics of Flight</i>, 3rd ed., Wiley.</li><li>Raymer, <i>Aircraft Design: A Conceptual Approach</i>, AIAA.</li><li>Layout model: layout_trade.py, pitch() and trim_limits().</li></ul>"
    return b, ""
def p_flutter():
    b = '''<p class="lede">Flutter is a self-excited oscillation: aerodynamic forces feed energy into a structural mode. A thin low-aspect-ratio panel flutters when the flow is fast enough. Skin thickness, thickness ratio and air pressure set the speed.</p>
    <p>The study uses Martin’s preliminary-design criterion, NACA TN 4197 (1958), calibrated against missile and rocket fins. It is a screen, not an analysis.</p>'''
    b += eq(r"V_f=a\sqrt{\frac{G_E}{\dfrac{1.337\,AR^3\,p\,(\lambda+1)}{2\,(AR+2)\,(t/c)^3}}}", "Flutter speed. a speed of sound, AR panel aspect ratio, λ taper, p static pressure, t/c thickness ratio, G<sub>E</sub> effective shear modulus")
    b += eq(r"G_E=k\cdot\frac{8}{3}\,G_{skin}\,\frac{t_s}{h},\qquad G_{skin}=\frac{E}{2(1+\nu)}", "Sandwich panel: closed-section torsion; k = 0.8 knock-down for root and joint flexibility; E = 70 GPa, ν = 0.30, so G = 26.9 GPa")
    b += '''<canvas id="cv" style="height:260px"></canvas>
    <div class="ctl"><label>Panel AR <input id="AR" type="range" min="0.4" max="2.5" step="0.05" value="0.8"></label><output id="ARo"></output>
    <label>Taper λ <input id="LA" type="range" min="0.1" max="1" step="0.05" value="0.2"></label><output id="LAo"></output>
    <label>t/c <input id="TC" type="range" min="0.02" max="0.08" step="0.0025" value="0.04"></label><output id="TCo"></output></div>
    <div class="ctl"><label>Skin t<sub>s</sub> (mm) <input id="TS" type="range" min="0.2" max="1.5" step="0.02" value="0.66"></label><output id="TSo"></output>
    <label>Mean chord (m) <input id="CM" type="range" min="0.1" max="0.6" step="0.01" value="0.32"></label><output id="CMo"></output>
    <label>Altitude (ft) <input id="H" type="range" min="0" max="20000" step="500" value="9840"></label><output id="Ho"></output></div>
    <div class="ctl"><output id="res" style="color:var(--tx);min-width:400px"></output></div>
    <p class="fn2">Curve: flutter Mach against skin thickness for the inputs above. Dashed lines: dive Mach 1.3 at 3 km and 1.2 at sea level, times the 1.30 ratio the layout study requires. Defaults are a wing-sized panel (not the exact SSRC-1 geometry). The study’s results come from the real wing, tail and canard geometries (report, FIG 7.8).</p>
    <p>Try it: thin the skin and watch flutter Mach fall as t<sub>s</sub><sup>½</sup>. Raise the aspect ratio and the margin collapses as AR<sup>−3/2</sup>. Lower the altitude: higher air pressure lowers V<sub>f</sub>/a as p<sup>−1/2</sup>.</p>'''
    b += "<h3>What the screen leaves out</h3><ul><li>The transonic “flutter dip”, where the flutter speed is lowest between M0.8 and M1.2.</li><li>Control-surface and actuator-linkage flutter. Servo stiffness and hinge play matter.</li><li>Heating. Skin temperature at M1.1 is modest at this size but not zero.</li></ul><p>A flutter analysis (doublet-lattice or CFD-coupled) and a ground vibration test are needed before flight. The fin was already screened separately, with 82 Hz first mode in Rev C.</p>"
    b += "<h3>Sources</h3><ul><li>Martin, D. J., NACA TN 4197, 1958.</li><li>Flutter screen: flutter.py (SSRC-Design-Buildup).</li><li><a href='https://aerospace101.com/aeroelasticity/index.html'>Aeroelasticity primer (Aerospace101)</a>.</li></ul>"
    js = '''const c=document.getElementById('cv');const ids=['AR','LA','TC','TS','CM','H'];const el={};ids.forEach(i=>el[i]=document.getElementById(i));const G=70e9/(2*1.3),K=0.8;
function Mf(AR,la,tc,ts,cm,h){const p=W.isa(h).p;const hh=tc*cm;const GE=K*8/3*G*ts*1e-3/hh;const den=1.337*AR**3*(la+1)/(2*(AR+2)*tc**3)*p;return Math.sqrt(GE/den)}
function draw(){const{x,w,h}=W.fit(c,260),C=W.col();const v=ids.map(i=>+el[i].value);const[AR,la,tc,ts,cm,H]=v;const hm=H*0.3048;
['AR','LA','TC','TS','CM'].forEach((k,i)=>document.getElementById(k+'o').textContent=[AR,la,tc,ts,cm][i].toFixed(k=='TC'?4:2));document.getElementById('Ho').textContent=H;
const mf=Mf(AR,la,tc,ts,cm,hm);const ymax=6;const A=W.axes(x,{L:50,R:14,T:12,B:36,w,h,x0:0.2,x1:1.5,y0:0,y1:ymax,xt:[0.2,0.4,0.6,0.8,1.0,1.2,1.4],yt:[0,1,2,3,4,5,6],xl:'skin thickness t_s, mm',yl:'flutter Mach'});
x.strokeStyle=C.c1;x.lineWidth=2;x.beginPath();for(let i=0;i<=80;i++){const s=0.2+1.3*i/80,X=A.X(s),Y=A.Y(Math.min(ymax,Mf(AR,la,tc,s,cm,hm)));i?x.lineTo(X,Y):x.moveTo(X,Y)}x.stroke();
x.strokeStyle=C.am;x.setLineDash([5,4]);for(const m of [1.3*1.3,1.2*1.3]){x.beginPath();x.moveTo(A.X(0.2),A.Y(m));x.lineTo(A.X(1.5),A.Y(m));x.stroke()}x.setLineDash([]);x.fillStyle=C.am;x.textAlign='right';x.fillText('required at 3 km (1.69)',A.X(1.5),A.Y(1.69)-4);x.fillText('sea level (1.56)',A.X(1.5),A.Y(1.56)+12);
x.fillStyle=C.c4;x.beginPath();x.arc(A.X(ts),A.Y(Math.min(ymax,mf)),5,0,7);x.fill();
const ratio3=mf/1.3;document.getElementById('res').textContent='Flutter Mach '+mf.toFixed(2)+' at this altitude. Ratio to M1.3 dive: '+ratio3.toFixed(2)+(ratio3>=1.3?'  (meets 1.30)':'  (below 1.30)')}
ids.forEach(i=>el[i].oninput=draw);draw();window.addEventListener('themechange',draw);window.addEventListener('resize',draw);'''
    return b, js
def p_scoring():
    names = TS["names"]; keys = TS["keys"]
    data = json.dumps({"names": names, "keys": keys, "w": TS["weights"], "s": TS["scores"]})
    b = '''<p class="lede">A weighted-sum decision matrix turns several incomparable numbers into one score. Its weakness is that the answer depends on the weights. The right response is to test them, not to hide them.</p>'''
    b += eq(r"s_{ik}=\mathrm{clip}\!\left(\frac{v_{ik}-lo_i}{hi_i-lo_i},0,1\right),\qquad S_k=\sum_i w_i\,s_{ik}", "Normalise each criterion by linear anchors, then take the weighted sum")
    b += "<p>Three practical rules: anchors that fix what “best” and “worst” mean; weights that sum to one; and a sensitivity test, because small score gaps are not decisions.</p>"
    b += '''<div class="ctl"><button class="btn" id="b0">STUDY WEIGHTS</button><button class="btn" id="b1">EQUAL</button><button class="btn" id="b2">PERFORMANCE-HEAVY</button><button class="btn" id="b3">RISK-HEAVY</button></div>
    <div style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px"><div id="sl"></div><div><svg id="bars" viewBox="0 0 360 260" style="width:100%"></svg><div id="win" class="mono" style="color:var(--am);margin-top:6px"></div></div></div>
    <p class="fn2">Weights move freely and renormalise to sum to 1. Scores are the study’s normalised scores (trade_score.json). Qualitative scores (integration, maturity) were set by judgement. <b>Performance-heavy</b> triples the two T/D weights and approach speed; <b>risk-heavy</b> triples integration and maturity.</p>'''
    b += "<h3>Sensitivity: how often does the leader win?</h3>" + eq(r"P_k=\frac{1}{N}\sum_{j=1}^{N}\mathbb{1}\!\left[k=\arg\max_{k'}\;\mathbf{w}_j\cdot\mathbf{s}_{k'}\right],\quad\mathbf{w}_j\sim\mathrm{Dirichlet}(2\cdot\mathbf{1})", "Random-weight win share (Monte-Carlo)")
    b += "<p>The study drew 20,000 weight vectors. After the CFD correction C won 58 %, R 24 %, D 18 %. It then moved the two judgement scores by ±0.2: C won 95 %. See the <a href='../index.html#sensitivity'>report, Section 8</a>.</p><h3>References</h3><ul><li>Saltelli et al., <i>Global Sensitivity Analysis: The Primer</i>, Wiley, 2008.</li><li>Dirichlet sampling: weights drawn so every vector sums to one.</li></ul>"
    js = '''const D=%s;const col={R:'c1',A:'c5',B:'c4',C:'c3',D:'c2'};const sl=document.getElementById('sl');let w=D.w.slice();const base=D.w.slice();
sl.innerHTML=D.names.map((n,i)=>`<div class="ctl" style="display:block;margin:2px 0"><span style="display:inline-block;width:230px">${n}</span><input type="range" min="0" max="0.5" step="0.005" value="${w[i]}" data-i="${i}"> <output id="o${i}"></output></div>`).join('');
function calc(){const sum=w.reduce((a,b)=>a+b,0)||1;const wn=w.map(v=>v/sum);D.names.forEach((_,i)=>{document.getElementById('o'+i).textContent=(wn[i]*100).toFixed(1)+'%%'});
const tot=D.keys.map((k,j)=>D.s.reduce((a,row,i)=>a+wn[i]*row[j],0));const C=W.col();const svg=document.getElementById('bars');let h='';const mx=Math.max(...tot);const best=tot.indexOf(mx);
D.keys.forEach((k,j)=>{const y=14+j*46,len=Math.max(2,tot[j]*300);h+=`<text x="0" y="${y+16}" style="fill:${C.tx}">${k}</text><rect x="26" y="${y}" width="${len}" height="26" rx="3" fill="${C[col[k]]}" opacity="${j==best?1:0.6}" style="transition:width .3s"/><text x="${32+len}" y="${y+17}" style="fill:${j==best?C.am:C.tx}">${tot[j].toFixed(3)}</text>`});svg.innerHTML=h;
const srt=tot.map((v,j)=>[v,D.keys[j]]).sort((a,b)=>b[0]-a[0]);document.getElementById('win').textContent='Leader: '+srt[0][1]+'  (margin over '+srt[1][1]+': '+(srt[0][0]-srt[1][0]).toFixed(3)+')'}
sl.addEventListener('input',e=>{if(e.target.dataset.i!==undefined){w[+e.target.dataset.i]=+e.target.value;calc()}});
function setw(v){w=v.slice();sl.querySelectorAll('input').forEach((e,i)=>e.value=w[i]);calc()}
document.getElementById('b0').onclick=()=>setw(base);document.getElementById('b1').onclick=()=>setw(base.map(()=>1/12));
document.getElementById('b2').onclick=()=>setw(base.map((v,i)=>[0,1,3].includes(i)?v*3:v));document.getElementById('b3').onclick=()=>setw(base.map((v,i)=>[10,11].includes(i)?v*3:v));
calc();window.addEventListener('themechange',calc);''' % data
    return b, js
def p_resources():
    yt = lambda id_: f"https://www.youtube.com/watch?v={id_}"
    vids = [("AREA RULE", "The Area Rule", yt("k6ePdTMZPW8")), ("AREA RULE", "[Aero Fundamentals #44] Whitcomb Area Rule", yt("kAIzya4RbVQ")), ("SUPERSONIC", "Supersonic Flight (2002)", yt("Dbul5PxWG6w")),
            ("STABILITY", "Understanding Aircraft Dynamic Stability, Phugoid, Spiral Stability and Dutch Roll", yt("qszrrd_y5ak")), ("STABILITY", "Dynamic Stability in XFLR5", yt("eRnjDy00fJo")),
            ("FLUTTER", "Aeroelastic Flutter: The Dangerous Dance of Wings in Flight (short)", yt("TXX5Z0b4MoQ")), ("SHOCKS", "NASA Schlieren gallery: supersonic shock waves", "https://www.nasa.gov/gallery/schlieren/"),
            ("SHOCKS", "NASA X-59 explainer: science of sonic booms", "https://www.nasa.gov/blogs/quesst/2026/08/10/nasa-x-59-explainer-science-of-sonic-booms/"), ("DUTCH ROLL", "Dutch roll animation (Wikimedia Commons)", "https://commons.wikimedia.org/wiki/File:DutchRoll_AnimGIF_01.gif")]
    b = '<p class="lede">Reading and watching to go with the study. Video links are not embedded: they were selected from search results by title and have not all been reviewed in full. Check each before relying on it.</p><h3>Videos and animations</h3><div class="vid">' + "".join(f'<a href="{u}" target="_blank" rel="noopener"><span>{t}</span>{n}</a>' for t, n, u in vids) + "</div>"
    refs = [("NASA: The Area Rule and Richard Whitcomb", "https://www.nasa.gov/langley/100/the-area-rule-and-richard-whitcomb"), ("Jones, R. T., Theory of Wing-Body Drag at Supersonic Speeds, NACA Report 1284 (NTRS)", "https://ntrs.nasa.gov/api/citations/19930092281/downloads/19930092281.pdf"),
            ("Wikipedia: Aircraft dynamic modes", "https://en.wikipedia.org/wiki/Aircraft_dynamic_modes"), ("Wikipedia: Relaxed stability", "https://en.wikipedia.org/wiki/Relaxed_stability"), ("Aircraft Flight Mechanics (Harry Smith): modes of motion", "https://www.aircraftflightmechanics.com/Dynamics/ModesofMotion.html"),
            ("Virginia Tech Aerodynamics: constraint analysis (ch. 9)", "https://pressbooks.lib.vt.edu/aerodynamics/chapter/chapter-9-the-role-of-performance-in-aircraft-design-constraint-analysis/"), ("NPTEL: Tutorial on constraint analysis of military aircraft", "http://kcl.digimat.in/nptel/courses/video/101101083/lec65.pdf"),
            ("Why fighters have canards (Migflug)", "https://migflug.com/afterburner/why-fighters-have-canards-explained/"), ("Aeroelasticity primer (Aerospace101)", "https://aerospace101.com/aeroelasticity/index.html"),
            ("Boom prize rules", "https://boomsupersonic.com/prize"), ("Constraint-Optimization (Benny)", "https://github.com/bennygodwinm/constraint-optimization")]
    b += "<h3>Reading</h3><ul>" + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in refs) + "</ul>"
    b += "<h3>Books and papers</h3><ul><li>Anderson, J. D., <i>Modern Compressible Flow</i>, McGraw-Hill.</li><li>Etkin, B., Reid, L. D., <i>Dynamics of Flight: Stability and Control</i>, Wiley.</li><li>Raymer, D. P., <i>Aircraft Design: A Conceptual Approach</i>, AIAA.</li><li>Mattingly, J. D., Heiser, W. H., Pratt, D. T., <i>Aircraft Engine Design</i>, AIAA.</li><li>Martin, D. J., NACA TN 4197, 1958 (flutter).</li><li>Whitcomb, R. T., NACA RM L52H08, 1952 (area rule).</li><li>Ashley, H., Landahl, M., <i>Aerodynamics of Wings and Bodies</i>, Dover.</li></ul>"
    gl = [("AC (aerodynamic centre)", "Point on the chord where pitching moment does not change with angle of attack."), ("ACD", "Aircraft Constraint-Design tool: Benny’s Constraint-Optimization."), ("Area rule", "Shape the whole aircraft’s cross-section curve smoothly to cut transonic and supersonic wave drag."),
          ("β (compressibility)", "√|M² − 1|. Also weight fraction in the constraint equation."), ("Canard", "Small lifting surface ahead of the wing."), ("CG", "Centre of gravity."), ("Dutch roll", "Coupled yaw-roll oscillation."), ("Elevon", "Control surface combining elevator and aileron."),
          ("Flutter", "Self-excited aeroelastic oscillation."), ("MAC", "Mean aerodynamic chord, the reference length for pitch moment."), ("MTOW", "Maximum takeoff weight (25 kg for the prize)."), ("SAS", "Stability augmentation system: sensors, computer, actuators that add damping."),
          ("SM", "Static margin, (x_ac − x_cg)/MAC."), ("T/D", "Thrust divided by drag: above 1 the aircraft accelerates."), ("W/S", "Wing loading."), ("Wave drag", "Drag from shock waves, a function of area distribution and Mach.")]
    b += "<h3>Glossary</h3><div class='tw'><table>" + "".join(f"<tr><td style='white-space:nowrap'>{a}</td><td style='text-align:left'>{d}</td></tr>" for a, d in gl) + "</table></div>"
    return b, ""
def p_index():
    cards = "".join(f'<a class="card rv" href="{s}.html"><div class="tag">WIKI {i+1:02d}</div><b>{t}</b><span>{d}</span></a>' for i, (s, t, d) in enumerate(PAGES))
    body = f'''<div class="tag">SSRC-1 · WIKI</div><h1>Concept wiki</h1><p class="lede">Background for the layout trade study. Each page explains one concept, gives the equations behind the report, and links the numbers back to the study. Several pages have interactive calculators or animations.</p><div class="cards">{cards}</div>
    <p class="mu">Return to the <a href="../index.html">trade study report</a>. Units are US customary with SI in parentheses. Photographs are public domain or openly licensed (Wikimedia Commons).</p>'''
    side = [("g", "Wiki")] + [(f"{p[0]}.html", p[1]) for p in PAGES]
    open(os.path.join(SITE, "wiki", "index.html"), "w").write(page("Concept wiki", body, depth=1, active="wiki", toc=side, sub="SSRC-1 wiki"))
def build_all():
    os.makedirs(os.path.join(SITE, "wiki"), exist_ok=True)
    for slug, fn in [("supersonic-basics", p_basics), ("layouts", p_layouts), ("constraint-analysis", p_constraint), ("wave-drag", p_wave), ("static-stability", p_static), ("dynamic-modes", p_dyn),
                     ("trim-control", p_trim), ("flutter", p_flutter), ("scoring", p_scoring), ("resources", p_resources)]:
        t = [p for p in PAGES if p[0] == slug][0]; body, js = fn(); wpage(slug, t[1], f"WIKI {[p[0] for p in PAGES].index(slug)+1:02d}", body, js)
    p_index()
