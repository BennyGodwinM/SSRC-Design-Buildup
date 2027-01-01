"""Servo torque margin through the stroke with an assist spring: extension at V_e (margin = (T_srv + T_sp)/demand), retraction at V_r (margin = (M_aero + T_srv)/(T_sp + gravity opposing + friction)), ground with the pin pulled (T_sp = 0), one of two springs lost.
T_srv = 0.9*0.8*1.029 N m * R (R = 91/113.2, energy-equivalent ratio; the real R(psi) of the drive is not drawn). usage: python3 servo_margin.py spring_profile.json [fair|bare]"""
import sys, json, numpy as np, leg_model as L, ext_cases as C, ext_load as E
A = C.A; TS = 1.029*0.9*0.8*91.0/113.16
def margins(Tsp_fun, faired=True, lost=None):
    out = {}
    Tsp = np.array([Tsp_fun(a) for a in A])*(lost if lost is not None else 1.0)
    for Ve, al in ((126, 11.0), (140, 9.0), (150, 8.0)):
        for band in ("best", "hi"):
            M, G, dem = L.curve(Ve, al, faired, band); m = (TS+Tsp)/np.maximum(dem, 1e-3); out[f"ext_{Ve}_{band}"] = [round(float(m.min()), 2), int(round(float(np.degrees(A[m.argmin()]))))]
    for Vr in (0, 130, 150, 180):
        for band in ("best",):
            fr = 0.2
            if Vr == 0: M = np.zeros_like(A); G = np.array([E.gravity(a) for a in A])
            else: M, G, _ = L.curve(Vr, 6.0 if Vr <= 150 else 3.0, faired, band)
            need = Tsp+np.maximum(-G, 0)+fr; m = (M+TS)/np.maximum(need, 1e-3); out[f"ret_{Vr}"] = [round(float(m.min()), 2), int(round(float(np.degrees(A[m.argmin()]))))]
    # ground, pin pulled: spring absent
    G = np.array([E.gravity(a) for a in A]); out["ground_ext_pin_out"] = [round(float((TS/np.maximum(np.maximum(G, 0)+0.2, 1e-3)).min()), 2), 0]
    out["ground_ret_pin_out"] = [round(float((TS/np.maximum(np.maximum(-G, 0)+0.2, 1e-3)).min()), 2), 0]
    return out
if __name__ == "__main__":
    d = json.load(open(sys.argv[1])); psi = np.radians(d["psi_deg"]); T = np.array(d["T_ext_Nm"]); fun = lambda a: float(np.interp(a, psi, T)); faired = (sys.argv[2] if len(sys.argv) > 2 else "fair") == "fair"
    res = {"all_springs": margins(fun, faired), "one_of_two_lost": margins(fun, faired, 0.5), "no_spring": margins(lambda a: 0.0, faired)}
    json.dump(res, open(sys.argv[1].replace(".json", "_margins.json"), "w"), indent=1)
    for k, v in res.items(): print(k, v)
