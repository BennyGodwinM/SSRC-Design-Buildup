"""Mach sweep of isolated-canard CFD (coarse mesh L1): python3 -m ssrc.canard_act.sweep 0.8,0.95,1.3 [alpha] [t_end]"""
import sys, json, os
from .cfd import run, post
from .. import cfd_run
from ..design import ROOT
DB = os.path.join(ROOT, "analysis", "canard", "cfd_canard.json")
def main():
    Ms = [float(x) for x in sys.argv[1].split(",")]; al = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0; te = float(sys.argv[3]) if len(sys.argv) > 3 else 0.003
    for M in Ms:
        case, info = run(M, al, te, level=(1, 3), tag=f"canard_M{int(round(M*100)):03d}_a{int(al)}_L1")
        cfd_run.advance(case, 0.0008, "first", 3000); cfd_run.advance(case, te, "second", 6000)
        r = post(case, M, al); r["mesh"] = "L1 (201k-cell class)"
        rows = json.load(open(DB)) if os.path.exists(DB) else []
        rows = [x for x in rows if not (x["M"] == M and x["alpha_deg"] == al and x["mesh"] == r["mesh"])]+[r]; json.dump(rows, open(DB, "w"), indent=1); print(r, flush=True)
main()
