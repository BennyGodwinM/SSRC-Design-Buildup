"""Takeoff-roll table (ground effect, wheels on ground) from runs_ground.jsonl, tag g0, medium. python3 takeoff_table.py
Cm about point (x_p, z_p) = Cm_ref + [(x_p - 2.0066)(-CZ_b) - z_p (-CX_b)] / cbar   (CZ_b positive down, CX_b positive forward; z_p = -0.28 m for the axle, 0 for the CG line).
Requires CX_b and CZ_b (recorded from this set on); older rows use the x shift only, CN = CL cos a + CD sin a (z term omitted, flagged)."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); XR, CB, H = 2.0066, 0.4835, 0.28
rows = [json.loads(l) for l in open(os.path.join(HERE, "..", "converge", "results", "runs_ground.jsonl"))]
rows = [r for r in rows if r["tag"] == "g0" and r["level"] == "medium" and r["alpha"] <= 5 and not r.get("canard_area")]
out = []
for r in sorted(rows, key=lambda r: (r.get("elevon") or 0, r["canard"], r["alpha"])):
    a = math.radians(r["alpha"]); cn = r["CL"] * math.cos(a) + r["CD"] * math.sin(a)
    def cm(xp, zp):
        if "CX_b" in r: return r["Cm"] + ((xp - XR) * (-r["CZ_b"]) - zp * (-r["CX_b"])) / CB
        return r["Cm"] + (xp - XR) / CB * cn
    out.append(dict(alpha=r["alpha"], canard=r["canard"], elevon=r.get("elevon") or 0, CL=r["CL"], CD_pressure=r["CD"], Cm_x1_49=cm(1.49, 0), Cm_axle_x1_67=cm(1.67, -H), z_term_included="CX_b" in r))
json.dump(out, open(os.path.join(HERE, "g0_takeoff_ground.json"), "w"), indent=1)
print("elev canard alpha   CL     Cm@1.49  Cm@axle1.67")
for o in out: print("%4d %4d %5.1f  %.3f  %+.3f  %+.3f %s" % (o["elevon"], o["canard"], o["alpha"], o["CL"], o["Cm_x1_49"], o["Cm_axle_x1_67"], "" if o["z_term_included"] else "(no z term)"))
