"""DUST input decks for Rev E (wing, canard, fin; vortex lattices el_type=v), incompressible M0.15. NOT RUN: DUST is not installed in the build container
(source build needs fetching Politecnico di Milano's repo; pending approval). Reuses ssrc.export_dust.surf_file. Cases: alpha sweep free air; ground effect via mirror component (opposite-sign image)
is NOT natively supported by DUST (no ground plane): run the image-lattice trick by adding a mirrored copy of the airframe below z=-2h with reversed circulation is not possible, so IGE is covered by the VLM only.
python3 -m ssrc.lowspeed.dust_reve -> lowspeed/dust/<case>/"""
import os, numpy as np
from ..export_dust import surf_file
from ..reve import load_E, RevE, canard_surface
from ..design import ROOT

def make(alpha=6.0, dc_deg=0.0, V=51.0, tag=None):
    P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.15); d = R.d; xcg = float(R.ms["x_cg"]); can = canard_surface(P)
    case = os.path.join(ROOT, "lowspeed", "dust", tag or f"a{alpha:+.0f}_dc{dc_deg:+.0f}"); os.makedirs(case+"/Output", exist_ok=True); os.makedirs(case+"/Postprocessing", exist_ok=True)
    comps = [("wing", d.wing, False, d.wing["x_le"]), ("canard", can, False, can["x_le"]), ("fin", d.vtail, True, d.vtail["x_le"])]
    for n, s, v, x in comps: open(f"{case}/{n}.in", "w").write(surf_file(s, v, nc=8, ns=16))
    open(f"{case}/dust_pre.in", "w").write("".join(f"comp_name = {n}\ngeo_file = {n}.in\nref_tag = {n}Ref\n\n" for n, *_ in comps)+"file_name = geo_input.h5\n")
    ref = "".join(f"reference_tag = {n}Ref\nparent_tag = 0\norigin = (/{x:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n\n" for n, s, v, x in comps)
    ref += f"reference_tag = CG\nparent_tag = 0\norigin = (/{xcg:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n"
    open(f"{case}/References.in", "w").write(ref)
    a = np.radians(alpha); nst = 80; dt = 0.004
    open(f"{case}/dust.in", "w").write(f"basename = ./Output/run\ntstart = 0.0\ntend = {nst*dt}\ndt = {dt}\ndt_out = {dt}\noutput_start = T\nu_inf = (/{V*np.cos(a):.4f}, 0.0, {V*np.sin(a):.4f}/)\nrho_inf = 1.225\na_inf = 340.29\ngeometry_file = geo_input.h5\nreference_file = References.in\nfmm = F\nvortstretch = F\ndiffusion = F\nn_wake_panels = 40\nn_wake_particles = 20000\nrigid_wake = F\n")
    open(f"{case}/dust_post.in", "w").write("basename = Postprocessing/post\ndata_basename = Output/run\n"+"".join(f"analysis = {{\ntype = integral_loads\nname = loads_{n}\nstart_res = 1\nend_res = {nst}\nstep_res = 1\nformat = dat\ncomponent = {n}\nreference_tag = CG\n}}\n" for n, *_ in comps))
    return case
if __name__ == "__main__":
    for a in (0, 4, 8, 12, 16, 20): print(make(a))
