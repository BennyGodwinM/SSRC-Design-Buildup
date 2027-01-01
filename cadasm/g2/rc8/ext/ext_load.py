"""Independent gear-extension air-load model (thread 'Verify gear extension air load', 2027-01-01).
Crossflow principle on leg segments + oriented bluff wheel, about the skew axis of gear_rc8/gear_d3_kin.json. Body axes x aft, y right, z up.
Moment sign: + = toward STOW (same sense as rotation by +a about kk that carries We to Ws). usage: python3 ext_load.py  -> ext_load.json"""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
KIN = os.path.join(H, "..", "..", "out", "oml3d", "gear_rc8", "gear_d3_kin.json")
d = json.load(open(KIN)); P = np.array(d["P"]); We = np.array(d["W_ext"]); Ws = np.array(d["W_stow"]); kk = np.array(d["skew_axis_dir"]); Th = np.radians(d["skew_axis_angle_deg"])
L = np.linalg.norm(We-P); t0 = (We-P)/L
def rotk(v, a): return v*np.cos(a)+np.cross(kk, v)*np.sin(a)+kk*(kk@v)*(1-np.cos(a))
RHO = 1.225; KT = 0.5144
# baseline component set (ASSUMED sizes from gear_d3 / rc8 notes); s = distance from pivot along leg (m)
BASE = dict(
    tube=dict(s0=0.04, s1=0.18, dia=0.016, cdn=1.0),      # 7075 16x1.5 oleo tube (rc8), root stub inside
    rod=dict(s0=0.18, s1=0.30, dia=0.010, cdn=1.0),       # 10 mm Ti rod (torque link small, see extra)
    fork=dict(s0=0.30, s1=0.322, dia=0.020, cdn=1.0),      # knuckle block / fork above the wheel, ~20 mm wide (wheel top is at s 0.322)
    wheel=dict(D=0.050, W=0.020, cd_tr=0.80, cd_ax=1.00), # Cd on D*W (transverse), on pi/4 D^2 (axis along flow)
    brace=dict(s=0.10, cda=0.0003),                       # folding brace links + rod ends in the slipstream, ASSUMED
    torque_link=dict(s=0.24, cda=0.00015),
)
FAIR = dict(cdn=0.15)  # 3:1 lenticular 54x18 clip-on, Cd on 18 mm thickness: best 0.15, band 0.10-0.30 (ASSUMED, Hoerner strut data recalled, not re-fetched)
def wheel_axis(a):
    a1 = np.cross(kk, [0, 0, 1.0]); return rotk(np.array([0, 1.0, 0]), a)  # axle starts along y, swings with the leg
def moment(V_kt, alpha_deg, a, comp=BASE, kv=1.0, faired=False, fair_len=(0.04, 0.30), beta_deg=0.0, extra=1.0):
    """moment about kk (N m), + toward stow, for leg angle a (rad) from the down stop. returns (M, Fx_total)"""
    q = 0.5*RHO*(V_kt*KT*kv)**2; al = np.radians(alpha_deg); be = np.radians(beta_deg)
    u = np.array([np.cos(al)*np.cos(be), np.sin(be), np.sin(al)*np.cos(be)]); u /= np.linalg.norm(u)  # air velocity direction relative to the body (aft and up for +alpha)
    M = 0.0; Fx = 0.0
    tt = rotk(t0, a)
    def seg(s0, s1, dia, cdn, n=12):
        nonlocal M, Fx
        ss = np.linspace(s0, s1, n+1); sm = 0.5*(ss[1:]+ss[:-1]); ds = np.diff(ss)
        up = u-(u@tt)*tt; sg = np.linalg.norm(up)
        if sg < 1e-9: return
        F1 = q*cdn*dia*sg*up   # per metre (crossflow: |up| * up)
        for s_, d_ in zip(sm, ds):
            r = tt*s_; F = F1*d_; M += np.cross(r, F)@kk; Fx += F[0]
    for k in ("tube", "rod", "fork"):
        c = comp[k]; cdn = c["cdn"]
        if faired and k == "tube":
            lo, hi = fair_len; seg(c["s0"], min(lo, c["s1"]), c["dia"], cdn) if lo > c["s0"] else None
            seg(max(lo, c["s0"]), min(hi, c["s1"]), 0.018, comp.get('fair_cd', FAIR['cdn'])); continue
        if faired and k == "rod":
            seg(c["s0"], min(fair_len[1], c["s1"]), 0.018, comp.get('fair_cd', FAIR['cdn'])); seg(max(fair_len[1], c["s0"]), c["s1"], c["dia"], cdn) if fair_len[1] < c["s1"] else None; continue
        seg(c["s0"], c["s1"], c["dia"], cdn)
    # wheel: oriented bluff cylinder, axis = swing of the extended axle (y) about kk
    w = comp["wheel"]; ax = rotk(np.array([0, 1.0, 0]), a); cth = abs(ax@u); sth = np.sqrt(max(0, 1-cth**2))
    CdA = w["cd_tr"]*w["D"]*w["W"]*sth**2 + w["cd_ax"]*np.pi/4*w["D"]**2*cth**2
    rw = rotk(We-P, a); F = q*CdA*u*extra; M += np.cross(rw, F)@kk; Fx += F[0]
    for k in ("brace", "torque_link"):
        c = comp[k]; F = q*c["cda"]*u; M += np.cross(tt*c["s"], F)@kk; Fx += F[0]
    return M, Fx
def gravity(a, m=0.30, sl=0.63, n=1.0):
    """gravity moment about kk, + toward stow (leg CG at sl*leg length), load factor n"""
    return np.cross(rotk(We-P, a)*sl, [0, 0, -m*9.81*n])@kk
if __name__ == "__main__":
    # sign check
    print("rot(We-P, Th) vs Ws-P err mm:", np.linalg.norm(rotk(We-P, Th)-(Ws-P))*1000)
    print("aft force on wheel, extended: M =", np.cross(We-P, [1, 0, 0])@kk, "per N (+ = toward stow)")
    print("gravity (extended) per 1 g:", gravity(0.0), " at half stroke:", gravity(Th/2), " near stow:", gravity(Th))
    for lab, kw in (("unfaired", {}), ("faired", dict(faired=True))):
        for V in (118, 126, 140, 150):
            print(lab, V, [round(moment(V, al, a, **kw)[0], 3) for al in (0, 8) for a in (0, Th/2, Th*0.9)])
