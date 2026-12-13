"""Chunked OpenFOAM driver: python3 -m ssrc.cfd_run <case> <t_end> <first|second> [wall_s] [nproc].
Restarts from the latest written time each call (background jobs do not survive a turn, so each call is bounded by wall_s)."""
import os, re, sys, subprocess, time, glob, json
ENV = "source /usr/share/openfoam/etc/bashrc 2>/dev/null; "

def sh(cmd, cwd, timeout=None):
    return subprocess.run(["bash", "-c", ENV+cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout)

def latest(case):
    ts = []
    for d in glob.glob(os.path.join(case, "processor0", "*")) + glob.glob(os.path.join(case, "*")):
        n = os.path.basename(d)
        try:
            if os.path.isdir(d) and n not in ("0",): ts.append(float(n))
        except ValueError: pass
    return max(ts) if ts else 0.0

def setup(case, nproc):
    if not os.path.exists(os.path.join(case, "constant", "polyMesh")):
        r = sh("blockMesh > log.blockMesh 2>&1; checkMesh > log.checkMesh 2>&1; tail -n 12 log.checkMesh", case); print(r.stdout)
    if os.path.exists(os.path.join(case, "system", "setFieldsDict")) and not os.path.exists(os.path.join(case, "processor0")):
        sh("setFields > log.setFields 2>&1", case)
    if not os.path.exists(os.path.join(case, "processor0")):
        sh("decomposePar -force > log.decompose 2>&1", case)

def advance(case, t_end, scheme="second", wall=550, nproc=4, co=None):
    setup(case, nproc)
    sh(f"cp system/fvSchemes.{scheme} system/fvSchemes", case)
    if co is not None: sh(f"sed -i 's/maxCo [0-9.e-]*;/maxCo {co};/' system/controlDict", case)
    sh(f"sed -i 's/endTime [0-9.e-]*;/endTime {t_end};/; s/writeInterval [0-9.e-]*;/writeInterval 0.0005;/' system/controlDict", case)
    t0 = time.time(); tl = latest(case)
    if tl >= t_end - 1e-9: print("already at", tl); return tl
    try:
        r = sh(f"mpirun --allow-run-as-root --oversubscribe -np {nproc} rhoCentralFoam -parallel >> log.run 2>&1", case, timeout=wall)
    except subprocess.TimeoutExpired:
        sh("pkill -f rhoCentralFoam", case)
    tl = latest(case)
    tail = sh("tail -n 4 log.run", case).stdout
    print("t_latest=%.6f  wall=%.0fs\n%s" % (tl, time.time()-t0, tail)); return tl

if __name__ == "__main__":
    case = sys.argv[1]; t_end = float(sys.argv[2]); scheme = sys.argv[3] if len(sys.argv) > 3 else "second"
    wall = float(sys.argv[4]) if len(sys.argv) > 4 else 550; nproc = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    advance(case, t_end, scheme, wall, nproc)
