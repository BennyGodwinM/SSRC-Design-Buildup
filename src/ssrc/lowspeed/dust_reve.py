"""DUST input decks for Rev E (wing, canard, fin; vortex lattices el_type=v), incompressible M0.15. NOT RUN: DUST is not installed in the build container
(source build needs fetching Politecnico di Milano's repo; pending approval). Reuses ssrc.export_dust.surf_file. Cases: alpha sweep free air; ground effect via mirror component (opposite-sign image)
is NOT natively supported by DUST (no ground plane): run the image-lattice trick by adding a mirrored copy of the airframe below z=-2h with reversed circulation is not possible, so IGE is covered by the VLM only.
python3 -m ssrc.lowspeed.dust_reve -> lowspeed/dust/<case>/"""
import os, numpy as np

def surf_file(s, vertical=False, nc=8, ns=16, twist=0.0):
    """Full-span parametric lattice (no mesh_symmetry: DUST's symmetric sewing failed on the 64 deg delta root). Horizontal surfaces: left tip -> root -> right tip. Fin: root -> tip."""
    sw = np.degrees(s["sweep_le"]); tn = np.tan(s["sweep_le"])
    sec = lambda c: f"chord = {c:.5f}\ntwist = {twist:.3f}\nairfoil = NACA0004\n"
    reg = lambda sweep, dihed: f"\nspan = {s['semi']:.5f}\nsweep = {sweep:.3f}\ndihed = {dihed:.1f}\nnelem_span = {ns}\ntype_span = uniform\n\n"
    if vertical: return f"mesh_file_type = parametric\nel_type = v\nnelem_chord = {nc}\ntype_chord = uniform\nstarting_point = (/0.0,0.0,0.0/)\nreference_chord_fraction = 0.0\n\n"+sec(s["cr"])+reg(sw, 90.0)+sec(s["ct"])
    return (f"mesh_file_type = parametric\nel_type = v\nnelem_chord = {nc}\ntype_chord = uniform\nstarting_point = (/{tn*s['semi']:.5f},{-s['semi']:.5f},0.0/)\nreference_chord_fraction = 0.0\n\n"
            +sec(s["ct"])+reg(-sw, 0.0)+sec(s["cr"])+reg(sw, 0.0)+sec(s["ct"]))
from ..reve import load_E, RevE, canard_surface
from ..design import ROOT

def make(alpha=6.0, dc_deg=0.0, V=51.0, tag=None):
    P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.15); d = R.d; xcg = float(R.ms["x_cg"]); can = canard_surface(P)
    case = os.path.join(ROOT, "lowspeed", "dust", tag or f"a{alpha:+.0f}_dc{dc_deg:+.0f}"); os.makedirs(case+"/Output", exist_ok=True); os.makedirs(case+"/Postprocessing", exist_ok=True)
    comps = [("wing", d.wing, False, d.wing["x_le"]), ("canard", can, False, can["x_le"])]   # fin omitted: DUST returned NaN for the zero-thickness vertical surface in plane flow (lateral-directional not part of this study)
    for n, s, v, x in comps: open(f"{case}/{n}.in", "w").write(surf_file(s, v, twist=(dc_deg if n == "canard" else 0.0)))
    open(f"{case}/dust_pre.in", "w").write("".join(f"comp_name = {n}\ngeo_file = {n}.in\nref_tag = {n}Ref\n\n" for n, *_ in comps)+"file_name = geo_input.h5\n")
    ref = "".join(f"reference_tag = {n}Ref\nparent_tag = 0\norigin = (/{x:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n\n" for n, s, v, x in comps)
    ref += f"reference_tag = CG\nparent_tag = 0\norigin = (/{xcg:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n"
    open(f"{case}/References.in", "w").write(ref)
    a = np.radians(alpha); nst = 80; dt = 0.004
    open(f"{case}/dust.in", "w").write(f"basename = ./Output/run\ntstart = 0.0\ntend = {nst*dt}\ndt = {dt}\ndt_out = {dt}\noutput_start = T\nu_inf = (/{V*np.cos(a):.4f}, 0.0, {V*np.sin(a):.4f}/)\nrho_inf = 1.225\na_inf = 340.29\ngeometry_file = geo_input.h5\nreference_file = References.in\nfmm = F\nvortstretch = F\ndiffusion = F\nn_wake_panels = 40\nn_wake_particles = 20000\nrigid_wake = F\n")
    open(f"{case}/dust_post.in", "w").write("basename = Postprocessing/post\ndata_basename = Output/run\n"+"".join(f"analysis = {{\ntype = integral_loads\nname = loads_{n}\nstart_res = 1\nend_res = {nst}\nstep_res = 1\nformat = dat\ncomponent = {n}\nreference_tag = CG\n}}\n" for n, *_ in comps))
    return case
def run_case(case):
    import subprocess; B = os.environ.get("DUST_BIN", "/home/user/w/dust_src/build/bin")
    for x in ("dust_pre dust_pre.in", "dust dust.in", "dust_post dust_post.in"): subprocess.run(f"{B}/{x}", shell=True, cwd=case, capture_output=True, timeout=900)
    out = {}
    for n in ("wing", "canard"):
        f = f"{case}/Postprocessing/post_loads_{n}.dat"; d = np.loadtxt(f); out[n] = d[-10:, 1:7].mean(0).tolist()
    return out

if __name__ == "__main__":
    import json; res = []
    cases = [(a, 0.0) for a in (0, 2, 4, 8, 12, 16, 20)]+[(8, 4.0), (8, -4.0)]
    for a, dc in cases:
        c = make(a, dc); r = run_case(c); res.append(dict(alpha=a, dc=dc, **r)); print(a, dc, r["wing"][2], r["canard"][2], flush=True)
    json.dump(res, open(os.path.join(ROOT, "analysis", "lowspeed", "dust_raw.json"), "w"), indent=1)
