from common import *
import charts as C, json
PAGES = [("supersonic-basics", "Supersonic flow basics", "Mach cone, shocks, Prandtl–Glauert. Animated."),
 ("layouts", "Wing and tail layouts", "Conventional, tailless, canard. Real aircraft, trim lift, relaxed stability."),
 ("constraint-analysis", "Constraint analysis", "The T/W–W/S diagram and the master equation. Interactive."),
 ("wave-drag", "Wave drag and the area rule", "Sears–Haack, Whitcomb, and a live area-rule calculator."),
 ("static-stability", "Static stability and the aerodynamic-centre shift", "Why margin grows with Mach. Interactive."),
 ("dynamic-modes", "Dynamic modes and the SAS", "Short period, Dutch roll, doubling time. Animated."),
 ("trim-control", "Trim, control power and hinge moments", "Two-equation trim, canard vs tail vs elevon."),
 ("flutter", "Flutter", "Martin’s TN 4197 screen with a live calculator."),
 ("scoring", "Weighted scoring and sensitivity", "Re-weight the trade study yourself."),
 ("resources", "Videos, references and glossary", "Linked videos, papers and terms.")]
def wtoc(cur):
    t = [("g", "Wiki"), ("../wiki/index.html", "Wiki home")]
    return t
def wpage(slug, title, tag, body, js="", toc=None):
    i = [p[0] for p in PAGES].index(slug)
    prev = f'<a href="{PAGES[i-1][0]}.html">← {PAGES[i-1][1]}</a>' if i > 0 else '<span></span>'
    nxt = f'<a href="{PAGES[i+1][0]}.html">{PAGES[i+1][1]} →</a>' if i < len(PAGES)-1 else '<span></span>'
    side = [("g", "Wiki")] + [(f"{p[0]}.html", p[1]) for p in PAGES]
    html = page(title, f'<div class="tag">{tag}</div><h1>{title}</h1>{body}<div style="display:flex;justify-content:space-between;margin-top:46px;border-top:1px solid var(--bd);padding-top:12px">{prev}{nxt}</div><p class="mu mono" style="font-size:11.5px;margin-top:18px">Back to the <a href="../index.html">trade study report</a> · <a href="index.html">wiki index</a></p>',
                depth=1, active="wiki", toc=side, extra_js=f'<script src="../assets/wiki.js"></script><script>document.addEventListener("DOMContentLoaded",()=>{{{js}}})</script>', sub="SSRC-1 wiki")
    # sidebar links are file links, not anchors; mark current
    html = html.replace(f'<a href="{slug}.html">', f'<a href="{slug}.html" class="on">', 1)
    open(os.path.join(SITE, "wiki", slug + ".html"), "w").write(html)
def PH(src, cap, cred): return photo(f"../assets/img/{src}", cap, cred)
WC = "Wikimedia Commons, public domain"
# ---------------------------------------------------------------- 1
def p_basics():
    b = '''<p class="lede">Everything in the trade study depends on what changes when an aircraft passes Mach 1: the pressure field becomes a set of shocks, drag rises sharply, and the aerodynamic centre moves aft.</p>
    <p>The page below is an animation. A point source moves to the right at the Mach number you choose. It emits a pressure pulse every 0.1 s. Each pulse spreads as a circle at the speed of sound.</p>
    <canvas id="cv" style="height:300px"></canvas>
    <div class="ctl"><label>Mach <input id="M" type="range" min="0.2" max="2.5" step="0.05" value="1.4"></label><output id="Mo">1.40</output><output id="mu" style="min-width:200px"></output><button class="btn" id="pl">PAUSE</button></div>
    <p>Below Mach 1, the pulses run ahead of the source: the air “knows” the aircraft is coming. At Mach 1 the pulses pile up at the nose. Above Mach 1, they cannot escape, and they form a cone.</p>'''
    b += eq(r"a=\sqrt{\gamma R T}", "Speed of sound (γ = 1.4, R = 287.05 J/kg·K)") + eq(r"\sin\mu=\frac{1}{M}", "Mach angle: half-angle of the cone")
    b += eq(r"M=\frac{V}{a}", "Mach number") + "<p>At 3 km (ISA, 268.65 K) a = 1078 ft/s (328.6 m/s), so M1.1 is 1186 ft/s (361 m/s), 808 mph. The Mach angle at M1.1 is 65.4°.</p>"
    b += PH("t38_schlieren.jpg", "Shock waves around a NASA T-38 in supersonic flight, imaged with background-oriented schlieren.", "NASA, " + WC) + PH("x1.jpg", "Bell X-1 in flight. First aircraft to exceed Mach 1 in level flight, 1947.", "USAF, " + WC)
    b += "<h3>Shocks and why drag jumps</h3><p>A normal shock raises static pressure across a thin front. The pressure ratio depends only on Mach number:</p>" + eq(r"\frac{p_2}{p_1}=1+\frac{2\gamma}{\gamma+1}\left(M_1^2-1\right)", "Normal-shock pressure ratio")
    b += "<p>At M1.1 the ratio is 1.245. The energy in the shock does not come back: that is wave drag. A slender body inclines its shocks and weakens them, which is why the study cares about area distribution.</p>"
    b += "<h3>Linear theory: Prandtl–Glauert and Ackeret</h3>" + eq(r"\beta=\sqrt{|M^2-1|}", "Compressibility factor")
    b += eq(r"C_p=\frac{C_{p,0}}{\sqrt{1-M^2}}\;(M<1)", "Prandtl–Glauert subsonic correction") + eq(r"c_l=\frac{4\alpha}{\sqrt{M^2-1}},\qquad c_{d,w}=\frac{4\alpha^2}{\sqrt{M^2-1}}+\frac{16}{3}\frac{(t/c)^2}{\sqrt{M^2-1}}", "Ackeret thin-airfoil theory, supersonic (flat plate plus biconvex thickness)")
    b += "<p>The lift slope falls from about 2π per radian (subsonic, 2-D) to 4/β (supersonic). At M1.1, β = 0.458 and 4/β = 8.7. The slope near M1 is unreliable in linear theory, which is why CFD checks are needed.</p>"
    b += PH("inlet_shocks.jpg", "Shock waves from an inlet at Mach 2. Oblique shocks ahead of the cowl lip.", "NASA, " + WC)
    b += callout("WHY IT MATTERS FOR SSRC-1", "The aircraft must accelerate through M1.0 without diving. Wave drag peaks at M1, so thrust-to-drag is lowest there. See <a href='../index.html#results'>report, Section 7</a>.")
    js = '''const c=document.getElementById('cv'),M=document.getElementById('M'),Mo=document.getElementById('Mo'),mu=document.getElementById('mu');let run=true,t=0;
document.getElementById('pl').onclick=e=>{run=!run;e.target.textContent=run?'PAUSE':'PLAY'};
function draw(){const{x,w,h}=W.fit(c,300),C=W.col(),m=+M.value;Mo.textContent=m.toFixed(2);mu.textContent=m>1?'Mach angle '+(Math.asin(1/m)*180/Math.PI).toFixed(1)+'°':'no cone (subsonic)';
x.clearRect(0,0,w,h);const a=60,V=m*a,dt=0.12,T=8,sx=t*V%(w*0.45)+ w*0.15;// source x wraps
const px=s=>sx- (t-s)*V + 0; // not used
const n=Math.floor(T/dt);for(let i=0;i<n;i++){const age=i*dt+(t%dt);const xe=sx-V*age,r=a*age;if(r>w)continue;x.beginPath();x.arc(xe,h/2,r,0,7);x.strokeStyle=C.c1;x.globalAlpha=Math.max(0.12,1-age/T);x.lineWidth=1.2;x.stroke()}
x.globalAlpha=1;if(m>1){const th=Math.asin(1/m);x.strokeStyle=C.am;x.lineWidth=1.6;x.beginPath();x.moveTo(sx-Math.cos(th)*w,h/2-Math.sin(th)*w);x.lineTo(sx,h/2);x.lineTo(sx-Math.cos(th)*w,h/2+Math.sin(th)*w);x.stroke()}
x.fillStyle=C.am;x.beginPath();x.arc(sx,h/2,5,0,7);x.fill();if(run)t+=0.016}
function loop(){draw();requestAnimationFrame(loop)}loop();window.addEventListener('themechange',draw);'''
    return b, js
# ---------------------------------------------------------------- 2
def p_layouts():
    b = '''<p class="lede">The layout decides which surface trims the aircraft, where its lift comes from, and how much stability it has to give away.</p>'''
    b += "<h3>Three ways to trim a pitching moment</h3>"
    b += eq(r"L_w=W+L_t", "Conventional (aft tail): the tail pushes down, so the wing carries weight plus tail download") + eq(r"L_w=W-L_c", "Canard: the canard lifts up, so it shares the weight and reduces wing lift") + eq(r"L_w=W,\qquad C_{m,\mathrm{trim}}\ \text{from elevon camber}", "Tailless: the wing trailing edge trims; its lift falls where the elevon deflects up")
    b += "<p>That sign difference is why a canard can add lift in trim, while a conventional tail costs lift and drag. It is also why a canard layout wants less static margin.</p>"
    b += PH("f104.jpg", "Lockheed F-104 Starfighter: a thin, low-aspect-ratio trapezoid wing with a small T-tail. The nearest historical match to layout A.", "USAF, " + WC)
    b += PH("f106.jpg", "Convair F-106 Delta Dart: a tailless delta with elevons. The classic layout B.", "USAF, " + WC)
    b += PH("viggen.jpg", "Saab Viggen from below: a canard-delta, the classic layout C. The canard also carries flaps for landing.", "US Navy, " + WC)
    b += PH("xb70.jpg", "North American XB-70A Valkyrie: a canard-delta flown at Mach 3. Its canard doubles as a trim surface across the Mach range.", "USAF, " + WC)
    b += PH("f102.jpg", "Convair F-102 Delta Dagger: tailless delta with the area-ruled “wasp waist” fuselage added after Whitcomb’s work.", "USAF, " + WC)
    b += '''<h3>What each layout asks for</h3><div class="tw"><table><tr><th>Layout</th><th style="text-align:left">Strength</th><th style="text-align:left">Cost</th></tr>
    <tr><td>Conventional (R, A, D)</td><td style="text-align:left">Long lever arm; well understood; separate trim surface keeps wing clean.</td><td style="text-align:left">Tail download; extra structure; tail in engine exhaust heat.</td></tr>
    <tr><td>Tailless delta (B)</td><td style="text-align:left">Fewest parts; low mass; low wing loading; slow landing.</td><td style="text-align:left">Elevons both trim and roll. Short arm, large hinge loads, limited trimmed C<sub>L,max</sub>.</td></tr>
    <tr><td>Canard-delta (C)</td><td style="text-align:left">Trim surface adds lift; best T/D; low approach speed.</td><td style="text-align:left">Canard wake over the wing; upwash assumptions; pitch-up if the canard stalls last; least mature.</td></tr></table></div>'''
    b += "<h3>Relaxed static stability</h3><p>If the CG sits close to the aerodynamic centre, less trim surface deflection is needed, and a canard can lift in trim. The price is stability: the airframe alone cannot be flown by a person. Fly-by-wire fighters accepted that trade in the 1970s. For SSRC-1 the same logic applies, but the SAS is the only safety net, so its reliability matters. Layout C is set at 3 % margin at M0.3 for this reason.</p>"
    b += "<p>All five layouts in this study are Dutch-roll unstable at M1.1, so an SAS is needed whichever one is chosen. See <a href='dynamic-modes.html'>dynamic modes</a>.</p>"
    taper = {"R": 0.17, "A": 0.25, "B": 0.10, "C": 0.10, "D": 0.25}; tar = {"R": 1.8, "A": 2.2, "D": 2.2}
    TR = {r["key"]: r for r in J("layout_trade.json")}
    b += '<h3>The five study layouts</h3><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:6px">' + "".join(f'<div>{C.planform(k, TR[k]["geom"], taper=taper[k], tail_ar=tar.get(k), xcg=TR[k]["x_cg"])}</div>' for k in "RABCD") + "</div>"
    b += '<p class="fn2">Source: layout_trade.json. Photos credited in captions.</p>'
    return b, ""
# ---------------------------------------------------------------- 3
def p_constraint():
    b = '''<p class="lede">A constraint diagram plots the thrust-to-weight each requirement demands against wing loading. The feasible region is what is left over.</p>
    <p>For level flight at speed V, thrust equals drag. Substituting the drag polar and dividing by weight gives a curve in (W/S, T/W). The curve has a minimum: lower wing loading raises parasite drag, higher raises induced drag.</p>'''
    b += eq(r"\frac{T_{SL}}{W_{TO}}=\frac{\beta}{\alpha}\left[K_1\frac{n^2\beta}{q}\frac{W_{TO}}{S}+\frac{C_{D0}\,q}{\beta\,(W_{TO}/S)}\right]", "Mattingly master equation, level flight, constant speed")
    b += "<p>Symbols: β = weight fraction at the condition; α = thrust lapse (thrust available ÷ sea-level static thrust); n = load factor; q = dynamic pressure; K<sub>1</sub> = induced-drag factor; C<sub>D0</sub> = zero-lift drag.</p>"
    b += eq(r"\left(\frac{W}{S}\right)_{min}=\frac{q}{\beta}\sqrt{\frac{C_{D0}}{K_1}}", "Wing loading at the minimum (set the derivative to zero)") + eq(r"\frac{W}{S}\le\frac{1}{2}\rho V_s^2\,C_{L,max}", "Stall/approach limit: a vertical line on the diagram")
    b += '''<canvas id="cv" style="height:340px"></canvas>
    <div class="ctl"><label>Mach <input id="M" type="range" min="0.9" max="1.4" step="0.01" value="1.1"></label><output id="Mo"></output>
    <label>Altitude (ft) <input id="H" type="range" min="0" max="25000" step="500" value="9840"></label><output id="Ho"></output></div>
    <div class="ctl"><label>C<sub>D0</sub> <input id="CD" type="range" min="0.04" max="0.14" step="0.002" value="0.0905"></label><output id="CDo"></output>
    <label>K<sub>1</sub> <input id="K" type="range" min="0.1" max="0.6" step="0.005" value="0.254"></label><output id="Ko"></output></div>
    <div class="ctl"><label>α (lapse) <input id="A" type="range" min="0.5" max="1.0" step="0.005" value="0.868"></label><output id="Ao"></output>
    <label>Approach kt <input id="V" type="range" min="80" max="120" step="1" value="100"></label><output id="Vo"></output>
    <label>C<sub>L,max</sub> <input id="CL" type="range" min="0.8" max="1.6" step="0.05" value="1.3"></label><output id="CLo"></output></div>
    <p class="fn2">Defaults are layout R: C<sub>D0</sub> 0.0905, K<sub>1</sub> 0.254, α 0.868, β = 0.9 (3 km, 9,840 ft). The approach point uses β = 0.85 and sea-level density. The blue curve is the live master equation; the amber vertical line is the approach limit. The shaded zone to the left of the line and above the curve is feasible.</p>
    <p>Move Mach up and watch the curve rise: at M1.1 and 3 km the required T/W is above 4. Slide altitude up and it drops, because q falls faster than the thrust lapse. That is the reason the project tests at 4–5 km.</p>'''
    b += "<h3>How the ACD tool uses it</h3><p>Benny’s <a href='https://github.com/bennygodwinm/constraint-optimization'>Constraint-Optimization</a> tool solves the same equations for cruise, turn, climb, specific-excess-power, ceiling, takeoff, landing and stall constraints (its README lists these), then closes the weight loop to find the minimum-weight design point. For this study, each layout supplies C<sub>D0</sub>, K<sub>1</sub>, C<sub>L,max</sub>, masses and thrust lapse, and the tool returns margins.</p>"
    b += "<h3>References</h3><ul><li>Mattingly, Heiser, Pratt, <i>Aircraft Engine Design</i> (2nd ed.), AIAA, 2002, ch. 2.</li><li><a href='https://pressbooks.lib.vt.edu/aerodynamics/chapter/chapter-9-the-role-of-performance-in-aircraft-design-constraint-analysis/'>Virginia Tech Aerodynamics text, ch. 9: constraint analysis</a>.</li></ul>"
    js = '''const c=document.getElementById('cv');const ids=['M','H','CD','K','A','V','CL'];const el={};ids.forEach(i=>el[i]=document.getElementById(i));
function draw(){const{x,w,h}=W.fit(c,340),C=W.col();const M=+el.M.value,H=+el.H.value*0.3048,cd=+el.CD.value,k=+el.K.value,al=+el.A.value,V=+el.V.value,cl=+el.CL.value;
document.getElementById('Mo').textContent=M.toFixed(2);document.getElementById('Ho').textContent=Math.round(H/0.3048);document.getElementById('CDo').textContent=cd.toFixed(3);document.getElementById('Ko').textContent=k.toFixed(3);document.getElementById('Ao').textContent=al.toFixed(3);document.getElementById('Vo').textContent=V;document.getElementById('CLo').textContent=cl.toFixed(2);
const s=W.isa(H),q=0.5*1.4*s.p*M*M,b=0.9;const f=ws=>b/al*(k*b/q*ws+cd*q/(b*ws));
const s0=W.isa(0),vs=V/1.3*0.51444,wsl=0.5*s0.rho*vs*vs*cl; // Pa
const xs=[],ys=[];for(let ws=300;ws<=3500;ws+=20){xs.push(ws);ys.push(f(ws))}
const ymax=Math.max(6,Math.min(14,Math.max(...ys)*1.05));const A=W.axes(x,{L:50,R:14,T:12,B:36,w,h,x0:300,x1:3500,y0:0,y1:ymax,xt:[500,1000,1500,2000,2500,3000],yt:[0,2,4,6,8,10,12,14].filter(v=>v<=ymax),xl:'W/S, Pa (1 psf = 47.9 Pa)',yl:'T/W at sea level'});
x.fillStyle=C.bl;x.globalAlpha=0.12;x.beginPath();x.moveTo(A.X(300),A.Y(ymax));for(let i=0;i<xs.length;i++){if(xs[i]<=wsl)x.lineTo(A.X(xs[i]),A.Y(Math.min(ys[i],ymax)))}x.lineTo(A.X(Math.min(wsl,3500)),A.Y(ymax));x.closePath();x.globalAlpha=0.14;x.fill();x.globalAlpha=1;
x.strokeStyle=C.c1;x.lineWidth=2;x.beginPath();xs.forEach((v,i)=>{const X=A.X(v),Y=A.Y(Math.min(ys[i],ymax));i?x.lineTo(X,Y):x.moveTo(X,Y)});x.stroke();
x.strokeStyle=C.am;x.setLineDash([5,4]);x.beginPath();x.moveTo(A.X(wsl),A.Y(0));x.lineTo(A.X(wsl),A.Y(ymax));x.stroke();x.setLineDash([]);
x.fillStyle=C.am;x.textAlign='left';x.fillText('approach limit '+(wsl/47.88).toFixed(1)+' psf',A.X(wsl)+5,A.Y(ymax)+14);
const wo=q/b*Math.sqrt(cd/k),to=f(wo);if(wo<3500&&to<ymax){x.fillStyle=C.c4;x.beginPath();x.arc(A.X(wo),A.Y(to),4.5,0,7);x.fill();x.fillStyle=C.tx;x.fillText('min T/W '+to.toFixed(2)+' at '+(wo/47.88).toFixed(0)+' psf',A.X(wo)+8,A.Y(to)-8)}
x.fillStyle=C.c1;x.fillText('level flight, M'+M.toFixed(2),A.X(1900),A.Y(Math.min(f(1900),ymax))-10)}
ids.forEach(i=>el[i].oninput=draw);draw();window.addEventListener('themechange',draw);window.addEventListener('resize',draw);'''
    return b, js
