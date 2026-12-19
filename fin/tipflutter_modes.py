"""Run the coupled wing+tip-fin FE (fin/tipwing_fea.build) with modal displacement output and return mass-normalised mode shapes.
ts_w scales the wing skin (default 1.0 mm); fin_dx is not supported by the FE (fin root is tied to wing nodes)."""
import os, re, subprocess, numpy as np
from ssrc.reve import load_E
from . import tipwing_fea as TW
import json
HERE = os.path.dirname(os.path.abspath(__file__))
def parse_dat(txt, nn):
    pieces = re.split(r"displacements \(vx,vy,vz\) for set NALL and time\s+\S+", txt); modes = []
    for blk in pieces[1:]:
        arr = np.zeros((nn, 3)); k = 0
        for ln in blk.splitlines():
            t = ln.split()
            if len(t) == 4 and t[0].isdigit(): arr[int(t[0])-1] = [float(z) for z in t[1:]]; k += 1
            if k == nn: break
        modes.append(arr)
    return modes
def run(ts_w=1.0e-3, name="tipwing_modes", fins=True, E_wing_scale=1.0):
    P = load_E(); st = json.load(open(os.path.join(HERE, "results", "tipbase_struct.json"))); up, dn = st["up"], st["down"]
    path, info = TW.build(P, up, dn, ts_w=ts_w, fins=fins, name=name)
    txt = open(path).read(); nn0 = len(re.findall(r"^\d+, ", txt.split("*ELEMENT")[0], re.M)); txt = txt.replace("*BOUNDARY", f"*NSET, NSET=NALL, GENERATE\n1, {nn0}, 1\n*BOUNDARY", 1); i = txt.rfind("*END STEP"); txt = txt[:i]+"*NODE PRINT, NSET=NALL\nU\n"+txt[i:]; open(path, "w").write(txt)
    base = os.path.splitext(path)[0]; subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=550)
    dat = open(base+".dat").read(); blk = dat.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]
    freq = [float(x[3]) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    nodes = []; inn = False
    for ln in txt.splitlines():
        if ln.startswith("*NODE"): inn = True; continue
        if inn:
            if ln.startswith("*"): break
            a = ln.split(","); nodes.append([float(a[1]), float(a[2]), float(a[3])])
    modes = parse_dat(dat, len(nodes))
    return np.array(nodes), freq, modes, info
if __name__ == "__main__":
    n, f, m, info = run(); print(len(n), f[:6], len(m), list(m[0].items())[:2])
