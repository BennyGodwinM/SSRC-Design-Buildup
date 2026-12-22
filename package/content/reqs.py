"""Requirements with computed status. check(F) -> (status, detail); F = facts.val. Add rows here; the matrix page and report regenerate."""
def _td(F, M): return [F(f"td.h{h}.m{M}") for h in (3, 4, 5)]
def REQS(F, exists, rev="G1"):
    out = []
    G = rev in ("G0", "G1", "G2"); RL = {"F2": "Rev F.2", "G0": "Rev G.0", "G1": "Rev G.1", "G2": "Rev G.2 (provisional)"}[rev]
    m = F("mass.total"); p25 = F("mass.p_le25")
    st = ("NOT MET" if m > 25.0 else ("MET ON BILL" if (G and (F("mass.margin") < 0 or p25 < 0.5)) else "MET"))
    out.append(dict(id="R1", text="MTOW at most 25.0 kg (55.1 lb) including fuel and gear; nothing jettisoned", src="Boom rule 3.1", ev=["mass", "revg"] if G else ["mass"],
        status=st, detail=f"bill {m:.2f} kg, margin after growth {F('mass.margin'):+.2f} kg; Monte-Carlo P50 {F('mass.mc_p50'):.2f} kg, P(MTOW<=25 kg) = {p25*100:.1f} %" + ("; mass basis F (lumpy growth, mean = policy growth), reconciled in docs/revG/MASS_BASIS.md" if rev in ("G1", "G2") else ("; booked numbers, lever shortfall included" if G else ""))))
    out.append(dict(id="R2", text="Retractable landing gear; rail, dolly and skid concepts dropped", src="Project owner 2026-12-22", ev=["gear"],
        status="MET" if F("gear.bill") else "OPEN", detail=f"3-unit COTS-hybrid retract set in bill, {F('gear.bill'):.2f} kg; takeoff and landing speeds do not close"))
    if G:
        if rev == "G2":
            pd = F("g2.gd.mid"); pm = F("g.pdash.1p1.h9"); sg = lambda p: "MET" if p >= 0.9 else ("GATED" if p >= 0.5 else "NOT MET")
            out.append(dict(id="R3", text=f"Mach 1.05 dash at 8 km with T/D above 1 (project owner choice, {RL})", src="Project owner 2026-12-22", ev=["revg", "performance"], status=sg(pd),
                detail=f"PROVISIONAL: P(T/D>=1) at 8 km {F('g2.gd.none')*100:.0f} / {pd*100:.0f} / {F('g2.gd.full')*100:.0f} % for no / mid / full Reynolds-index loss (+10 N tail-drag placeholder); joint with the 25 kg rule {F('g2.gjmd.none')*100:.0f} / {F('g2.gjmd.mid')*100:.0f} / {F('g2.gjmd.full')*100:.0f} %, {F('g2.gj.none')*100:.0f} / {F('g2.gj.mid')*100:.0f} / {F('g2.gj.full')*100:.0f} % with the assumed flame, wall and efficiency factors; gated by the ABM-1 bench test and the engine rating test"))
        elif rev == "G1":
            pd = F("gd.bill.mid"); pm = F("g.pdash.1p1.h9"); sg = lambda p: "MET" if p >= 0.9 else ("GATED" if p >= 0.5 else "NOT MET")
            out.append(dict(id="R3", text=f"Mach 1.05 dash at 8 to 9 km with T/D above 1 (project owner choice, {RL})", src="Project owner 2026-12-22", ev=["revg", "performance"], status=sg(pd),
                detail=f"P(T/D>=1) at 8 km {F('gd.bill.none')*100:.0f} / {pd*100:.0f} / {F('gd.bill.full')*100:.0f} % for no / mid / full Reynolds-index loss (9 km sampled {F('g.pdash.1p05.h9')*100:.0f} %); joint with the 25 kg rule {F('gj.bill.none')*100:.0f} / {F('gj.bill.mid')*100:.0f} / {F('gj.bill.full')*100:.0f} % booked, {F('gj.fins.mid')*100:.0f} % (mid) with structure input and fins out, {F('gj.m5.mid')*100:.0f} % (mid) with the unproven M5 module; gated by the afterburner bench test and the engine rating test"))
        else:
            pd = F("g.pdash.1p05.h9"); pm = F("g.pdash.1p1.h9"); sg = lambda p: "MET" if p >= 0.9 else ("GATED" if p >= 0.5 else "NOT MET")
            out.append(dict(id="R3", text=f"Mach 1.05 dash at 8 to 9 km with T/D above 1 (project owner choice, {RL})", src="Project owner 2026-12-22", ev=["revg", "performance"], status=sg(pd),
                detail=f"P(T/D>=1) {pd*100:.0f} % at 9 km ({F('g.pdash.1p05.h8')*100:.0f} % at 8 km, {F('g.pdash.1p05.h10')*100:.0f} % at 10 km), Reynolds-index loss included; gated by the afterburner bench test and the engine rating test"))
        out.append(dict(id="R3b", text="Mach 1.1 stretch point", src="Project owner 2026-12-11", ev=["revg", "performance"], status=sg(pm),
            detail=f"P(T/D>=1) {pm*100:.0f} % at 9 km (Rev G.1 dash Monte-Carlo, not rerun on G.2); Rev F.2 chain T/D at M1.1, 4 km was {F('f2.td.h4.m1p1'):.2f} (dry P1000)"))
    else:
        t = _td(F, "1p1"); out.append(dict(id="R3", text="M1.1 dash design point with T/D above 1 at 3 to 5 km", src="Project owner 2026-12-12", ev=["performance"],
            status="MET (THIN)" if min(t) >= 1 and min(t) < 1.1 else ("MET" if min(t) >= 1.1 else "NOT MET"), detail="T/D at M1.1 (CFD drag) " + " / ".join(f"{x:.2f}" for x in t) + " at 3/4/5 km; drag sigma moves T/D by about +/-0.14"))
        t2 = _td(F, "1p2"); out.append(dict(id="R3b", text="M1.2 stretch point", src="Project owner 2026-12-11", ev=["performance"],
            status="NOT MET" if min(t2) < 1 else ("MET (THIN)" if min(t2) < 1.1 else "MET"), detail="T/D at M1.2 (nominal, inside drag sigma) " + " / ".join(f"{x:.2f}" for x in t2) + " at 3/4/5 km"))
    out.append(dict(id="R4", text="Manufacturable in an amateur workshop", src="Project owner 2026-12-22", ev=["manufacturing", "structures"], status="PARTIAL", detail="structure DFM review done (structlight/DFM.md); no build trial, no autoclave assumed"))
    out.append(dict(id="R5", text="COTS parts first; custom only where no COTS part fits", src="Project owner 2026-12-22", ev=["gear", "avionics", "propulsion"], status="PARTIAL", detail="engine, servos, cells, brake wheels, retracts are COTS; legs, doors, bays, pod are custom"))
    out.append(dict(id="R6", text="Afterburner (reheat) option that can be manufactured", src="Project owner 2026-12-22", status=("GATED" if G else ("OPTION" if exists("prop:propulsion/reheat/HANDOFF.md") else "OPEN")), ev=["revg", "propulsion"] if G else ["propulsion"],
        detail=(f"2000 K dash reheat module is in the {RL} baseline bill ({'ABM-1 127 mm module, 26 mm gutter, staged fuel, 3.025 kg (hand-typed, provisional)' if rev == 'G2' else ('M6 0.7 m duct, 3.32 kg incl. relight and controller' if rev == 'G1' else '3.70 kg module')}); needs the afterburner bench test (flame, wall, efficiency are assumed priors until then)" if G else "dash-only reheat designed as option, not in baseline mass (PR #82)")))
    out.append(dict(id="R7", text="Keep cutting weight as the design matures", src="Project owner 2026-12-22", ev=["mass"], status="ONGOING", detail="weight tracker with owners and gates in docs/revF/WEIGHT_TRACKER.md"))
    out.append(dict(id="R8", text="Mission fuel fits the tank (dash, return, reserve)", src="Mission profile", ev=["mass", "performance"], status=("MET (THIN)" if G else "NOT MET"), detail=(f"PROVISIONAL: tank {F('g2.tank'):.1f} kg sized at the six-DOF fuel Monte-Carlo P90 at 8 km (hand-typed: tank needed P50 {F('g2.fuel.p50'):.1f}, P90 {F('g2.fuel.p90'):.1f}, P99 {F('g2.fuel.p99'):.1f} kg; 3 of 24 runs did not land, no reheat cut-off applied)" if rev == "G2" else f"tank {F('fuel.tank'):.1f} kg; six-DOF 07:45Z burns 5.0 kg to Mach 1.05 at 9 km and the racetrack needs 5.4 to 6.0 kg (REV_G0.md, MASS_BASIS.md); reheat duration 13 s vs 30 s budget is disputed" if G else f"tank {F('fuel.tank'):.1f} kg; six-DOF (PR #80) needs 5.4 to 5.9 kg")))
    out.append(dict(id="R9", text="Takeoff and landing speeds suit an RC runway", src="Design target 110 to 125 kt", ev=["gear"], status="NOT MET", detail=f"approach {F('app.kt'):.0f} kt; six-DOF liftoff 160 to 170 kt; no-chute roll {F('gear.roll')*3.281:,.0f} ft"))
    out.append(dict(id="R10", text="Flutter speed margin (project criterion ratio 1.15, ASSUMED)", src="Aeroelastics workstream", ev=["aeroelastics"], status="MET" if F("flutter.min") >= 1.15 else "NOT MET", detail=f"minimum {RL + ' chain' if G else 'Rev F'} ratio {F('flutter.min'):.2f}; GVT pending"))
    out.append(dict(id="R11", text="Cost and program time for a team of 3, Monte-Carlo and sensitivity", src="Project owner 2026-12-22", ev=["cost"], status="DELIVERED" if exists("cost:cost/chapter.json") else "OPEN", detail="PR #84 cost and schedule estimate with Monte-Carlo and sensitivity (see section 19)"))
    if G: out.append(dict(id="R13", text="P550 rated 6 % over its data-sheet thrust (needs vendor controller)", src=RL + " definition (inherited from Rev G.0)", ev=["revg", "propulsion"], status="GATED", detail="engine rating test; thrust x1.12 in the chain, sampled 1.0 to 1.12 in the Monte-Carlo"))
    out.append(dict(id="R12", text="US customary units with SI in parentheses; sources cited; benny-brand", src="Project rules", ev=["references"], status="APPLIED", detail="units and citations are enforced in the builder"))
    return out
