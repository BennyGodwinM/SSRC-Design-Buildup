"""Snapshot geometry published by other workstreams into geom/external/ (with git provenance), so the master file can include them even before
their PRs are merged.  python3 -m ssrc.master.sync_external    Live files in the repo (same relative path) take precedence when present."""
import json, os, subprocess
from ..design import ROOT
EXT = os.path.join(ROOT, "geom", "external")
SOURCES = {  # name: (branch, path, keep-keys or None)
    "gear": ("claude/project-thread-rrsxq7", "cad/gear/gear_geometry.json", None),
    "gear_summary": ("claude/project-thread-rrsxq7", "analysis/gear/geometry.json", ["xm", "xn", "H", "ym", "r_tail", "theta_tailstrike_deg", "checks"]),
    "wing_struct": ("claude/project-thread-j22e06", "wingstruct/cad/wing_geometry.json", ["geometry"]),
    "fuselage_struct": ("claude/project-thread-6fyw4l", "fuselage/data/fus_design.json", ["zones", "engine", "length"]),
    "inlet_doors": ("claude/project-thread-h70ud3", "inlet_nozzle/params_doors.json", None),
    "fuel": ("claude/project-thread-comtdd", "fuel_thermal/analysis/cad.json", ["tank_volume_L", "hopper_L", "theta_deg"]),
}
def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout
def sync():
    os.makedirs(EXT, exist_ok=True); out = {}
    for name, (br, path, keep) in SOURCES.items():
        git("fetch", "-q", "origin", br); sha = git("rev-parse", "origin/" + br).strip()
        d = json.loads(git("show", f"origin/{br}:{path}"))
        if keep: d = {k: d[k] for k in keep if k in d}
        json.dump(dict(_source=dict(branch=br, path=path, commit=sha), data=d), open(os.path.join(EXT, name + ".json"), "w"), indent=1); out[name] = sha[:8]
    return out
def load(name):
    """Live merged file (same repo path) first; else the snapshot with its git provenance."""
    br, path, keep = SOURCES[name]; live = os.path.join(ROOT, path)
    if os.path.exists(live):
        d = json.load(open(live))
        if keep: d = {k: d[k] for k in keep if k in d}
        return dict(_source=dict(branch="live (merged)", path=path, commit=None), data=d)
    p = os.path.join(EXT, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None
if __name__ == "__main__": print(sync())
