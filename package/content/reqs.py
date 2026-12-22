"""Requirements with computed status. check(F) -> (status, detail); F = facts.val. Add rows here; the matrix page and report regenerate."""
def _td(F, M): return [F(f"td.h{h}.m{M}") for h in (3, 4, 5)]
def REQS(F, exists):
    out = []
    m = F("mass.total"); out.append(dict(id="R1", text="MTOW at most 25.0 kg (55.1 lb) including fuel and gear; nothing jettisoned", src="Boom rule 3.1", ev=["mass"],
        status="NOT MET" if m > 25.0 else "MET", detail=f"bill {m:.2f} kg, margin after growth {F('mass.margin'):+.2f} kg; Monte-Carlo P(MTOW<=25 kg) = {F('mass.p_le25')*100:.2f} %"))
    out.append(dict(id="R2", text="Retractable landing gear; rail, dolly and skid concepts dropped", src="Project owner 2026-12-22", ev=["gear"],
        status="MET" if F("gear.bill") else "OPEN", detail=f"3-unit COTS-hybrid retract set in bill, {F('gear.bill'):.2f} kg; takeoff and landing speeds do not close"))
    t = _td(F, "1p1"); out.append(dict(id="R3", text="M1.1 dash design point with T/D above 1 at 3 to 5 km", src="Project owner 2026-12-12", ev=["performance"],
        status="MET (THIN)" if min(t) >= 1 and min(t) < 1.1 else ("MET" if min(t) >= 1.1 else "NOT MET"), detail="T/D at M1.1 (CFD drag) " + " / ".join(f"{x:.2f}" for x in t) + " at 3/4/5 km; drag sigma moves T/D by about +/-0.14"))
    t2 = _td(F, "1p2"); out.append(dict(id="R3b", text="M1.2 stretch point", src="Project owner 2026-12-11", ev=["performance"],
        status="NOT MET" if min(t2) < 1 else ("MET (THIN)" if min(t2) < 1.1 else "MET"), detail="T/D at M1.2 (nominal, inside drag sigma) " + " / ".join(f"{x:.2f}" for x in t2) + " at 3/4/5 km"))
    out.append(dict(id="R4", text="Manufacturable in an amateur workshop", src="Project owner 2026-12-22", ev=["manufacturing", "structures"], status="PARTIAL", detail="structure DFM review done (structlight/DFM.md); no build trial, no autoclave assumed"))
    out.append(dict(id="R5", text="COTS parts first; custom only where no COTS part fits", src="Project owner 2026-12-22", ev=["gear", "avionics", "propulsion"], status="PARTIAL", detail="engine, servos, cells, brake wheels, retracts are COTS; legs, doors, bays, pod are custom"))
    out.append(dict(id="R6", text="Afterburner (reheat) option that can be manufactured", src="Project owner 2026-12-22", ev=["propulsion"], status="OPTION" if exists("prop:propulsion/reheat/HANDOFF.md") else "OPEN", detail="dash-only reheat designed as option, not in baseline mass (PR #82)"))
    out.append(dict(id="R7", text="Keep cutting weight as the design matures", src="Project owner 2026-12-22", ev=["mass"], status="ONGOING", detail="weight tracker with owners and gates in docs/revF/WEIGHT_TRACKER.md"))
    out.append(dict(id="R8", text="Mission fuel fits the tank (dash, return, reserve)", src="Mission profile", ev=["mass", "performance"], status="NOT MET", detail=f"tank {F('fuel.tank'):.1f} kg; six-DOF (PR #80) needs 5.4 to 5.9 kg"))
    out.append(dict(id="R9", text="Takeoff and landing speeds suit an RC runway", src="Design target 110 to 125 kt", ev=["gear"], status="NOT MET", detail=f"approach {F('app.kt'):.0f} kt; six-DOF liftoff 160 to 170 kt; no-chute roll {F('gear.roll')*3.281:,.0f} ft"))
    out.append(dict(id="R10", text="Flutter speed margin (project criterion ratio 1.15, ASSUMED)", src="Aeroelastics workstream", ev=["aeroelastics"], status="MET" if F("flutter.min") >= 1.15 else "NOT MET", detail=f"minimum Rev F ratio {F('flutter.min'):.2f}; GVT pending"))
    out.append(dict(id="R11", text="Cost and program time for a team of 3, Monte-Carlo and sensitivity", src="Project owner 2026-12-22", ev=["cost"], status="DELIVERED" if exists("cost:cost/chapter.json") else "OPEN", detail="PR #84 cost and schedule estimate with Monte-Carlo and sensitivity (see section 19)"))
    out.append(dict(id="R12", text="US customary units with SI in parentheses; sources cited; benny-brand", src="Project rules", ev=["references"], status="APPLIED", detail="units and citations are enforced in the builder"))
    return out
