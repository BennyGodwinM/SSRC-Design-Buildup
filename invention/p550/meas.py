"""Value of early measurements: row-level mass uncertainty from the G.0 bill (bill_G0.json, statuses VENDOR/CALC/EST/ASSUMED) and what weighing/coupons/rig results remove.
Row sigma (fraction of row mass, ASSUMED): VENDOR 3 %, CALC 4 % independent + 6 % common (areal-density bias) , EST 15 %, ASSUMED 25 %.  Weighed part: 1.5 %; vendor part weighed on receipt: 0.5 %; coupon-calibrated CALC: common 2 %, independent 3 %.
Fuel tank (6.35 kg group incl 5.5 kg fuel): tank-fill uncertainty (the 5.5 vs 4.5 kg question) sigma 0.45 kg, removed by a reconciled six-DOF on the 8 km profile.  Reheat module (P08 3.7 kg ASSUMED; engine thread bottom-up P10-P90 3.53-4.02 kg, so sigma 12 %) -> 5 % after a built and weighed module.
Joint: owner's G.0 mass CDF (P10 24.36, P50 25.77, P90 28.10 kg) rescaled in spread about its median: owner's sigma-equivalent 1.46 kg = reducible row part (sigma_bill) + remainder (growth, lever shortfall, unknowns; cut to 35 % once every part is weighed) and shifted by booked savings; dash 86 % (closeout.json).
Run: python3 invention/p550/meas.py"""
import json, numpy as np
B = json.load(open("/home/user/ssrc/invention/p550/out/bill_G0.json"))
def sig(scn):
    var_ind = 0.0; sys_c = 0.0
    for r in B:
        m = r["kg"]; st = r["status"]; nm = r["name"]
        if r["id"] == "U01" or r["id"].startswith("C01"): continue
        reheat = r["id"] == "P08"
        if st == "VENDOR": s = 0.005 if scn.get("weigh_cots") else 0.03; var_ind += (s*m)**2
        elif st == "CALC":
            ic, cm = (0.03, 0.02) if scn.get("coupons") else (0.04, 0.06)
            if scn.get("weigh_parts"): ic = 0.015
            var_ind += (ic*m)**2; sys_c += cm*m
        elif st == "EST":
            s = 0.015 if scn.get("weigh_parts") else 0.15; var_ind += (s*m)**2
        else:
            s = ((0.05 if scn.get("build_reheat") else 0.12) if reheat else 0.25); s = 0.015 if (scn.get("weigh_parts") and not reheat) else s; var_ind += (s*m)**2
    fuel = 0.0 if scn.get("fuel_reconciled") else 0.45
    return float(np.sqrt(var_ind + sys_c**2 + fuel**2)), dict(ind=float(np.sqrt(var_ind)), common=float(sys_c), fuel=fuel)
Q = np.array([[23.0, .02], [24.36, .10], [25.0, .259], [25.77, .50], [26.0, .566], [27.28, .80], [28.10, .90], [30.0, .985]])
def Pm(shift, ratio):
    x = 25.77 + (Q[:, 0] - 25.77)*ratio - 0*shift; return float(np.interp(25.0 + shift, x, Q[:, 1]))
s0, d0 = sig({}); print("sigma_bill (G.0 as is)", round(s0, 2), d0)
scen = [("none", {}), ("weigh engine + COTS on receipt", dict(weigh_cots=1)), ("+ coupons (layup areal density, 6 specimens)", dict(weigh_cots=1, coupons=1)),
        ("+ reconcile fuel (six-DOF 8 km profile)", dict(weigh_cots=1, coupons=1, fuel_reconciled=1)), ("+ build and weigh the reheat module", dict(weigh_cots=1, coupons=1, fuel_reconciled=1, build_reheat=1)),
        ("+ weigh every part as built (late)", dict(weigh_cots=1, coupons=1, fuel_reconciled=1, build_reheat=1, weigh_parts=1))]
out = []
for shift_lab, shift in (("G.0", 0.0), ("analysed levers", 0.27), ("all conditional + fuel", 1.22)):
    print(shift_lab)
    for lab, sc in scen:
        s, d = sig(sc); rem = 1.46**2 - s0**2; rem = rem*(0.35 if sc.get('weigh_parts') else 1.0); ratio = np.sqrt(rem + s**2)/1.46   # rescale the owner's spread; the owner's spread (1.46 kg sigma-equivalent) is wider than the row model, the model sigma is relative
        P = Pm(shift, ratio); dash = 0.86 if shift > 0 else 0.77; out.append(dict(levers=shift_lab, step=lab, sigma=s, ratio=ratio, Pmass=P, joint=P*dash))
        print(f"  {lab:50s} sigma {s:.2f} kg  ratio {ratio:.2f}  P(<=25) {P:.2f}  joint {P*dash:.2f}")
json.dump(out, open("/home/user/ssrc/invention/p550/out/meas.json", "w"), indent=1)
