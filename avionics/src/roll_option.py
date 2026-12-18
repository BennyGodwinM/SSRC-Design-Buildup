"""Elevon sizing for +/-5 deg at the 85 kPa placard (roll authority request, 2026-12-18). Writes avionics/out/roll_option.json."""
import sys, json, numpy as np
sys.path.insert(0, "/home/user/repo/avionics/src")
import hinge as H
from analysis import SERVOS, SF
UNC = 0.07            # cp/load-centre uncertainty as fraction of flap chord, added to the nominal hinge arm
QP = [("M1.1 4 km (52 kPa)", 1.1, 4000.0), ("M1.1 sea level (85.8 kPa)", 1.1, 0.0)]
ARMS = [("plain 0.50 c", 0.50), ("balanced 0.30 c (baseline)", 0.30), ("balanced 0.15 c", 0.15), ("balanced 0.10 c", 0.10)]
SV = [s for s in SERVOS if s["key"] in ("SM20HD", "SM25AD", "DA26")] + [dict(key="DA30", name="Volz DA 30", peak=16.0, rated=8.0, kg=0.640, Vmin=24, Vmax=32, vnl=230, vr=150, Ir=0, Ipk=0, Is=0, src="Volz DA 30 datasheet")]
rows = []
for an, a in ARMS:
    for qn, M, h in QP:
        per = H.flap_torque("elevon", M, h, 1.0, a+UNC)["T"]; per_nom = H.flap_torque("elevon", M, h, 1.0, a)["T"]
        rows.append(dict(arm=an, case=qn, T5_worst=5*per, T5_nom=5*per_nom, need=SF*5*per, dmax={s["key"]: float(s["peak"]/SF/per) for s in SV}))
def pick(need): ok = [s for s in SV if s["peak"] >= need]; return min(ok, key=lambda s: s["kg"]) if ok else None
opt = []
for an, a in ARMS:
    r = [x for x in rows if x["arm"] == an and "85.8" in x["case"]][0]; s = pick(r["need"])
    lead = 0.088 if a < 0.5 else 0.110      # PR #24 section 3.6: 44 g per panel at arm 0.3, 55 g at 0.5 (arm <0.3 assumed 44 g, ASSUMED)
    pair = 2*(s["kg"] if s else float("nan"))+lead
    opt.append(dict(arm=an, need_Nm=r["need"], servo=(s["name"] if s else "none (>16 N m)"), servo_kg_pair=2*s["kg"] if s else None, lead_kg_pair=lead, total_pair=pair, delta_vs_baseline=pair-(2*0.156+0.088)))
# rate capability at +/-5 deg
rate = {s["key"]: dict(vnl=s["vnl"], vr=s["vr"], amp_at_8Hz=s["vr"]/(2*np.pi*8), amp_at_24Hz=s["vr"]/(2*np.pi*24), f_at_5deg=s["vr"]/(2*np.pi*5)) for s in SV}
json.dump(dict(rows=rows, options=opt, rate=rate, UNC=UNC, lift_5deg_N=float(85822*H.flap_geom("elevon")["S"]*H.flap_torque("elevon", 1.1, 0.0, 1.0, 0.3)["cna"]*np.radians(5))), open("/home/user/repo/avionics/out/roll_option.json", "w"), indent=1, default=float)
if __name__ == "__main__":
    for r in rows: print(r["arm"], r["case"], round(r["T5_nom"], 2), round(r["T5_worst"], 2), round(r["need"], 2), {k: round(v, 1) for k, v in r["dmax"].items()})
    for o in opt: print(o)
    print(rate)
