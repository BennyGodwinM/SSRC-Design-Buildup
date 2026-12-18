"""Static ultimate-load FEA of all wing load cases + modal. python3 -m wingstruct.run_static"""
import os, json, numpy as np
from .geometry import WingGeom, HERE
from .fem import WingFEM
from .loads import vn_diagram, build_cases, landing_loads, G0

def run(fem=None, tag="base", cases_out=True, verbose=True):
    g = WingGeom(); fem = fem or WingFEM(g); ws = g.ws; W = g.w["W_N"]; ult = ws["loads"]["ult"]
    vn = vn_diagram(W, g.w["area"], 3.0, ws, 0.0); cases = build_cases(g, W, ws, vn); mb = fem.masses(); res = {}
    d = os.path.join(HERE, "fea", tag); os.makedirs(d, exist_ok=True)
    for k, c in enumerate(cases):
        F = fem.pressure_forces(c["cp"]); S0 = sum(F.values()); sc = ult*c["F_exposed_limit"]/S0
        cl = {n: [0, 0, f*sc] for n, f in F.items()}
        if c["elevon"]:
            Fe = fem.elevon_forces(1.0); Se = sum(Fe.values()); se = ult*c["elevon"]["N"]/Se
            for n, f in Fe.items(): cl.setdefault(n, [0, 0, 0]); cl[n][2] += f*se
        name = f"lc{k+1}"; p = fem.write(os.path.join(d, name+".inp"), cloads=cl); fem.run(p); r = fem.parse_static(os.path.join(d, name+".dat"))
        res[c["name"]] = summarize(fem, r, c, g, ult)
        if k == 1: json.dump(dict(U={str(n): v for n, v in fem.U_cache.items()}, fi={str(e): v for e, v in fem.fi_cache.items()}), open(os.path.join(HERE, "out", "lc2_fields.json"), "w"))
        if verbose: print(c["name"], res[c["name"]]["fi_by_kind"], res[c["name"]]["tip_dz_mm"], res[c["name"]]["elevon_dz_mm"], flush=True)
        # Elevon shell stresses are NOT used: the FE hinge-line reactions zig-zag (+-500 N between adjacent nodes, net 38 N), a shell/rigid-support artefact.
        # Elevon strength comes from the analytic checks in analysis.hand_checks; the coupled model keeps the elevon for stiffness, servo reaction and modes.
        fi = {k2: v for k2, v in res[c["name"]]["fi_by_kind"].items() if not k2.startswith("elev")}; res[c["name"]]["fi_by_kind"] = fi
        res[c["name"]]["fi_max"] = max(fi.values()); res[c["name"]]["MS_min"] = round(1/max(fi.values())-1, 2)
    # landing / ground
    ll = landing_loads(g, W, 2*(sum(mb.values())), ws)
    nm = fem.node_mass; tot = sum(nm.values())
    cl = {n: [0, 0, -ult*3.0*G0*m] for n, m in nm.items()}       # 3 g inertia, downward (wing droop)
    p = fem.write(os.path.join(d, "lc6.inp"), cloads=cl); fem.run(p); r = fem.parse_static(os.path.join(d, "lc6.dat")); res["LC6 landing inertia 3g"] = summarize(fem, r, dict(name="LC6", n=3), g, ult)
    tipn = [fem.N(s, i, len(fem.ys)-1, 0) for i in (len(fem.xis)//2,) for s in ("L",)]
    ft = ult*ll["tip_strike_N"]*0.5
    cl = {n: [-ult*ll["tip_strike_drag_N"]*0.5, 0, ft] for n in tipn}
    p = fem.write(os.path.join(d, "lc7.inp"), cloads=cl); fem.run(p); r = fem.parse_static(os.path.join(d, "lc7.dat")); res["LC7 tip strike (0.5W up, 0.25W*0.5 aft)"] = summarize(fem, r, dict(name="LC7", n=0), g, ult)
    return dict(cases=cases, results=res, mass=mb, vn=vn, servo=fem.servo, hinge_pairs=fem.hinge_pairs)

def summarize(fem, r, c, g, ult):
    worst = fem.post_fi(r["S"]); fem.fi_cache = dict(getattr(fem, 'last_fi', {})); fem.U_cache = r['U'].get('ALLN', {}); RF = np.array(list(r["RF"].values())); sumRF = RF.sum(axis=0) if len(RF) else np.zeros(3)
    tip = list(r["U"]["TIPN"].values())[0]; ev = list(r["U"]["EVN"].values())[0] if "EVN" in r["U"] else [0, 0, 0]
    rootz = {n: v for n, v in r["RF"].items()}
    # root bending couple: sum RF_y on upper skin nodes (tension+/compression) and lower
    up = [n for n in rootz if fem.xyz[n][2] > 1e-9]; lo = [n for n in rootz if fem.xyz[n][2] < -1e-9]
    Ty = sum(rootz[n][1] for n in up); Cy = sum(rootz[n][1] for n in lo)
    fi = {k: round(v[0], 3) for k, v in worst.items() if not k.startswith('elev')}
    xr = fem.xyz[min(rootz)] if False else None; c0 = g.chord(g.y_b); xref = g.xle(g.y_b)+0.5*c0
    Mx = sum(fem.xyz[n][1]*f[2]-fem.xyz[n][2]*f[1] for n, f in rootz.items()); My = sum(fem.xyz[n][2]*f[0]-(fem.xyz[n][0]-xref)*f[2] for n, f in rootz.items())
    env = {k: [round(x/1e6, 1) for x in v[2]] for k, v in worst.items()}
    return dict(sum_RF=[round(float(x), 1) for x in sumRF], tip_dz_mm=round(tip[2]*1e3, 2), elevon_dz_mm=round(ev[2]*1e3, 2), root_RFy_upper_N=round(float(Ty), 1), root_RFy_lower_N=round(float(Cy), 1),
                fi_by_kind=fi, env_MPa=env, root_Mx_Nm=round(float(Mx), 2), root_My_Nm=round(float(My), 2), fi_max=max(fi.values()), MS_min=round(1/max(fi.values())-1, 2))

if __name__ == "__main__":
    out = run(); json.dump({k: v for k, v in out.items() if k not in ("vn",)}, open(os.path.join(HERE, "out", "static_raw.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
