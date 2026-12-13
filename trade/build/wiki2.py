from wiki import *
# ---------------------------------------------------------------- 4 wave drag
def p_wave():
    b = '''<p class="lede">Wave drag depends on how the cross-sectional area of the whole aircraft, wing included, changes along its length. A smooth area curve has low wave drag. A bump where the wing joins the body does not.</p>
    <p>Richard Whitcomb found this in 1951 at NASA Langley: near Mach 1 a wing-body combination behaves like a body of revolution with the same area distribution. Reduce the fuselage cross-section where the wing adds area, and drag falls. The F-102 was reshaped to this rule (photo on the <a href="layouts.html">layouts page</a>).</p>'''
    b += eq(r"\frac{D_w}{q}=-\frac{1}{2\pi}\int_0^{l}\!\!\int_0^{l}S''(x)\,S''(\xi)\,\ln|x-\xi|\,dx\,d\xi", "Slender-body wave drag (von Kármán–Ward), S(x) = cross-section area cut by a plane normal to the flow")
    b += eq(r"\frac{D_w}{q}=\frac{9\pi}{2}\left(\frac{S_{max}}{l}\right)^2", "Sears–Haack body: lowest wave drag for fixed length and volume") + eq(r"\frac{D_w}{q}=\frac{6\pi}{l^2}\sum_{n=1}^{N}n\,A_n^2,\qquad A_n=\frac{2}{\pi}\int_0^\pi S\sin n\theta\,d\theta", "Fourier form with x = (l/2)(1 − cos θ). The calculator below uses it with N = 40.")
    b += '''<canvas id="cv" style="height:300px"></canvas>
    <div class="ctl"><label>Wing section area peak (ft²) <input id="Sw" type="range" min="0" max="0.03" step="0.0005" value="0.011"></label><output id="Swo"></output>
    <label>Wing station x/l <input id="Xw" type="range" min="0.45" max="0.85" step="0.01" value="0.68"></label><output id="Xwo"></output></div>
    <div class="ctl"><label>Fuselage waist (area-rule indent, ft²) <input id="In" type="range" min="0" max="0.03" step="0.0005" value="0"></label><output id="Ino"></output>
    <button class="btn" id="ar">APPLY AREA RULE</button><output id="res" style="color:var(--tx);min-width:260px"></output></div>
    <p class="fn2">Illustrative geometry, not the SSRC-1 loft: l = 2.8 m (9.2 ft) Sears–Haack fuselage with S<sub>max</sub> = 0.053 ft² ... see note; wing section adds a smooth triangular bump of the chosen peak area. Drag shown at M1.1, 3 km (q = 1240 psf). The Fourier sum is checked against the Sears–Haack closed form (14.137 for l = 1). Truncated series under-predict blunt closures; the project found this as a factor-of-4 error in boat-tail drag.</p>
    <p>Procedure: set a wing peak area. Note the drag. Press <b>Apply area rule</b>: the fuselage waist is set to the wing’s area so the total area follows the original smooth curve. Drag drops back to the Sears–Haack value.</p>'''
    b += "<h3>What the real design does</h3><p>SSRC-1 holds the wing in a 2.8 m fuselage and has a boat-tail aft body. Body-fitted CFD in Rev D showed that closing a 14 mm-oversize engine shell caused 90 % of the aft drag, so the aft body was reshaped (project memory: Rev D). That is the same physics: an abrupt area change costs wave drag.</p>"
    b += "<h3>Sources</h3><ul><li>Whitcomb, R. T., NACA RM L52H08, 1952.</li><li><a href='https://www.nasa.gov/langley/100/the-area-rule-and-richard-whitcomb'>NASA: The Area Rule and Richard Whitcomb</a>.</li><li>Jones, R. T., NACA Report 1284, 1956.</li><li><a href='https://en.wikipedia.org/wiki/Area_rule'>Area rule (Wikipedia)</a>.</li></ul>"
    b = b.replace("S<sub>max</sub> = 0.053 ft² ... see note;", "S<sub>max</sub> = 0.53 ft² (0.049 m²);")
    js = '''const c=document.getElementById('cv'),Sw=document.getElementById('Sw'),Xw=document.getElementById('Xw'),In=document.getElementById('In');const l=2.8,Smax=Math.PI*0.125*0.125,FT2=10.7639;

function area(xx){const s=xx/l;const u=4*s*(1-s);return Smax*Math.pow(Math.max(u,0),1.5)}
function bump(xx,pk,xc){const hw=0.22*l;const d=Math.abs(xx-xc*l);return d<hw?pk*(1-d/hw):0}
function wave(S){const N=2001,Nn=40;let sum=0;for(let n=1;n<=Nn;n++){let a=0;for(let i=0;i<N;i++){const th=Math.PI*(i+0.5)/N,xx=l/2*(1-Math.cos(th));a+=S(xx)*Math.sin(n*th)}a*=2/N;sum+=n*a*a}return 6*Math.PI*sum/(l*l)}
const q=0.5*1.4*W.isa(3000).p*1.21,SH=9*Math.PI/2*Math.pow(Smax/l,2);
function draw(){const{x,w,h}=W.fit(c,300),C=W.col();const pk=+Sw.value,xc=+Xw.value,id=+In.value;
document.getElementById('Swo').textContent=(pk*FT2).toFixed(3);document.getElementById('Xwo').textContent=xc.toFixed(2);document.getElementById('Ino').textContent=(id*FT2).toFixed(3);
const S=xx=>Math.max(area(xx)-bump(xx,id,xc)+bump(xx,pk,xc),0);
const D=wave(S)*q,D0=SH*q;const ymax=Smax*1.35;const A=W.axes(x,{L:56,R:14,T:12,B:36,w,h,x0:0,x1:l,y0:0,y1:ymax*FT2,xt:[0,0.7,1.4,2.1,2.8],yt:[0,0.2,0.4,0.6],xl:'x, m',yl:'S(x), ft²',xf:v=>v.toFixed(1)});
const draws=(f,col,lw,dash)=>{x.strokeStyle=col;x.lineWidth=lw;x.setLineDash(dash||[]);x.beginPath();for(let i=0;i<=200;i++){const xx=l*i/200,X=A.X(xx),Y=A.Y(f(xx)*FT2);i?x.lineTo(X,Y):x.moveTo(X,Y)}x.stroke();x.setLineDash([])};
draws(area,C.mu,1.2,[4,3]);draws(S,C.c1,2.2);x.fillStyle=C.mu;x.textAlign='left';x.fillText('Sears–Haack reference',A.X(0.15),A.Y(0.05));x.fillStyle=C.c1;x.fillText('area distribution incl. wing',A.X(1.55),A.Y(ymax*FT2*0.97));
document.getElementById('res').textContent='Wave drag at M1.1, 3 km: '+(D*0.224809).toFixed(0)+' lbf ('+D.toFixed(0)+' N), '+(D/D0).toFixed(2)+'× Sears–Haack';}
[Sw,Xw,In].forEach(e=>e.oninput=draw);document.getElementById('ar').onclick=()=>{In.value=Sw.value;draw()};draw();window.addEventListener('themechange',draw);window.addEventListener('resize',draw);'''
    return b, js
# ---------------------------------------------------------------- 5 static stability
def p_static():
    TR = {r["key"]: r for r in J("layout_trade.json")}
    b = '''<p class="lede">Static stability asks one question: when the nose pitches up, does the airframe push it back down? The answer depends on where the centre of gravity sits relative to the aerodynamic centre.</p>'''
    b += eq(r"C_{m\alpha}=C_{L\alpha}\,\frac{x_{cg}-x_{ac}}{\bar c}", "Pitch stiffness: negative is stable") + eq(r"\mathrm{SM}=-\frac{C_{m\alpha}}{C_{L\alpha}}=\frac{x_{ac}-x_{cg}}{\bar c}", "Static margin, as a fraction of the mean aerodynamic chord (MAC)")
    b += "<p>Subsonic thin-airfoil theory puts the aerodynamic centre at 25 % chord. Supersonic theory (Ackeret) puts it at 50 %. The change happens through the transonic range. The CG does not move, so the static margin grows by about 25 points of chord for a 2-D wing, more for a whole aircraft, because the body’s own destabilising lift also changes.</p>"
    b += '''<canvas id="cv" style="height:300px"></canvas>
    <div class="ctl"><label>Subsonic SM, % MAC <input id="SM" type="range" min="0" max="20" step="0.5" value="10"></label><output id="SMo"></output>
    <label>AC shift (points) <input id="SH" type="range" min="10" max="45" step="1" value="34"></label><output id="SHo"></output>
    <label>Target at M1.1 <input id="TG" type="range" min="10" max="60" step="1" value="40"></label><output id="TGo"></output></div>
    <p class="fn2">Illustrative curve: SM(M) = SM<sub>sub</sub> + shift × s(M), s a smooth step centred at M0.9, width 0.1. Dots are the model results for the five layouts at M0.3, 0.95, 1.1, 1.2 (layout_trade.json). The SSRC aircraft models give 33 to 55 points of growth.</p>'''
    b += "<h3>Why too much margin is also bad</h3><p>A large positive margin means a large restoring moment. The control surface must overcome it to trim and to manoeuvre, so authority and hinge moment suffer. Layout C shows this: it starts at 3 % margin and ends at 51.6 % at M1.1, 12 points over the 40 % target, the largest miss of the five.</p>"
    b += eq(r"\Delta\mathrm{SM}=\frac{x_{ac,sup}-x_{ac,sub}}{\bar c}\approx 0.25\ \text{(2-D thin airfoil)}", "Aerodynamic-centre shift")
    b += "<h3>The five layouts, from the model</h3><div class='tw'><table><tr><th></th>" + "".join(f"<th>M{m}</th>" for m in ("0.3", "0.95", "1.1", "1.2")) + "</tr>" + "".join(f"<tr><td>{C.NAMES[k]}</td>" + "".join(f"<td>{TR[k]['stab'][m]['SM']:.1f} %</td>" for m in ("0.3", "0.95", "1.1", "1.2")) + "</tr>" for k in "RABCD") + "</table></div><p class='fn2'>Source: layout_trade.json. Subsonic point set by wing placement (10 %, tailless 8 %, canard 3 %).</p>"
    b += "<h3>References</h3><ul><li>Etkin &amp; Reid, <i>Dynamics of Flight: Stability and Control</i>, 3rd ed., Wiley.</li><li>Raymer, <i>Aircraft Design: A Conceptual Approach</i>, AIAA, ch. 16.</li><li><a href='https://en.wikipedia.org/wiki/Relaxed_stability'>Relaxed stability (Wikipedia)</a>.</li></ul>"
    pts = {k: [TR[k]['stab'][m]['SM'] for m in ("0.3", "0.95", "1.1", "1.2")] for k in "RABCD"}
    js = '''const c=document.getElementById('cv'),S=document.getElementById('SM'),H=document.getElementById('SH'),T=document.getElementById('TG');const pts=%s,col={R:'c1',A:'c5',B:'c4',C:'c3',D:'c2'};
function draw(){const{x,w,h}=W.fit(c,300),C=W.col();const s0=+S.value,sh=+H.value,tg=+T.value;document.getElementById('SMo').textContent=s0;document.getElementById('SHo').textContent=sh;document.getElementById('TGo').textContent=tg;
const A=W.axes(x,{L:50,R:14,T:12,B:36,w,h,x0:0.2,x1:1.3,y0:0,y1:65,xt:[0.3,0.5,0.7,0.9,1.1,1.3],yt:[0,10,20,30,40,50,60],xl:'Mach',yl:'static margin, %% MAC'});
const f=m=>s0+sh/(1+Math.exp(-(m-0.9)/0.1));x.strokeStyle=C.mu;x.lineWidth=2;x.beginPath();for(let i=0;i<=100;i++){const m=0.2+1.1*i/100,X=A.X(m),Y=A.Y(f(m));i?x.lineTo(X,Y):x.moveTo(X,Y)}x.stroke();
x.strokeStyle=C.am;x.setLineDash([5,4]);x.beginPath();x.moveTo(A.X(0.2),A.Y(tg));x.lineTo(A.X(1.3),A.Y(tg));x.stroke();x.setLineDash([]);x.fillStyle=C.am;x.textAlign='right';x.fillText('target '+tg+' %%',A.X(1.3),A.Y(tg)-5);
const ms=[0.3,0.95,1.1,1.2];for(const k in pts){x.fillStyle=C[col[k]];pts[k].forEach((v,i)=>{x.beginPath();x.arc(A.X(ms[i]),A.Y(v),3.5,0,7);x.fill()});x.fillText(k,A.X(1.2)+14,A.Y(pts[k][3])+3)}
x.fillStyle=C.tx;x.textAlign='left';x.fillText('at M1.1: SM = '+f(1.1).toFixed(1)+' %% (target miss '+(f(1.1)-tg).toFixed(1)+' pts)',A.X(0.25),A.Y(62))}
[S,H,T].forEach(e=>e.oninput=draw);draw();window.addEventListener('themechange',draw);window.addEventListener('resize',draw);''' % json.dumps(pts)
    return b, js
# ---------------------------------------------------------------- 6 dynamic
def p_dyn():
    TR = {r["key"]: r for r in J("layout_trade.json")}
    b = '''<p class="lede">Static stability says the airframe wants to return. Dynamic stability says how: smoothly, with oscillation, or not at all. For SSRC-1 the lateral mode, Dutch roll, is unstable at M1.1 in all five layouts.</p>
    <h3>Two modes that matter here</h3><ul><li><b>Short period.</b> Fast pitch oscillation at nearly constant speed. Governs pilot feel and flutter-like pitch coupling.</li><li><b>Dutch roll.</b> Coupled yaw and roll. Low damping is the usual weakness of a slender body with a small fin.</li></ul>'''
    b += eq(r"\ddot{x}+2\zeta\omega_n\dot{x}+\omega_n^2\,x=0", "Second-order mode: ω<sub>n</sub> natural frequency, ζ damping ratio") + eq(r"x(t)=x_0\,e^{-\zeta\omega_n t}\cos\!\left(\omega_n\sqrt{1-\zeta^2}\;t\right)", "Free response; negative ζ gives growth") + eq(r"t_{2}=\frac{\ln 2}{|\zeta|\,\omega_n}", "Time to double (ζ < 0) or halve (ζ > 0)")
    b += '''<canvas id="cv" style="height:260px"></canvas>
    <canvas id="cp" style="height:170px;margin-top:10px"></canvas>
    <div class="ctl"><label>ω<sub>n</sub> (rad/s) <input id="W" type="range" min="2" max="60" step="0.5" value="28.9"></label><output id="Wo"></output>
    <label>ζ airframe <input id="Z" type="range" min="-0.1" max="0.4" step="0.002" value="-0.028"></label><output id="Zo"></output>
    <label>SAS added Δζ <input id="D" type="range" min="0" max="0.5" step="0.005" value="0"></label><output id="Do"></output></div>
    <div class="ctl"><button class="btn" id="r">REPLAY</button><button class="btn" id="p1">LAYOUT R DUTCH ROLL</button><button class="btn" id="p2">LAYOUT D DUTCH ROLL</button><button class="btn" id="p3">LAYOUT R SHORT PERIOD</button><output id="info" style="color:var(--tx);min-width:300px"></output></div>
    <p class="fn2">Top: yaw angle after a disturbance, ψ(t) = e<sup>−ζω<sub>n</sub>t</sup> cos(ω<sub>d</sub>t), normalised to the first peak. Bottom: aircraft yaw animation (top view), amplitude capped at ±45° for display. Presets use model values at M1.1, 3 km from layout_trade.json: R DR ω<sub>n</sub> 28.9 rad/s, ζ −0.028; D DR 37.1 rad/s, ζ −0.053; R short period 38.1 rad/s, ζ +0.134.</p>'''
    b += "<h3>Why a doubling time of 0.86 s matters</h3><p>Layout R’s Dutch roll at M1.1 has ζ = −0.028 and ω<sub>n</sub> = 28.9 rad/s (4.6 Hz). The doubling time is ln 2 ÷ (0.028 × 28.9) = 0.86 s. A human pilot with 0.2–0.3 s of reaction delay cannot close that loop. Layout D doubles in 0.35 s. An SAS must supply the damping.</p>"
    b += "<h3>The SAS</h3>" + eq(r"\delta_r=-K_r\,r", "Yaw damper: feed yaw rate r to the rudder (here, the all-moving fin)") + eq(r"\zeta_{aug}\approx\zeta+\frac{K_r\,N_{\delta}}{2\,\omega_n}", "Added damping, with N<sub>δ</sub> the fin yaw-moment effectiveness per radian") + """
    <svg viewBox="0 0 640 120" role="img" aria-label="SAS block diagram"><g fill="none" stroke="var(--mu)"><rect x="150" y="40" width="110" height="40" rx="8"/><rect x="330" y="40" width="130" height="40" rx="8"/><rect x="330" y="95" width="130" height="22" rx="8" stroke="var(--am)"/><path d="M20 60h130M260 60h70M460 60h60M520 60v45h-60M330 106h-70v-46" /></g>
    <g><text x="22" y="52">pilot cmd</text><text x="170" y="64" class="lb">actuator</text><text x="352" y="64" class="lb">airframe</text><text x="360" y="110" style="fill:var(--am)">−K r  (gyro)</text><text x="530" y="55">r, β</text></g></svg>
    <p class='fn2'>FIG 6.1 Yaw-rate feedback loop. A rate gyro feeds the actuator. Redundant sensors and a failsafe are needed because the airframe alone cannot be flown.</p>"""
    b += "<h3>Model values for the five layouts at M1.1</h3><div class='tw'><table><tr><th></th><th>SP ω<sub>n</sub> (rad/s)</th><th>SP ζ</th><th>DR ω<sub>n</sub> (rad/s)</th><th>DR ζ</th><th>DR doubling (s)</th></tr>" + "".join(f"<tr><td>{C.NAMES[k]}</td><td>{TR[k]['stab']['1.1']['sp_wn']:.1f}</td><td>{TR[k]['stab']['1.1']['sp_zeta']:.3f}</td><td>{TR[k]['stab']['1.1']['dr_wn']:.1f}</td><td>{TR[k]['stab']['1.1']['dr_zeta']:.3f}</td><td>{0.6931/abs(TR[k]['stab']['1.1']['dr_zeta']*TR[k]['stab']['1.1']['dr_wn']):.2f}</td></tr>" for k in "RABCD") + "</table></div><p class='fn2'>Source: layout_trade.json. Doubling time computed here from ζ and ω<sub>n</sub>.</p>"
    b += "<h3>Further reading</h3><ul><li><a href='https://en.wikipedia.org/wiki/Aircraft_dynamic_modes'>Aircraft dynamic modes (Wikipedia)</a>.</li><li><a href='https://en.wikipedia.org/wiki/Dutch_roll'>Dutch roll</a>; <a href='https://commons.wikimedia.org/wiki/File:DutchRoll_AnimGIF_01.gif'>animation on Wikimedia Commons</a>.</li><li><a href='https://www.aircraftflightmechanics.com/Dynamics/ModesofMotion.html'>Aircraft Flight Mechanics, modes of motion (H. Smith)</a>.</li></ul>"
    js = '''const c=document.getElementById('cv'),cp=document.getElementById('cp');const el={};['W','Z','D'].forEach(i=>el[i]=document.getElementById(i));let t0=performance.now();
function par(){const wn=+el.W.value,z=+el.Z.value+ +el.D.value;document.getElementById('Wo').textContent=wn.toFixed(1);document.getElementById('Zo').textContent=(+el.Z.value).toFixed(3);document.getElementById('Do').textContent=(+el.D.value).toFixed(3);return{wn,z}}
function psi(t,p){const wd=p.wn*Math.sqrt(Math.max(1-p.z*p.z,0.0001));return Math.exp(-p.z*p.wn*t)*Math.cos(wd*t)}
function draw(now){const p=par(),C=W.col();const T=Math.min(5,Math.max(1.5,6/Math.max(Math.abs(p.z*p.wn),0.5)));const tt=((now-t0)/1000*(T/4))%(T*1.15);
{const{x,w,h}=W.fit(c,260);const ymax=3;const A=W.axes(x,{L:50,R:14,T:12,B:36,w,h,x0:0,x1:T,y0:-ymax,y1:ymax,xt:[0,1,2,3,4,5].filter(v=>v<=T),yt:[-3,-2,-1,0,1,2,3],xl:'time, s',yl:'yaw (relative)'});
x.strokeStyle=C.c1;x.lineWidth=2;x.beginPath();let first=true;for(let s=0;s<=Math.min(tt,T);s+=T/600){const X=A.X(s),Y=A.Y(Math.max(-ymax,Math.min(ymax,psi(s,p))));first?x.moveTo(X,Y):x.lineTo(X,Y);first=false}x.stroke();
x.strokeStyle=C.mu;x.setLineDash([3,3]);x.beginPath();for(let s=0;s<=T;s+=T/200){const e=Math.exp(-p.z*p.wn*s);const X=A.X(s);s?x.lineTo(X,A.Y(Math.min(ymax,e))):x.moveTo(X,A.Y(Math.min(ymax,e)))}x.stroke();x.setLineDash([]);
const dbl=p.z*p.wn;document.getElementById('info').textContent=dbl<0?'unstable: doubles every '+(0.6931/-dbl).toFixed(2)+' s':'stable: halves every '+(dbl>0?(0.6931/dbl).toFixed(2):'∞')+' s';}
{const{x,w,h}=W.fit(cp,170);x.clearRect(0,0,w,h);const ang=Math.max(-45,Math.min(45,psi(Math.min(tt,T),p)*20))*Math.PI/180;x.save();x.translate(w/2,h/2);x.rotate(ang);x.fillStyle=C.c1;x.strokeStyle=C.tx;x.lineWidth=1;x.beginPath();x.moveTo(110,0);x.lineTo(-90,-10);x.lineTo(-100,-8);x.lineTo(-100,8);x.lineTo(-90,10);x.closePath();x.fill();x.beginPath();x.moveTo(30,0);x.lineTo(-45,-55);x.lineTo(-70,-55);x.lineTo(-70,55);x.lineTo(-45,55);x.closePath();x.globalAlpha=0.8;x.fill();x.globalAlpha=1;x.stroke();x.restore();x.strokeStyle=C.mu;x.setLineDash([4,3]);x.beginPath();x.moveTo(w/2-130,h/2);x.lineTo(w/2+130,h/2);x.stroke();x.setLineDash([])}
requestAnimationFrame(draw)}
requestAnimationFrame(draw);document.getElementById('r').onclick=()=>t0=performance.now();
const set=(wn,z)=>{el.W.value=wn;el.Z.value=z;el.D.value=0;t0=performance.now()};document.getElementById('p1').onclick=()=>set(28.9,-0.028);document.getElementById('p2').onclick=()=>set(37.1,-0.053);document.getElementById('p3').onclick=()=>set(38.1,0.134);
window.addEventListener('themechange',()=>{});'''
    return b, js
