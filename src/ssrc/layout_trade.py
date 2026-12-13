"""Configuration trade study: wing/tail layouts evaluated with the SSRC models (python3 -m ssrc.layout_trade -> analysis/layout_trade.json).
Candidates R (Rev D), A (trapezoid wing + small tail), B (tailless delta), C (canard-delta), D (A with the engine 0.4 m further forward).
Every layout: wing root placed for 10 % subsonic static margin (8 % for the tailless), same engine, fuselage, fin, mass model (areal densities
scaled with Raymer area/AR exponents), same drag model: body CFD table + friction + wing/tail increment scaled with sum(area*(t/c)^2) + trim drag.
FIRST-ORDER: no sweep credit on wave drag, canard downwash/upwash and elevon effectiveness are assumed values (listed in SPEC)."""
import copy, json, os, numpy as np
from .design import Design, load, ROOT
from .stability import Stab, modes, _cla_surface
from .mass import components
from .performance import Perf
from .aero import Aero
from .atmos import isa, G0
from .flutter import martin_Mf, sandwich_GE, KNOCK, RHO_SKIN

CAP = 24.9
FLUT_REQ = 1.30
SPEC = [
 dict(key="R", name="R: Rev D (clipped delta + aft tail)", kind="conv", wing=None, htail=None, cl_aero=1.3, d_max=20.0),
 dict(key="A", name="A: trapezoid wing + small aft tail", kind="conv", wing=dict(area=0.20, aspect_ratio=2.3, taper=0.25), htail=dict(area=0.065, aspect_ratio=2.2, taper=0.3), cl_aero=1.2, d_max=20.0),
 dict(key="B", name="B: tailless delta (elevons)", kind="tailless", wing=dict(area=0.30, aspect_ratio=1.5, taper=0.10), htail=dict(area=0.004, aspect_ratio=2.0, taper=0.3), cl_aero=1.3, d_max=20.0, elev_frac=0.25, tau=0.5, sm=0.08),
 dict(key="C", name="C: canard-delta", kind="canard", wing=dict(area=0.25, aspect_ratio=1.6, taper=0.10), htail=dict(area=0.004, aspect_ratio=2.0, taper=0.3), canard=dict(area=0.035, ar=1.8, taper=0.4, x_le=0.62), cl_aero=1.3, d_max=20.0, sm=0.03),
 dict(key="D", name="D: A with engine 0.4 m forward", kind="conv", wing=dict(area=0.20, aspect_ratio=2.3, taper=0.25), htail=dict(area=0.065, aspect_ratio=2.2, taper=0.3), engine=dict(tail_gap=0.5), aft_table="aft_tab_tg50.json", cl_aero=1.2, d_max=20.0),
]
TS_BASE = dict(wing=0.66, htail=0.90, canard=0.90)       # mm per face

def jl(n): return json.load(open(os.path.join(ROOT, "analysis", n)))

def build_params(base, s):
    P = copy.deepcopy(base); L = P["fuselage"]["length"]
    if s.get("wing"): P["wing"].update(s["wing"])
    if s.get("htail"): P["htail"].update(s["htail"])
    if s.get("engine"): P["engine"].update(s["engine"]); P["engine"]["install_loss"] = 0.94-0.025*(P["engine"]["tail_gap"]-0.1)
    if s.get("aft_table"):
        t = jl(s["aft_table"]); P["cfd_fuselage"]["table"] = {k: dict(DoQ=v["DoQ"], f=v["f"], lip_N=v["lip_N"], body_N=v["body_N"], base_N=v["base_N"]) for k, v in t.items()}
    if s.get("htail"):
        cr = Design(P).htail["cr"]; P["htail"]["x_le_root_frac"] = float((L-cr-0.01)/L)
    # wing/tail increment of the CFD drag model scales with sum(area*(t/c)^2)
    ref = base["wing"]["area"]*base["wing"]["tc"]**2+base["htail"]["area"]*base["htail"]["tc"]**2
    new = P["wing"]["area"]*P["wing"]["tc"]**2+P["htail"]["area"]*P["htail"]["tc"]**2
    c = s.get("canard")
    if c: new += c["area"]*0.04**2
    w = P["cfd_wing_tail"]; hz = 84.359/(84.359+63.3); w["other_DoQ"] = w["other_DoQ"]*((1-hz)+hz*new/ref)
    return P

def mass_rows(d, s):
    P = d.p; rows = [list(r) for r in components(d)]
    w0, ar0 = 0.17, 1.6; f_w = (d.wing["area"]/w0)**(-0.351)*(d.wing["ar"]/ar0)**0.5
    for r in rows:
        if r[0].startswith("Wing"): r[1] *= f_w
        if r[0].startswith("Horizontal tail"):
            r[1] = 0.0 if s["kind"] != "conv" else r[1]*(d.htail["area"]/0.112)**(-0.351)*(d.htail["ar"]/1.8)**0.5
    if s["kind"] == "tailless":
        rows.append(["Elevon hinges/actuators (+0.15 kg)", 0.15, d.wing["x_le"]+0.9*d.wing["cr"], 0.0])
    if s["kind"] == "canard":
        c = s["canard"]; sc = c["area"]; m = 6.0*sc*(c["ar"]/1.8)**0.5+0.25
        rows.append(["Canard + servo", m, c["x_le"]+0.15, 0.0])
        if s.get("fuel_transfer_kg"): rows.append(["Fuel transfer: second tank, pump, valve (CG management)", s["fuel_transfer_kg"], 0.5*d.L, 0.0])
        if s.get("elevon_kg"): rows.append(["Wing elevons: hinges/actuators (roll control, no tail)", s["elevon_kg"], d.wing["x_le"]+0.9*d.wing["cr"], 0.0])
    return rows

def roll(rows, d):
    m = sum(r[1] for r in rows); xcg = sum(r[1]*r[2] for r in rows)/m; zcg = sum(r[1]*r[3] for r in rows)/m
    Iyy = sum(r[1]*((r[2]-xcg)**2+(r[3]-zcg)**2) for r in rows)+0.03*m*d.L**2/12*0.3
    Izz = sum(r[1]*(r[2]-xcg)**2 for r in rows)+0.03*m*d.L**2/12*0.3
    Ixx = sum(r[1]*(0.10+(0.25 if ('Wing' in r[0] or 'tail' in r[0].lower()) else 0.0)**2) for r in rows)*0.55
    return dict(mass=m, x_cg=xcg, z_cg=zcg, Ixx=Ixx, Iyy=Iyy, Izz=Izz, rows=rows)

class Layout:
    def __init__(self, base, s, place=True):
        self.s = s; self.base = base; self.P = build_params(base, s)
        if place: self.place()
        self.d = Design(self.P); self.ms = roll(mass_rows(self.d, s), self.d); self.st = Stab(self.d, mass_state=self.ms)
    def place(self):
        L = self.P["fuselage"]["length"]; tgt = self.s.get("sm", 0.10); lo, hi = 0.30*L, 0.93*L-0.15
        for _ in range(40):
            m = 0.5*(lo+hi); self.P["wing"]["x_le_root_frac"] = m/L
            d = Design(self.P); ms = roll(mass_rows(d, self.s), d); st = Stab(d, mass_state=ms)
            sm = self.pitch(0.3, 0.0, d=d, st=st, ms=ms)["SM"]
            if sm < tgt: lo = m
            else: hi = m
        self.P["wing"]["x_le_root_frac"] = 0.5*(lo+hi)/L
    # ---------------- pitch derivatives (wing-body from Stab; tail/canard/elevon composed here)
    def pitch(self, M, h, d=None, st=None, ms=None):
        d = d or self.d; st = st or self.st; ms = ms or self.ms; s = self.s
        D = st.derivs(M, h); S, c = d.wing["area"], d.wing["mac"]; xcg = ms["x_cg"]
        CLa, Cm_a, Cm_d, CLd = D["CLa"], D["Cm_a"], D["Cm_d"], D["CLd"]
        Cm_q = -2*D["CLa_t"]*((st.x_t-xcg)/c)**2-0.6*(st.VB/(S*c))*0.5-1.0*D["CLa_wb"]*(((xcg-D["x_ac"])/c)**2+1/12.0)
        out = dict(CLa_wb=D["CLa_wb"], CLa_t=D["CLa_t"], x_ac=D["x_ac"], Cn_b=D["Cn_b"], Cy_b=D["Cy_b"])
        if s["kind"] == "tailless":
            tau = s.get("tau", 0.5)*(1.0 if M < 0.9 else 0.85)
            CLd_e = _cla_surface(M, d.wing["ar"], d.wing["sweep_le"], d.wing["taper"])*s["elev_frac"]*tau
            x_e = d.wing["x_le"]+d.wing["cr"]-0.08*d.wing["cr"]-0.02
            CLd, Cm_d = CLd_e, -CLd_e*(x_e-xcg)/c; Cm_a = Cm_a-(-D["CLa_t"]*(st.x_t-xcg)/c); CLa = CLa-D["CLa_t"]
            out.update(surf="elevon", lever=x_e-xcg, S_s=s["elev_frac"]*S, b_s=d.wing["span"]*0.8, c_s=0.18*d.wing["cr"], Ch=-0.45)
        elif s["kind"] == "canard":
            cn = s["canard"]; cc = np.sqrt(cn["ar"]*cn["area"]); cr_c = 2*cn["area"]/(cc*(1+cn["taper"])); sw = np.arctan((cr_c*(1-cn["taper"]))/(cc/2))
            mac_c = (2/3)*cr_c*(1+cn["taper"]+cn["taper"]**2)/(1+cn["taper"]); x_c = cn["x_le"]+0.35*cr_c+0.45*mac_c*0+0.0
            cla_c = _cla_surface(M, cn["ar"], sw, cn["taper"])*(cn["area"]/S)*1.1       # +10 % wing/body upwash (ASSUMED)
            arm = (xcg-x_c)/c
            Cm_a = Cm_a-(-D["CLa_t"]*(st.x_t-xcg)/c)+cla_c*arm; CLa = CLa-D["CLa_t"]+cla_c; Cm_d = cla_c*arm; CLd = cla_c
            Cm_q = Cm_q+2*D["CLa_t"]*((st.x_t-xcg)/c)**2-2*cla_c*arm**2
            out.update(surf="canard", lever=xcg-x_c, S_s=cn["area"], b_s=cc, c_s=mac_c, Ch=None, CLa_c=cla_c)
        else:
            out.update(surf="tail", lever=st.x_t-xcg, S_s=d.htail["area"], b_s=d.htail["span"], c_s=d.htail["mac"], Ch=None)
        out.update(CLa=CLa, Cm_a=Cm_a, Cm_d=Cm_d, CLd=CLd, Cm_q=Cm_q, SM=-Cm_a/CLa)
        return out
    def trim_limits(self, M, h, CL):
        """alpha, delta [deg] for level trim at CL; and the trim-limited maximum CL at the control limit."""
        D = self.pitch(M, h); A = np.array([[D["CLa"], D["CLd"]], [D["Cm_a"], D["Cm_d"]]]); al, de = np.linalg.solve(A, [CL, 0.0])
        dm = np.radians(self.s["d_max"])
        # maximum trimmed CL: scan alpha; delta from Cm=0; require |delta|<=dm and (canard) local alpha<=25 deg
        CLm = 0.0
        for a in np.radians(np.linspace(0, 30, 301)):
            de_t = -D["Cm_a"]*a/D["Cm_d"]
            if abs(de_t) > dm: break
            if self.s["kind"] == "canard" and a+de_t > np.radians(25.0): break
            CLm = D["CLa"]*a+D["CLd"]*de_t
        CLm = min(CLm, self.s["cl_aero"])
        return np.degrees(al), np.degrees(de), CLm, D

def flutter(L):
    d = L.d; out = {}; add = 0.0
    for nm, srf, panel_ar in (("wing", d.wing, d.wing["ar"]/2), ("htail", d.htail, d.htail["ar"]/2)):
        if nm == "htail" and L.s["kind"] != "conv": continue
        cm = 0.5*(srf["cr"]+srf["ct"]); h = srf["tc"]*cm; res = {}
        for tag, hh, MD in (("3 km", 3000.0, 1.3), ("sea level", 0.0, 1.2)):
            p = float(isa(hh)[1])
            def ratio(ts): return martin_Mf(panel_ar, srf["taper"], srf["tc"], KNOCK*sandwich_GE(ts*1e-3, h), p)/MD
            res[tag] = ratio(TS_BASE[nm] if nm != "wing" else L.P.get("wing_structure", {}).get("ts_mm", TS_BASE["wing"]))
        r = min(res.values()); lo, hi = 0.2, 6.0
        for _ in range(40):
            m = 0.5*(lo+hi)
            if min(martin_Mf(panel_ar, srf["taper"], srf["tc"], KNOCK*sandwich_GE(m*1e-3, h), float(isa(hh)[1]))/MD for hh, MD in ((3000.0, 1.3), (0.0, 1.2))) >= FLUT_REQ: hi = m
            else: lo = m
        ts_req = hi; dm = max(0.0, (ts_req-TS_BASE[nm])*1e-3*2*srf["area"]*RHO_SKIN)
        out[nm] = dict(ratio=r, ts_req_mm=ts_req, mass_add=dm); add += dm
    if L.s["kind"] == "canard":
        cn = L.s["canard"]; cc = np.sqrt(cn["ar"]*cn["area"]); cr_c = 2*cn["area"]/(cc*(1+cn["taper"])); h = 0.04*0.5*cr_c*(1+cn["taper"])
        res = min(martin_Mf(cn["ar"]/2, cn["taper"], 0.04, KNOCK*sandwich_GE(TS_BASE["canard"]*1e-3, h), float(isa(hh)[1]))/MD for hh, MD in ((3000.0, 1.3), (0.0, 1.2)))
        out["canard"] = dict(ratio=res, ts_req_mm=None, mass_add=0.0)
    out["min_ratio"] = min(v["ratio"] for v in out.values()); out["mass_add"] = add
    return out

def evaluate(base, s, L=None):
    L = L or Layout(base, s); d = L.d; ms = L.ms; P = L.P; fl = flutter(L); fuel = P["mass_kg"]["fuel"]
    mass = ms["mass"]+fl["mass_add"]; m_mid = mass-0.5*fuel; m_land = mass-0.85*fuel
    A = Aero(d); pf = Perf(d, A); S = d.wing["area"]; res = dict(key=s["key"], name=s["name"], mass=mass, margin=CAP-mass, x_cg=ms["x_cg"], flutter=fl)
    res["geom"] = dict(wing_area=S, span=d.wing["span"], ar=d.wing["ar"], cr=d.wing["cr"], wing_x_le=d.wing["x_le"], htail_area=(d.htail["area"] if s["kind"] == "conv" else 0.0), htail_x_le=d.htail["x_le"],
                       tail_arm=(L.st.x_t-ms["x_cg"]) if s["kind"] == "conv" else None, canard=s.get("canard"), eng_face=d.x_eng_face, wing_load_psf=mass*G0/S/47.88)
    # --- performance incl. trim drag
    inst = P["engine"]["install_loss"]; td = {}
    for h in (3000.0, 5000.0):
        for M in (1.02, 1.1):
            T = d.engine.perf(M, h, install=inst)[0]; Dr = pf.drag(M, h, m_mid)
            q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; CL = m_mid*G0/(q*S)
            al, de, CLm, Dd = L.trim_limits(M, h, CL)
            # control-surface lift for trim -> induced drag of the surface
            dr_, ar_ = np.radians(de), np.radians(al)
            if Dd["surf"] == "tail": Ls = q*S*(Dd["CLa_t"]*ar_+Dd["CLd"]*dr_)
            elif Dd["surf"] == "elevon": Ls = q*S*Dd["CLd"]*dr_
            else: Ls = q*S*(Dd["CLa_c"]*ar_+Dd["CLd"]*dr_)
            Dtrim = Ls**2/(q*np.pi*Dd["b_s"]**2*0.7)
            td[f"{int(h)}_{M}"] = float(T/(Dr+Dtrim)); td[f"D_{int(h)}_{M}"] = float(Dr); td[f"Dtrim_{int(h)}_{M}"] = float(Dtrim); td[f"T_{int(h)}_{M}"] = float(T); td[f"de_{int(h)}_{M}"] = float(de)
    res["perf"] = td
    # --- stability / control by Mach
    stab = {}
    for M in (0.3, 0.95, 1.1, 1.2):
        h = 0.0 if M < 0.5 else 3000.0
        T_, p, rho, a_, mu = isa(h); V = M*float(a_); q = 0.5*float(rho)*V*V; CL = m_mid*G0/(q*S)
        al, de, CLm, Dd = L.trim_limits(M, h, CL)
        Ma = q*S*d.wing["mac"]*Dd["Cm_a"]/ms["Iyy"]; Mq = q*S*d.wing["mac"]**2/(2*V)*Dd["Cm_q"]/ms["Iyy"]; Za = -q*S*Dd["CLa"]/(m_mid*V)
        Am = np.array([[Za, 1.0], [Ma, Mq]]); ev = np.linalg.eigvals(Am); wn = np.sqrt(abs(np.linalg.det(Am))); ze = -(ev.real.sum()/2)/wn
        Mx = modes(Stab(d, mass_state=ms), M, h)
        # n at control limit at this Mach: pull-up g capability (CL max trimmed / CL level)
        stab[str(M)] = dict(SM=float(Dd["SM"]*100), Cn_b=float(Dd["Cn_b"]), de=float(de), alpha=float(al), n_max=float(CLm/CL), CLm=float(CLm), sp_wn=float(wn), sp_zeta=float(ze), dr_zeta=float(Mx["dr_zeta"]), dr_wn=float(Mx["dr_wn"]), CL=float(CL))
        # hinge moment at 3 g pull in this Mach (only M1.1 used)
        if M == 1.1:
            al3, de3, _, D3 = L.trim_limits(M, h, 3*CL); qd = q
            if D3["Ch"] is None:   # all-moving surface: hinge about 40 % chord, centre of pressure at 45 % supersonic
                cla_s = D3["CLd"]*S/D3["S_s"]; a_t = abs(np.radians(de3))+(abs(np.radians(al3))*0.7 if D3["surf"] == "tail" else abs(np.radians(al3)))
                H = qd*(D3["S_s"]/2)*cla_s*a_t*(0.45-0.40)*D3["c_s"]
            else:
                H = qd*(D3["S_s"]/2)*D3["c_s"]*abs(D3["Ch"])*abs(np.radians(de3))
            stab["H3g_Nm"] = float(H); stab["de3g"] = float(de3); stab["auth3g"] = float(abs(de3)/s["d_max"])
    res["stab"] = stab
    # --- landing: trim-limited CLmax, stall and approach speed
    ap = {}
    al, de, CLm, Dd = L.trim_limits(0.2, 0.0, 0.5)
    rho0 = float(isa(0.0)[2]); Vs = np.sqrt(2*m_land*G0/(rho0*S*CLm)); res["landing"] = dict(CLmax_trim=float(CLm), Vs_kt=float(Vs*1.9438), Vapp_kt=float(1.3*Vs*1.9438), Vtd_kt=float(1.15*Vs*1.9438),
                  de_at_approach=float(trim_at := L.trim_limits(0.2, 0.0, 2*m_land*G0/(rho0*(1.3*Vs)**2*S))[1]), d_max=s["d_max"])
    return res

def run():
    base = load(); out = [evaluate(base, s) for s in SPEC if not s.get('aft_table') or os.path.exists(os.path.join(ROOT, 'analysis', s['aft_table']))]
    json.dump(out, open(os.path.join(ROOT, "analysis", "layout_trade.json"), "w"), indent=1, default=float)
    for r in out:
        print(r["key"], "m %.2f xcg %.2f" % (r["mass"], r["x_cg"]), "TD3k1.1 %.2f TD5k1.1 %.2f" % (r["perf"]["3000_1.1"], r["perf"]["5000_1.1"]), "SM", {k: round(v["SM"]) for k, v in r["stab"].items() if isinstance(v, dict)},
              "nmax1.1 %.1f" % r["stab"]["1.1"]["n_max"], "H3g %.2f" % r["stab"]["H3g_Nm"], "Vapp %.0f kt CLmax %.2f de_app %.1f" % (r["landing"]["Vapp_kt"], r["landing"]["CLmax_trim"], r["landing"]["de_at_approach"]),
              "SPz %.2f DRz %.2f" % (r["stab"]["1.1"]["sp_zeta"], r["stab"]["1.1"]["dr_zeta"]), "flut %.2f" % r["flutter"]["min_ratio"])
if __name__ == "__main__": run()
