"""Interference, mass and CG checks against the bill of mass."""
import itertools, numpy as np

# (label, BOM ids, CAD pid prefixes)
GROUPS = [
 ("Fuselage shells, hatches, frames", ["S%02d" % i for i in range(1, 21)]+["T04"], ["FUS-"]),
 ("Inlet lip ring + duct liner + stiffeners", ["T08", "S21", "T10"], ["INL-101", "INL-102"]),
 ("Blow-in doors", ["Y91"], ["INL-20"]),
 ("JetCat P1000 engine", ["P01"], ["PRP-101"]),
 ("Mount rings, tabs", ["T02", "T03"], ["PRP-102", "PRP-103"]),
 ("Blanket, foil, tail pipe, firewall, nozzle", ["T09", "T91", "P06", "P07"], ["PRP-11", "PRP-12"]),
 ("Fuel bladders and bulkheads", ["F01", "F06"], ["FUL-"]),
 ("Wing panels, elevons, hinge pins, ribs, spars", ["S22", "S30"], ["WNG-1", "WNG-2"]),
 ("Wing root frames", ["S33"], ["WNG-30"]),
 ("Canard", ["S25"], ["CAN-"]),
 ("Tip fins", ["S35", "S36", "S37", "S38"], ["FIN-"]),
 ("Landing gear (legs, wheels, ring, bays)", ["G01L", "G01R", "G03L", "G03R", "G04L", "G04R", "G06L", "G06R", "G07", "G09", "G10"], ["GER-"]),
 ("Avionics + servos + power (envelopes)", ["Y01a", "Y01b", "Y02a", "Y02b", "Y04", "Y06", "Y10", "Y12", "Y13", "Y14", "Y15", "Y17", "Y18", "Y19", "Y24", "Y23", "Y20", "Y21", "P02", "P03", "P04", "P05", "Y16"], ["AVN-"]),
]

def mass_cg(parts, bom):
    rows = []; tot = 0.0; mx = 0.0
    byid = {r["id"]: r for r in bom}
    used = set()
    for lab, ids, pre in GROUPS:
        sel = [p for p in parts if any(p.pid.startswith(q) for q in pre)]
        mc = sum(p.mass() for p in sel); bm = sum(byid[i]["kg"] for i in ids if i in byid); used |= set(ids)
        xc = sum(p.mass()*p.cg()[0] for p in sel)/mc if mc else 0.0
        xb = sum(byid[i]["kg"]*byid[i]["x"] for i in ids if i in byid)/bm if bm else 0.0
        rows.append(dict(group=lab, cad_kg=mc, bom_kg=bm, delta_kg=mc-bm, cad_x=xc, bom_x=xb, n=len(sel)))
    cad_tot = sum(r["cad_kg"] for r in rows); bom_in = sum(r["bom_kg"] for r in rows)
    unmod = [r for r in bom if r["id"] not in used and r["id"] not in ("U01", "C01")]
    um = sum(r["kg"] for r in unmod)
    cad_x = sum(r["cad_kg"]*r["cad_x"] for r in rows)/cad_tot
    # dry bill excluding fuel and contingency
    dry = sum(r["kg"] for r in bom if r["id"] not in ("U01", "C01")); dry_x = sum(r["kg"]*r["x"] for r in bom if r["id"] not in ("U01", "C01"))/dry
    allx = (cad_tot*cad_x+sum(r["kg"]*r["x"] for r in unmod))/(cad_tot+um)
    return dict(rows=rows, cad_modelled_kg=cad_tot, bom_modelled_kg=bom_in, unmodelled=[(r["id"], r["name"], r["kg"]) for r in unmod], unmodelled_kg=um,
                cad_plus_unmod_kg=cad_tot+um, cad_plus_unmod_x=allx, bom_dry_kg=dry, bom_dry_x=dry_x, bom_total_kg=sum(r["kg"] for r in bom))

def _laminate_pair(a, b):
    """Skin/foam pairs share their faces by construction (skin = outer - core): designed contact, not an interference (the boolean on the coincident faces also takes minutes)."""
    a, b = sorted((a, b))
    if a[:3] in ("FIN", "CAN") and a[:5] == b[:5] and {a[5:], b[5:]} == {"01", "02"}: return True
    if a[:3] == "WNG" and a[:5] == b[:5] and {a[5:], b[5:]} in ({"11", "41"}, {"51", "52"}, {"70", "80"}, {"71", "81"}): return True
    return False

_PARTS = None
def _child(i, j, conn):
    try: v = _PARTS[i].solid().intersect(_PARTS[j].solid(), tol=2e-4).Volume()
    except Exception: v = -1.0
    conn.send(v); conn.close()

def interferences(parts, tol_m3=2e-9, timeout=25.0, nproc=4):
    """Pairwise solid intersections: bbox prefilter, one forked child per pair (4 at a time, no shared queues); a child stuck for `timeout` s is killed and the pair is reported with volume -2 (undecided)."""
    global _PARTS
    import multiprocessing as mp, time, os, signal
    _PARTS = parts; bbs = [p.bbox() for p in parts]; cand = []
    def ov(a, b): return not (a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2])
    for i, j in itertools.combinations(range(len(parts)), 2):
        if ov(bbs[i], bbs[j]) and not _laminate_pair(parts[i].pid, parts[j].pid): cand.append((i, j))
    ctx = mp.get_context("fork"); res = {}; active = []; nxt = 0
    while nxt < len(cand) or active:
        while nxt < len(cand) and len(active) < nproc:
            pc, cc = ctx.Pipe(False); p = ctx.Process(target=_child, args=(cand[nxt][0], cand[nxt][1], cc), daemon=True); p.start(); cc.close()
            active.append((p, pc, time.time(), nxt)); nxt += 1
        time.sleep(0.02); still = []
        for p, pc, t0, k in active:
            if pc.poll(): res[k] = pc.recv(); p.join()
            elif time.time()-t0 > timeout: os.kill(p.pid, signal.SIGKILL); p.join(); res[k] = -2.0
            else: still.append((p, pc, t0, k))
        active = still
    return [(parts[cand[k][0]].pid, parts[cand[k][1]].pid, float(v)) for k, v in res.items() if v > tol_m3 or v < 0], len(cand)
