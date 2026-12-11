"""DUST (Politecnico di Milano vortex-particle/panel code) lifting-surface model from the parametric design: wing + tail + fin as vortex lattices
(el_type = v), incompressible at M0.3 (DUST is NOT valid transonic/supersonic; supersonic CFD is the OpenFOAM case). Used to cross-check low-speed
lift-curve slopes and the pitching-moment slope of the S&C model."""
import os, shutil, subprocess, glob, numpy as np
from .design import Design, ROOT
from .stability import Stab

DUST_BIN = os.environ.get("DUST_BIN", "/tmp/dust_src/build/bin")

def surf_file(s, vertical=False, nc=6, ns=12, dz=0.0):
    sweep = np.degrees(s["sweep_le"])
    return f"""mesh_file_type = parametric
el_type = v
{"" if vertical else "mesh_symmetry = T\nsymmetry_point = (/0.0, 0.0, 0.0/)\nsymmetry_normal = (/0.0, 1.0, 0.0/)"}
nelem_chord = {nc}
type_chord = uniform
starting_point = (/0.0,0.0,{dz}/)
reference_chord_fraction = 0.0

chord = {s['cr']:.5f}
twist = 0.0
airfoil = NACA0004

span = {s['semi']:.5f}
sweep = {sweep:.3f}
dihed = {90.0 if vertical else 0.0}
nelem_span = {ns}
type_span = uniform

chord = {s['ct']:.5f}
twist = 0.0
airfoil = NACA0004
"""

def make(alpha_deg=0.0, M=0.3, tag=None, d=None):
    d = d or Design(); S = Stab(d); a_inf = 340.29; V = M*a_inf
    case = os.path.join(ROOT, "cfd", "dust", tag or f"ssrc1_M{int(M*100):03d}_a{alpha_deg:+.0f}")
    os.makedirs(case + "/Output", exist_ok=True); os.makedirs(case + "/Postprocessing", exist_ok=True)
    for n, s, v in (("wing", d.wing, False), ("htail", d.htail, False)):
        open(f"{case}/{n}.in", "w").write(surf_file(s, v, dz=(-0.06 if n == "htail" else 0.0)))
    open(f"{case}/dust_pre.in", "w").write("".join(f"comp_name = {n}\ngeo_file = {n}.in\nref_tag = {n}Ref\n\n" for n in ("wing", "htail")) + "file_name = geo_input.h5\n")
    refs = "".join(f"reference_tag = {n}Ref\nparent_tag = 0\norigin = (/{x:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n\n"
                   for n, x in (("wing", d.wing["x_le"]), ("htail", d.htail["x_le"])))
    refs += f"reference_tag = CG\nparent_tag = 0\norigin = (/{S.x_cg:.5f}, 0.0, 0.0/)\norientation = (/1.0,0.0,0.0, 0.0,1.0,0.0, 0.0,0.0,1.0/)\nmultiple = F\nmoving = F\n"
    open(f"{case}/References.in", "w").write(refs)
    al = np.radians(alpha_deg)
    nsteps = 30; dt = 0.004
    open(f"{case}/dust.in", "w").write(f"""basename = ./Output/run
tstart = 0.0
tend = {nsteps*dt}
dt = {dt}
dt_out = {dt}
output_start = T
u_inf = (/{V*np.cos(al):.4f}, 0.0, {V*np.sin(al):.4f}/)
rho_inf = 1.225
a_inf = {a_inf}
geometry_file = geo_input.h5
reference_file = References.in
fmm = F
vortstretch = F
diffusion = F
n_wake_panels = 12
n_wake_particles = 1000
rigid_wake = T
rigid_wake_vel = (/{V*np.cos(al):.4f}, 0.0, {V*np.sin(al):.4f}/)
""")
    posts = ""
    for n in ("wing", "htail"):
        posts += f"""analysis = {{
type = integral_loads
name = loads_{n}
start_res = 1
end_res = {nsteps}
step_res = 1
format = dat
component = {n}
reference_tag = CG
}}
"""
    open(f"{case}/dust_post.in", "w").write("basename = Postprocessing/post\ndata_basename = Output/run\n"+posts)
    return case, dict(V=V, M=M, alpha=alpha_deg, S=d.Sref, c=d.wing["mac"], q=0.5*1.225*V*V)

def run(case):
    def sh(cmd): return subprocess.run(cmd, cwd=case, shell=True, capture_output=True, text=True, timeout=900)
    r = [sh(f"{DUST_BIN}/dust_pre dust_pre.in"), sh(f"{DUST_BIN}/dust dust.in"), sh(f"{DUST_BIN}/dust_post dust_post.in")]
    return [x.stdout[-300:] + x.stderr[-300:] for x in r]

if __name__ == "__main__":
    import sys, json
    out = {}
    for a in (0.0, 4.0, 8.0):
        case, info = make(a); logs = run(case); files = sorted(glob.glob(case + "/Postprocessing/*loads*"))
        print(case, files[:3]); out[a] = (info, files)
        if not files: print(logs[0][-400:], logs[1][-400:], logs[2][-400:])
