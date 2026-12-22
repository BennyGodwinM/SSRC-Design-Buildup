#!/usr/bin/env python3
"""Single top-level regeneration command for SSRC-1 Rev E.

  python3 tools/regen.py --list              show stages
  python3 tools/regen.py --stage core        run one stage (or several, comma separated)
  python3 tools/regen.py --fast              all stages not marked heavy, in order
  python3 tools/regen.py --all               everything incl. heavy (CFD/modal FEA, hours)
  python3 tools/regen.py --check             import/entry-point smoke check only (no outputs)
  add --dry-run to print commands.  A failing stage is recorded and the run continues;
  exit code is non-zero if any stage failed.  Log: analysis/regen_log.json.

Order matters: params/ssrc1_revE.json is rebuilt by `core` and every later stage reads it.
Owners/params per stage are in docs/MODEL_MAP.md.  Commands are taken from each
workstream's HANDOFF.md; none are rewritten here.
"""
import argparse, json, os, subprocess, sys, time, shlex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "src"  # cwd for `-m ssrc...` stages, PYTHONPATH=.

# (name, cwd, [commands], heavy, note)
STAGES = [
 ("core", SRC, ["python3 -m ssrc.reve build", "python3 -m ssrc.reve calibrate",
   "python3 -m ssrc.reve_analysis", "python3 -m ssrc.reve_eval", "python3 -m ssrc.reve_perf",
   "python3 -m ssrc.reve_sas_sim", "python3 -m ssrc.reve_sim 40", "python3 -m ssrc.reve_closure"], False,
   "Rev E params + aero/S&C/perf chain (~25 min, do not edit imported code while running)"),
 ("massprops", SRC, ["python3 -m ssrc.massprops.report"], False, "bottom-up bom.py mass/CG/inertia"),
 ("master", SRC, ["python3 -m ssrc.master.check_regen"], False, "master geometry regen check"),
 ("fuselage", SRC, ["python3 -m ssrc.fus_core", "python3 -m ssrc.fus_thermal", "python3 -m ssrc.fus_size",
   "python3 -m ssrc.fus_fea", "python3 -m ssrc.fus_cad", "python3 -m ssrc.fus_report"], False, "needs ccx, cadquery"),
 ("gear", SRC, ["python3 -m ssrc.gear.analyze", "python3 -m ssrc.gear.figs", "python3 -m ssrc.gear.report"], False, ""),
 ("sas", SRC, [], False, "see docs/sas/HANDOFF.md for module order (plant, loops, ...); not auto-wired"),
 ("lowspeed", SRC, ["python3 -m ssrc.lowspeed.analyze", "python3 -m ssrc.lowspeed.perf",
   "python3 -m ssrc.lowspeed.figs"], False, "dust_reve step is heavy: run manually"),
 ("canard", SRC, ["python3 -m ssrc.canard_act.sizing"], False, "CFD body cases are heavy (canard/HANDOFF.md)"),
 ("fin", ".", ["PYTHONPATH=src python3 -m fin.tipbase", "PYTHONPATH=src python3 -m fin.tipbase_report"], False, "tip fins (see fin/HANDOFF.md for FEA steps)"),
 ("fuel_thermal", "fuel_thermal", ["python3 ft_fuel.py", "python3 ft_thermal.py", "python3 ft_cad.py",
   "python3 ft_figs.py", "python3 ft_report.py"], False, ""),
 ("inlet_nozzle", "inlet_nozzle", ["python3 inlet_analysis.py", "python3 nozzle_analysis.py", "python3 thermal_analysis.py",
   "python3 duct_design.py", "python3 thrust_effects.py", "python3 doors.py"], False, "CAD/drawings/report steps per HANDOFF"),
 ("avionics", ".", ["python3 avionics/src/analysis.py", "python3 avionics/src/figs.py", "python3 avionics/src/build_outputs.py"], False, ""),
 ("mission", ".", ["python3 mission/mission_model.py --rebuild"], False, "further steps in mission/HANDOFF.md"),
 ("mfg", ".", ["python3 mfg/build_mfg.py"], False, ""),
 ("flighttest", ".", ["python3 -m flighttest.build"], False, ""),
 ("wingstruct", ".", ["python3 -m wingstruct.analysis --sweep", "python3 -m wingstruct.figures",
   "python3 -m wingstruct.cad", "python3 -m wingstruct.build_docs"], True, "modal sweep ~10 min"),
 ("joints", ".", ["python3 -m joints.hatch belly side", "python3 -m joints.slip"], True, "ccx, ~6+ min"),
 ("cfd", ".", [], True, "OpenFOAM sweep: cfd/revE_sweep/HANDOFF.md (hours)"),
 ("deliver", ".", ["python3 -m deliver.pipeline.build"], False, "report/deck/xlsx/site from chapter.json files already in the tree (no --ingest needed after merge); run LAST"),
]

def run(stage, dry):
    name, cwd, cmds, heavy, note = stage
    res = []
    for c in cmds:
        env = dict(os.environ); env["PYTHONPATH"] = "." if cwd == SRC else env.get("PYTHONPATH", "")
        print(f"[{name}] ({cwd}) {c}", flush=True)
        if dry: continue
        t = time.time()
        r = subprocess.run(c, shell=True, cwd=os.path.join(ROOT, cwd), env=env)
        res.append({"cmd": c, "rc": r.returncode, "s": round(time.time() - t, 1)})
        if r.returncode: break
    return res

def check():
    bad = 0
    for name, cwd, cmds, *_ in STAGES:
        for c in cmds:
            toks = shlex.split(c.replace("PYTHONPATH=src ", ""))
            if "-m" in toks:
                mod = toks[toks.index("-m") + 1]
                env = dict(os.environ); env["PYTHONPATH"] = os.path.join(ROOT, "src") + os.pathsep + ROOT
                r = subprocess.run([sys.executable, "-c", f"import importlib.util as u,sys;sys.exit(0 if u.find_spec('{mod}') else 1)"],
                                   cwd=os.path.join(ROOT, cwd), env=env)
                ok = r.returncode == 0
            else:
                p = [t for t in toks if t.endswith(".py")]
                ok = all(os.path.exists(os.path.join(ROOT, cwd, t)) for t in p)
            if not ok: bad += 1
            print(("ok   " if ok else "MISSING ") + f"[{name}] {c}")
    return bad

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--list", action="store_true"); a.add_argument("--stage"); a.add_argument("--fast", action="store_true")
    a.add_argument("--all", action="store_true"); a.add_argument("--check", action="store_true"); a.add_argument("--dry-run", action="store_true")
    o = a.parse_args()
    if o.list:
        for s in STAGES: print(f"{s[0]:14s} {'HEAVY' if s[3] else '     '} {len(s[2])} cmd  {s[4]}")
        return 0
    if o.check: return 1 if check() else 0
    sel = [s for s in STAGES if (o.all or (o.fast and not s[3]) or (o.stage and s[0] in o.stage.split(",")))]
    if not sel: a.print_help(); return 2
    log = {}
    for s in sel: log[s[0]] = run(s, o.dry_run)
    if not o.dry_run:
        os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
        json.dump(log, open(os.path.join(ROOT, "analysis/regen_log.json"), "w"), indent=1)
    return 1 if any(r["rc"] for v in log.values() for r in v) else 0

if __name__ == "__main__": sys.exit(main())
