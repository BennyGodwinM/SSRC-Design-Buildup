"""Rev E: canard-delta configuration (layout C of the trade study) as a first-class parametric design.
Single source: params/ssrc1_revE.json (generated here from params/ssrc1.json + REVE spec). Everything downstream (CAD, OpenVSP/AVL/FreeCAD, VLM,
stability, SAS, workbook) reads it.  Run `python3 -m ssrc.reve build` to (re)generate params + `python3 -m ssrc.reve_analysis` for analyses.
Layout kind 'canard': main wing = delta carrying lift, small all-moving canard ahead of CG for trim/pitch control, no horizontal tail (0.004 m2 placeholder in Design)."""
import copy, json, os, numpy as np
from .design import Design, load, ROOT, _surface
from .layout_trade import Layout, SPEC, build_params, mass_rows, roll
from . import vlm

REV = os.environ.get("SSRC_REV", "E")   # "F" = Rev F compact airframe (params/revF_spec.json); all other modules read PARAMS_E so the whole chain follows
PARAMS_E = os.path.join(ROOT, "params", "ssrc1_rev%s.json" % REV)
# --- Rev E design choices (see docs/revE/REVE.md). Fuel tanks: forward (x_fwd) and aft (x_aft) with transfer pump.
REVE = dict(wing_x_le_m=1.8372, elevon=dict(chord_frac=0.38, span_frac=0.80, de_max_deg=5.0, balance_arm=0.10), fuel_kg=4.5, fuel_bulge_m=0.0040, inlet_throat_len_m=0.05, engine_tail_gap_m=0.5, aft_taper_frac=0.45, canard=dict(area=0.045, ar=1.8, taper=0.4, x_le=0.62, tc=0.04), wing=dict(area=0.25, aspect_ratio=1.6, taper=0.10),
            sm_target_low=0.03, fuel_policy="forward", sm_target_landing=0.03, wing_te_clear_m=0.04, fin_area=0.11, fuel_x_fwd_frac=0.364, fuel_x_aft_frac=0.62, interference_k=1.0)

if REV[0] in "FG":   # Rev F/G spec: overrides of REVE and of the base fuselage length (python3 -m ssrc.reve_f_resize chose R4)
    _F = json.load(open(os.path.join(ROOT, "params", "rev%s_spec.json" % REV))); REVE.update(_F["REVE"])

def spec_C():
    s = copy.deepcopy([x for x in SPEC if x["key"] == "C"][0]); s["wing"].update(REVE["wing"]); s["canard"] = dict(REVE["canard"]); s["sm"] = REVE["sm_target_low"]; s["elevon_kg"] = 0.15; s["fuel_transfer_kg"] = 0.25 if REVE["fuel_policy"] == "transfer" else 0.0
    return s

def build(base=None, write=True):
    base = base or load()
    if REV[0] in "FG": base = copy.deepcopy(base); base["fuselage"]["length"] = _F["length_m"]
    s = spec_C(); L = Layout(base, s); P = L.P
    if REV[0] in "FG" and _F.get("engine_model"): P["engine"]["model"] = _F["engine_model"]   # Rev G: P550 + reheat module (tail gap holds the 0.65 m reheat liner)
    if REV[0] in "FG" and _F.get("cfd_inc_scale"): P["cfd_inc_scale"] = _F["cfd_inc_scale"]   # Rev G.2 transonic increment calibration (aero.py)
    P["engine"]["tail_gap"] = REVE["engine_tail_gap_m"]; P["engine"]["aft_taper_frac"] = REVE["aft_taper_frac"]   # Rev E.3: engine 0.2 m further forward, taper starts 45 % along the engine (casing clash; axisymmetric CFD analysis/aft_study.json w4_tg50_fr45: 248 N vs 259 N for tg 0.3 / 20 %, 544 N for a cylindrical casing at tg 0.3)
    fb = REVE["fuel_bulge_m"]   # shell radius growth (fuselage.shell_bump_dr_m, applied in design.py after the duct max) over x 0.3 m to the 0.15 m stop for fuel volume (fuel thread PR #25: +2.25 mm gives 5.13 L net, +6 N drag)
    P["fuselage"]["shell_bump_dr_m"] = fb
    P["mass_kg"]["fuel"] = REVE["fuel_kg"]   # mission analysis (PR #37): 4.5 kg load at 5 km (4.9 kg at 4 km), 5.0 kg tank
    if REVE.get("tipfins", True): P["tipfins"] = json.load(open(os.path.join(ROOT, "params", "tipfins.json")))   # Rev E.4: outboard up/down fin pairs replace the centre fin (fin thread PR #40); vtail block kept for the drag table and CAD stub
    P["elevon"] = dict(REVE["elevon"])   # roll-control baseline (Rev E.3): balanced pivoting elevons, larger chord and span; avionics PR #39 DA 26 per elevon
    P["inlet"]["throat_len_m"] = REVE["inlet_throat_len_m"]   # PR #27: 0.05 m throat, ~2.4 deg diffuser; blow-in doors ~2 in2 aft of the lip needed (not modelled)
    P["name"] = "SSRC-1 Rev %s (canard-delta)" % REV if REV[0] in "FG" else "SSRC-1 Rev E (canard-delta)"; P["layout"] = dict(kind="canard", canard=s["canard"], fuel_x_fwd_frac=REVE["fuel_x_fwd_frac"], fuel_x_aft_frac=(REVE["fuel_x_aft_frac"] if REVE["fuel_policy"] == "transfer" else REVE["fuel_x_fwd_frac"]), fuel_policy=REVE["fuel_policy"], interference_k=REVE["interference_k"],
                                                              _doc="Rev E: canard-delta, chosen by the layout trade (trade/ + analysis/trade_score.json). htail block is a 0.004 m2 placeholder (no tail).")
    P["layout"]["no_rudder"] = True   # SAS thread PR #38: no rudder, yaw by differential elevon (rudder servos and 12 V DC-DC dropped from the bill of mass)
    # fin: 0.09 -> 0.11 m2 (landing Dutch roll: Cn_beta 0.09 at 15 % fuel is unstable, 0.33 is not); fin CFD table scales with area (drag ~ area x (t/c)^2)
    k = REVE["fin_area"]/P["vtail"]["area"]; P["vtail"]["area"] = REVE["fin_area"]
    P["cfd_wing_tail"]["fin_table"] = {m: v*k for m, v in P["cfd_wing_tail"]["fin_table"].items()}
    P["vtail"]["x_le_root_frac"] = float((P["fuselage"]["length"]-Design(P).vtail["cr"]-0.01)/P["fuselage"]["length"])
    from .fin_family import min_ts
    P["fin_structure"]["ts_mm"] = float(min_ts(P, P["vtail"]["area"], P["vtail"]["tc"], 1.30, ar=P["vtail"]["aspect_ratio"], taper=P["vtail"]["taper"]))   # fin skin re-solved for flutter ratio 1.30
    # MR7: wing skin 0.66 -> 0.55 mm per face (flutter screen needs only 0.2 mm; strength margin >10x), -0.088 kg (2 faces x 0.25 m2 x 0.11 mm x 1600 kg/m3)
    P["mass_reductions"] = list(P["mass_reductions"])+[dict(id="MR7", row="Wing", kg=0.088, text="Rev E: wing skin per face 0.66 to 0.55 mm (flutter screen requires 0.2 mm)", risk="Skin buckling and panel flutter; rerun FEA with the new wing position")]
    P["wing_structure"]["ts_mm"] = 0.55
    P = place_wing(P, REVE["sm_target_landing"])   # sm_target_landing = None pins the wing at the aft (TE) limit: the CFD shows supersonic stability needs the neutral point as far aft as possible
    if REVE.get("wing_x_le_m") is not None:   # Rev E.6: A1 adopted by Benny (wing 0.10 m forward, canard 0.045 m2, tip fins move with the wing); overrides the landing-SM placement above
        x_old = P["wing"]["x_le_root_frac"]*P["fuselage"]["length"]; P["wing"]["x_le_root_frac"] = float(REVE["wing_x_le_m"]/P["fuselage"]["length"])
        for f in P.get("tipfins", {}).get("fins", []): f["x_le_root_m"] += REVE["wing_x_le_m"]-1.9372   # overlay positions are for the E.5 wing LE 1.9372 m
    if REV[0] in "FG":
        from .massprops.revf import LEV as _LEV
        P["revF"] = dict(sL=_F.get("mass_length_m", _F["length_m"])/2.8, sS=_F.get("sS", 0.8), fuel_kg=REVE["fuel_kg"], main_x_m=_F.get("main_x_m"), levers=([l[0] for l in _LEV if l[0] not in _F.get("levers_exclude", []) and not l[0].startswith("N")]+_F.get("levers_add", [])) if (_F.get("levers_exclude") or _F.get("levers_add")) else None)
    if write: json.dump(P, open(PARAMS_E, "w"), indent=1)
    return P

def place_wing(P, sm_target, aft=0.0, frac=0.15, mode="nominal"):
    """Bisect wing root LE so that SM(M0.3, sea level) = sm_target in the stated fuel state (default: landing, 15 % fuel in the forward tank = most aft CG at low speed)."""
    P = copy.deepcopy(P); L0 = P["fuselage"]["length"]; cr = Design(P).wing["cr"]; lo, hi = 0.30*L0, L0-REVE["wing_te_clear_m"]-cr      # wing trailing edge must stay inside the airframe
    if sm_target is None: P["wing"]["x_le_root_frac"] = hi/L0; return P
    for _ in range(30):
        m = 0.5*(lo+hi); P["wing"]["x_le_root_frac"] = m/L0; R = RevE(P, aft, mode=mode); R.set_fuel(aft, frac)
        if R.pitch(0.3, 0.0)["SM"] < sm_target: lo = m
        else: hi = m
    P["wing"]["x_le_root_frac"] = 0.5*(lo+hi)/L0; return P

def load_E(): return json.load(open(PARAMS_E))

def canard_surface(P):
    c = P["layout"]["canard"]; return _surface(c["area"], c["ar"], c["taper"], c.get("tc", 0.04), c["x_le"])

_GCACHE = {}

class RevE(Layout):
    """Layout with VLM-informed canard/wing interference and a movable fuel CG."""
    def __init__(self, P, fuel_frac_aft=0.0, mach_ramp=(0.85, 1.20), mode="nominal"):
        self.s = spec_C(); self.s["canard"] = dict(P["layout"]["canard"]); self.base = P; self.P = copy.deepcopy(P)
        self.mode = mode; self.ramp = mach_ramp; self.k = P["layout"]["interference_k"]
        self.set_fuel(fuel_frac_aft)
        self._if = {}
    def set_fuel(self, aft, frac=1.0):
        P = self.P; P["mass_kg"]["fuel"] = self.base["mass_kg"]["fuel"]*frac; lay = P["layout"]; x = (1-aft)*lay["fuel_x_fwd_frac"]+aft*lay["fuel_x_aft_frac"]; P["mass_model"]["fuel_x_frac"] = x
        self.d = Design(P); self.ms = roll(mass_rows(self.d, self.s), self.d)
        if REVE.get("massprops", True):   # bottom-up mass/CG/inertia model (PR #17, ssrc.massprops) replaces the lumped Rev A-D mass roll
            from .massprops import model as _mp
            Pb = copy.deepcopy(self.base); Pb["layout"] = dict(self.base["layout"]); mp = _mp.get(Pb, fuel_frac=frac)
            self.ms_lumped = dict(self.ms); self.ms = dict(self.ms); self.ms.update(mass=mp["mass"], x_cg=mp["x_cg"], Iyy=mp["Iyy"], Ixx=mp["Ixx"], Izz=mp["Izz"])
        from .stability import Stab
        self.st = Stab(self.d, mass_state=self.ms)
    def vlm_factors(self, M):
        Mv = min(M, 0.8); key = round(Mv, 2)
        d = self.d; can = canard_surface(self.P)
        gk = (round(d.wing["x_le"], 3), round(d.wing["area"], 4), round(d.wing["ar"], 3), round(d.wing["taper"], 3), round(can["area"], 4), round(can["x_le"], 3), round(can["ar"], 3), key)
        if gk not in _GCACHE: _GCACHE[gk] = vlm.interference(d.wing, can, Mv, self.ms["x_cg"], d.wing["area"], d.wing["mac"])
        r = _GCACHE[gk]
        if self.mode == "none": w = 0.0
        elif self.mode == "full": w = 1.5
        else: w = self.k
        lo, hi = self.ramp
        if self.mode in ("nominal", "full"): ramp = 1.0 if M <= lo else (0.0 if M >= hi else 1-(M-lo)/(hi-lo))     # interference fades supersonically (ASSUMED lower bound)
        else: ramp = 0.0
        return dict(f_w=1+w*ramp*(r["eta_w"]-1), dx_w=w*ramp*r["dx_w"], f_c=1+w*ramp*(r["eta_c"]-1), raw=r)
    def pitch(self, M, h, d=None, st=None, ms=None):
        D = super().pitch(M, h, d, st, ms); d = d or self.d; st = st or self.st; ms = ms or self.ms
        F = self.vlm_factors(M); S, c = d.wing["area"], d.wing["mac"]; xcg = ms["x_cg"]
        Dd = st.derivs(M, h)
        # replace the assumed +10 % canard upwash with the VLM-based factor; scale wing-body lift slope and shift its AC (downwash/upwash field)
        CLa_wb = Dd["CLa_wb"]*F["f_w"]; x_ac = Dd["x_ac"]+F["dx_w"]
        cla_c = D["CLa_c"]/1.1*F["f_c"]; arm = (xcg-(xcg-D["lever"]))/c; arm = D["lever"]/c
        Cm_B = Dd["Cm_B"]
        Cm_a = CLa_wb*(xcg-x_ac)/c+Cm_B+cla_c*arm
        CLa = CLa_wb+cla_c
        D.update(CLa=CLa, Cm_a=Cm_a, Cm_d=cla_c*arm, CLd=cla_c, CLa_c=cla_c, SM=-Cm_a/CLa, x_ac=x_ac, CLa_wb=CLa_wb, f_w=F["f_w"], dx_w=F["dx_w"])
        # CFD calibration of the supersonic pitch model (params["cfd_pitch_cal"], from reve_cfd_alpha at M1.1): shift the neutral point and scale CLa, faded in over M 0.9 to 1.05
        cal = self.P.get("cfd_pitch_cal")
        if cal and cal.get("enabled", True):
            t = float(np.clip((M-cal["M_on"][0])/(cal["M_on"][1]-cal["M_on"][0]), 0, 1)); g = t*t*(3-2*t)
            np_m = xcg+D["SM"]*c
            if "dx_np_nc_m" in cal:   # two-point calibration (canard on / canard off CFD), linear in canard area
                w = float(np.clip(self.P["layout"]["canard"]["area"]/cal["canard_ref_m2"], 0, 1.5)); dxn = cal["dx_np_nc_m"]+(cal["dx_np_m"]-cal["dx_np_nc_m"])*w; csc = cal["CLa_scale_nc"]+(cal["CLa_scale"]-cal["CLa_scale_nc"])*w
            else: dxn, csc = cal["dx_np_m"], cal["CLa_scale"]
            if "m09" in cal:   # second anchor at M0.9 (CFD): offset faded in 0.6->0.9, then blended to the M1.1 anchor over 0.9->1.1
                a9 = float(np.clip((M-0.6)/0.3, 0, 1)); a9 = a9*a9*(3-2*a9); sb = float(np.clip((M-0.9)/0.2, 0, 1)); sb = sb*sb*(3-2*sb)
                dx9, cs9 = cal["m09"]["dx_np_m"], cal["m09"]["CLa_scale"]
                m06 = cal.get("m06") if (cal.get("m06") and (os.environ.get("SSRC_M06") != "0" and (os.environ.get("SSRC_M06") == "1" or cal.get("m06_on")))) else None
                if m06 is not None:   # M0.6 CFD anchor (baseline since the low-speed RANS confirmed it), blended to the M0.9 anchor over 0.6->0.9; below M0.6 blended to the low-speed RANS anchor (M0.12) over 0.12->0.6
                    s6 = float(np.clip((M-0.6)/0.3, 0, 1)); s6 = s6*s6*(3-2*s6)
                    dx6 = m06["dx_np_m"]; cs6 = m06["CLa_scale"]
                    if "m012" in cal:
                        sl = float(np.clip((M-0.12)/0.48, 0, 1)); sl = sl*sl*(3-2*sl); dx6, cs6 = cal["m012"]["dx_np_m"]+sl*(dx6-cal["m012"]["dx_np_m"]), cal["m012"]["CLa_scale"]+sl*(cs6-cal["m012"]["CLa_scale"])
                    dxe, cse = dx6+s6*(dx9-dx6), cs6+s6*(cs9-cs6)
                    if M > 0.9: dxe, cse = dx9+sb*(dxn-dx9), cs9+sb*(csc-cs9)
                elif M <= 0.9: dxe, cse = a9*dx9, 1+a9*(cs9-1)
                else: dxe, cse = dx9+sb*(dxn-dx9), cs9+sb*(csc-cs9)
                np_n = np_m+dxe; cla_n = D["CLa"]*cse
            else: np_n = np_m+g*dxn; cla_n = D["CLa"]*(1+g*(csc-1))
            D.update(CLa=cla_n, SM=(np_n-xcg)/c, Cm_a=-((np_n-xcg)/c)*cla_n, cal_g=g)
            # CFD control run (variant b, M1.1, canard +10 deg): dCL +0.0024 (wing downwash cancels the canard lift), dCm +0.0579 about 2.0066 m -> calibrate on Cm
            sc = cal.get("canard_scale", dict(cm=cal.get("canard_auth_scale", 1.0), cl=cal.get("canard_auth_scale", 1.0), force=cal.get("canard_auth_scale", 1.0)))
            D.update(Cm_d=D["Cm_d"]*(1+g*(sc["cm"]-1)), CLd=D["CLd"]*(1+g*(sc["cl"]-1)), CLa_c=D["CLa_c"]*(1+g*(sc["force"]-1)))
        D["Cm_q"] = -2*cla_c*arm**2-0.6*(st.VB/(S*c))*0.5-1.0*CLa_wb*(((xcg-x_ac)/c)**2+1/12.0)
        return D

def calibrate(tag="revE_tip2_sweep", tag_nc="revE_tip2_nocanard_derived"):
    """Store the M1.1 CFD pitch calibration in the parameter file: neutral-point shift and CLa scale vs the uncalibrated model, at the reference canard (CFD tag) and with the canard removed (CFD tag_nc); interpolated linearly in canard area."""
    import copy
    P = load_E(); P.pop("cfd_pitch_cal", None); rows = {x["tag"]: x for x in json.load(open(os.path.join(ROOT, "analysis", "revE_cfd_alpha.json")))}
    def model(ac):
        Q = copy.deepcopy(Pref); Q["layout"]["canard"]["area"] = ac; R = RevE(Q, 1.0); R.set_fuel(1.0, 0.6); D = R.pitch(1.1, 3000.0); return R.ms["x_cg"]+D["SM"]*R.d.wing["mac"], D["CLa"]
    S0 = 0.035; Pref = copy.deepcopy(P)
    if tag.startswith("revE_tip2"):   # tip-fin CFD anchors were run on A0: wing LE 1.9372 m, canard 0.035 m2
        Pref["wing"]["x_le_root_frac"] = 1.9372/P["fuselage"]["length"]; Pref["layout"]["canard"]["area"] = S0
    if tag == "revE_sweep_converged":   # first centre-fin sweep was run on the Rev E.1 geometry
        Pref["wing"]["x_le_root_frac"] = 0.7290359040073267; Pref["engine"]["tail_gap"] = 0.3; Pref["engine"]["aft_taper_frac"] = 0.2; Pref["inlet"]["throat_len_m"] = 0.20; Pref["fuselage"].pop("shell_bump_dr_m", None); Pref.pop("tipfins", None); Pref["vtail"] = dict(P["vtail"]);    # CFD reference geometry (Rev E.1)
    npm, cm = model(S0); npn, cn = model(0.0005); r, rn = rows[tag], rows[tag_nc]
    P["cfd_pitch_cal"] = dict(canard_scale=dict(cm=0.43, cl=0.041, force=0.365), enabled=True, M_on=[0.9, 1.05], canard_ref_m2=S0, dx_np_m=float(r["x_np"]-npm), CLa_scale=float(r["CLa"]/cm), dx_np_nc_m=float(rn["x_np"]-npn), CLa_scale_nc=float(rn["CLa"]/cn),
                              np_model_m=float(npm), np_cfd_m=float(r["x_np"]), np_model_nc_m=float(npn), np_cfd_nc_m=float(rn["x_np"]), CLa_model=float(cm), CLa_cfd=float(r["CLa"]),
                              source=f"analysis/revE_cfd_alpha.json:{tag},{tag_nc} (3-D Euler, M1.1, 3 km, alpha 3 deg); applied at M>=0.9 with smoothstep, held constant above M1.1 (ASSUMED); canard-area dependence linear between the two CFD points (ASSUMED)")
    if "revE_tip2_M090" in rows:   # M0.9 anchor (raw model on the reference geometry, same canard area)
        Q = copy.deepcopy(Pref); R9 = RevE(Q, 1.0); R9.set_fuel(1.0, 0.6); D9 = R9.pitch(0.9, 3000.0); np9 = R9.ms["x_cg"]+D9["SM"]*R9.d.wing["mac"]; r9 = rows["revE_tip2_M090"]
        P["cfd_pitch_cal"]["m09"] = dict(dx_np_m=float(r9["x_np"]-np9), CLa_scale=float(r9["CLa"]/D9["CLa"]), np_model_m=float(np9), np_cfd_m=float(r9["x_np"]), CLa_model=float(D9["CLa"]), CLa_cfd=float(r9["CLa"]))
    if "revE_tip2_M060" in rows and "m09" in P["cfd_pitch_cal"]:
        R6 = RevE(copy.deepcopy(Pref), 1.0); R6.set_fuel(1.0, 0.6); D6 = R6.pitch(0.6, 3000.0); np6 = R6.ms["x_cg"]+D6["SM"]*R6.d.wing["mac"]; r6 = rows["revE_tip2_M060"]
        P["cfd_pitch_cal"]["m06"] = dict(dx_np_m=float(r6["x_np"]-np6), CLa_scale=float(r6["CLa"]/D6["CLa"]), np_model_m=float(np6), np_cfd_m=float(r6["x_np"]), flag="ON by default (m06_on); disable with env SSRC_M06=0")
        if "revE_tip2_lowspeed_rans" in rows:   # landing-condition NP, referenced to the raw model on the current P at the landing fuel state (NP independent of CG)
            R3 = RevE(copy.deepcopy(Pref), 0.0); R3.set_fuel(0.0, 0.15); D3 = R3.pitch(0.3, 0.0); np3 = R3.ms["x_cg"]+D3["SM"]*R3.d.wing["mac"]
            P["cfd_pitch_cal"]["m012"] = dict(dx_np_m=float(rows["revE_tip2_lowspeed_rans"]["x_np"]-np3), CLa_scale=float(rows["revE_tip2_lowspeed_rans"]["CLa"]/D3["CLa"]), np_model_m=float(np3), np_cfd_m=float(rows["revE_tip2_lowspeed_rans"]["x_np"]))
        P["cfd_pitch_cal"]["m06_on"] = os.environ.get("SSRC_M06", "1") != "0"
    json.dump(P, open(PARAMS_E, "w"), indent=1); return P["cfd_pitch_cal"]

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "calibrate": print(calibrate())
    if len(sys.argv) > 1 and sys.argv[1] == "build": P = build(); print("wrote", PARAMS_E, "wing x_le %.3f" % (P["wing"]["x_le_root_frac"]*P["fuselage"]["length"]))
