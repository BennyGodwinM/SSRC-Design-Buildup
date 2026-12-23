"""Belly gear (variant c) pivot at x 1.67 m: reuses structlight.pivotfe2 (deformable shell + Ti saddle + hat pedestal + 360-deg band) with the belly geometry and loads.
Run: SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.pivotfe_belly <tag> [env PV2_* of pivotfe2, plus BL_Y (pivot y, m), BL_MX, BL_MY, BL_FY]
Belly: skin R 94.0 mm at x 1.67 (skin_G2_long.json), pivot y +-0.040 m (psi = -90 deg + asin(y/R)), ground contact y 0.24 m, leg drop 0.31 m.
Ultimate loads per leg (one-wheel landing, gear_d3_review_G2.json): Fz 578, Fx 289 (spin-up, mu 0.5), Fy 257 (side); Mx = 578 x (0.24-y) roll couple, My = 289 x 0.31 pitch couple (no rake offset)."""
import os, sys, json, math
import structlight.pivotfe2 as pv
E = os.environ.get
y = float(E("BL_Y", 0.040)); R = float(E("BL_R", 0.0940))
pv.P.update(R=R, xp=float(E("BL_XP", 1.67)), psi0=-math.pi/2+math.asin(y/R), F=(289.0, float(E("BL_FY", 257.0)), 578.0), M=(float(E("BL_MX", 578.0*(0.24-y))), float(E("BL_MY", 289.0*0.31)), 0.0))
if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "b0"
    r = pv.run("belly_"+tag); r["loads"] = dict(F=pv.P["F"], M=pv.P["M"], R=R, y=y); print(json.dumps(r, indent=1, default=float))
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"pivotfe_belly_{tag}.json"), "w"), indent=1, default=float)
