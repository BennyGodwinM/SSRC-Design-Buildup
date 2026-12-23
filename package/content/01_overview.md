---
id: overview
num: 1
title: Overview and honest status
group: Overview
status: draft
blurb: The story in order: F.2 cannot meet 55 lb, the closure study and engine survey, the altitude insight, Rev G.0 and G.1, and Rev G.2 (provisional) as the baseline candidate with its gates, placeholders and reconciled probabilities.
links: [requirements, revg, mass, performance, unconventional]
---
::key Baseline | Rev G.2 rc8 (F.2 is the reference)
::key MTOW bill, ex-C01 (C01 {{g2c.c01}} held) | {{mass.total}}
::key MTOW P50 / P(≤ 25 kg), policy growth | {{mass.mc_p50}} / {{mass.p_le25}}
::key MTOW P50 / P(≤ 25 kg), audited growth | {{g2c.aud.p50}} / {{g2c.aud.p_le25}}
::key P(dash) / joint (policy), Mach 1.05, 8 km, 6 % rating | {{rc5.dash.a.mid}} / {{rc5.joint.a.mid}}
::status Rev G.2 rc8 is the baseline candidate and it is not closed. The bill is {{rc5.bill_c01}} including the contingency ({{mass.total}} ex-C01) against the {{fuel.cap_rule}} rule, MTOW P50 is {{mass.mc_p50}} with P(MTOW ≤ 25 kg) {{mass.p_le25}} on the project growth policy, and {{g2c.aud.p50}} with {{g2c.aud.p_le25}} on the audited growth basis; both bases are shown everywhere because the choice moves the answer by about 17 points. Dash drag at Mach 1.05, 8 km is {{rc5.drag8}} booked from CAD jet-on 3-D Euler CFD (the earlier chain recalibration, x1.87, was withdrawn after closed-base suction was found). The dash criterion is met in {{rc5.dash.a.mid}} of draws; the joint with the mass rule and the burner rig priors is {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited, and {{rc7.attempt.pol}} / {{rc7.attempt.aud}} per attempt including fuel adequacy. Nothing about the afterburner or the engine rating is proven: both are test gates. The engine weight (GL variant +0.305 kg), the aft-skin gauge and the landing CG margin (0.03 to 0.05 m aft of the neutral point, SAS flight-critical) are the open items that can move the answer. Rev G.2 rc8 is final as a design candidate (2026-12-23): the wing-root gear fairing is settled as d3h6 (CFD +{{rc8.gear_drag_cfd}} on the true skin, booked +{{rc8.gear_drag_book}}), and the probabilities are unchanged to rounding from rc7. Section 11C lists what rc8 changed and what it leaves open.

## 1.0 Executive status

The one-page version is the <a href="status.html">executive status page</a>: what analysis supports, what is unproven and which test proves it, and the ranked risks.

## 1.1 The aircraft

SSRC-1 is a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. The Rev G.2 rc8 baseline candidate has a 2.57 m fuselage, a delta wing of {{geom.wing_area}}, a canard of {{geom.canard}}, up fins only (the down fins are out), one JetCat P550 with a 6 % rating (8 % for the dash seconds in the R-lite variant) and the 127 mm ABM-1 afterburner (26 mm gutter, staged fuel, 20 s burn lit at Mach 0.9) in the aft body, a belly pod for avionics and FPV, and retractable tricycle gear. It dashes at Mach 1.05 at 8 km (26,000 ft) under a {{g2.qcap}} dynamic-pressure cap enforced by the SAS. The tank is {{g2c.tank}} (rc4: six-DOF fuel at the 6 % rating and 20 s burn plus ground idle and reserve; see 11B.0).

::fig base:package/assets/photos/bell_x1_e52-0670.jpg | Reference photo: the Bell X-1 (aircraft 6063), the first aeroplane to fly supersonic; the SSRC-1 is a much smaller unmanned vehicle chasing a similar Mach number. | Credit: NASA (AFRC photo E52-0670), public domain, https://images.nasa.gov/details/E52-0670

## 1.2 The story in order
1. <b>Rev F.2 is the P1000 reference and cannot meet 55 lb.</b> With a JetCat P1000-PRO and no reheat the bill is {{f2.mass.total}} against {{fuel.cap_rule}}; the Monte-Carlo gives only {{f2.mass.p_le25}} for meeting the rule, and the dash at 3 to 5 km is thin (T/D at M1.1, 4 km {{f2.td.h4.m1p1}}). F.2 also needs more fuel than its tank holds and lands fast (sections 11, 12, 13).
2. <b>The closure study and the engine survey show why.</b> The closure study (11.7) walks the lever ladder and finds the realistic F.2 weight is about 58 lb; the survey (25.5) shows no COTS engine closes 25 kg with a good dash probability at 4 km (engines run about 90 to 130 N/kg).
3. <b>The altitude insight.</b> Drag at fixed Mach scales with static pressure while thrust falls with density to a power below one, so flying the dash at 8 to 9 km instead of 3 to 5 km lifts the dry dash probability from about {{j:inv:invention/out/dash_alt.json#P.1.1_4000|pct|0}} to {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} for the P1000 at M1.1 (sections 12 and 25.2). Altitude lets a lighter engine dash.
4. <b>Rev G.0: the first altitude baseline.</b> One P550 with a 2000 K reheat module (3.70 kg) and a 6 % rating, wing 0.20 m², bill {{g0.mass.total}} against {{f2.mass.total}}. Dash target Mach 1.05 at 8 to 9 km.
5. <b>Rev G.1: booked inputs.</b> A shorter M6 reheat module (3.32 kg), lighter gear and avionics, bill {{g1.mass.total}}. The mass probabilities were then reconciled: the earlier 57 % and 30 % came from a stale constant and a wrong mechanism, and the reconciled basis F gave {{g1.mass.p_le25}} (section 11B.5).
6. <b>Rev G.2: the ABM-1 afterburner, then rc2c to rc8.</b> The afterburner thread (PR #92) found the 2 % film does not protect the liner and 6 mm gutters will probably not hold a flame, and replaced the M5/M6 modules with the ABM-1 (127 mm, 26 mm gutter, staged fuel; R-lite {{g2c.module}} booked). With the engine at the master station and a 2.57 m body, down fins out, a 24-ply up-fin patch, aft-fold gear and a {{g2c.tank}} tank, the bill is {{mass.total}} ex-C01 and P(MTOW ≤ 25 kg) {{mass.p_le25}} policy / {{g2c.aud.p_le25}} audited (section 11B). Rev G.2 rc8 (2026-12-23) settled the main gear: CFD drag-cut ranking on the true skin put the wing-root d3h6 teardrop fairing first (+12.6 N), the belly stowage was dropped, and the gear leg was reconciled with the structure thread (round 16 x 1.5 mm tube, 10 mm Ti rod, strut MG-106). See section 11C.
7. <b>The drag story.</b> The first clean 3-D Euler runs gave 440 N (G.0) and 491 N (F.2) at Mach 1.05, 9 km against 357 N in the chain, so the chain was recalibrated (x1.87) and every earlier dash figure turned out optimistic. A second CFD thread then found closed-base suction in part of that CFD, so the corrected drag, dash and joint numbers are awaited as rc5 (section 12.0).
8. <b>Two gates.</b> The afterburner bench test (reheat gain unvalidated) and the engine rating test (6 % over-rating needs a vendor controller; 8 % for the dash seconds in R-lite; the P550 high-altitude envelope is unstated).

## 1.3 Honest probabilities: where each number comes from

| Quantity | Rev F.2 (reference) | Rev G.1 (reviewed) | Rev G.2 rc8 |
|---|---|---|---|
| Bill against 25 kg | {{f2.mass.total}} | {{g1.mass.total}} | {{rc5.bill_c01}} incl. C01 ({{mass.total}} ex-C01; margin after growth {{g2c.margin_pol}} policy, {{g2c.margin_aud}} audited) |
| MTOW P50, policy growth | n/a (see 11) | {{g1.mass.mc_p50}} | {{mass.mc_p50}} |
| P(MTOW ≤ 25 kg), policy / audited | {{f2.mass.p_le25}} | {{g1.mass.p_le25}} | {{mass.p_le25}} / {{g2c.aud.p_le25}} |
| P(dash) Mach 1.05, 8 km, mid Reynolds | optimistic, chain basis | {{g1.gd.bill.mid}} (chain basis, optimistic) | {{rc5.dash.a.mid}} at k 1.0, {{rc5.dash.k11.a.mid}} at k 1.1 (6 % rating; CFD jet-on drag {{rc5.drag8}}); rc2c chain-basis history {{g2c.dash.a.h8.mid}} to {{g2c.dash.b.h8.mid}} |
| Joint (mass, dash, flame, wall, efficiency) | not meaningful | {{g1.gj.bill.mid}} (chain basis) | {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited ex-fuel; {{rc7.attempt.pol}} / {{rc7.attempt.aud}} per attempt incl. fuel; {{rc5.joint.k124.a.mid.pol}} / {{rc5.joint.k124.a.mid.aud}} at the old chain bound k 1.24 |

Earlier optimistic claims (43 to 52 % basis A, 63 to 77 % from unbooked G.0 levers, 83 % G.2 provisional dash) are retired. The rc2c and rc4 dash and joint values rested on a drag basis that was withdrawn; they are history.

## 1.4 What else does not close, and what awaits the G.2 rerun

1. <b>Fuel.</b> The fuel load is {{g2c.tank}} (tank volume sized for 5.4 kg); it is the light-air P90 of a 60-run six-DOF Monte-Carlo, so moderate turbulence is a flight limit; the per-attempt fuel adequacy prior is 0.90.
2. <b>Takeoff and landing.</b> Minimal-flare landing concept at 140 kt with the chute at touchdown, 22 of 24 runs inside limits; strip about 2,900 ft (derivation open, section 13).
3. <b>Awaiting a G.2 rerun.</b> Stability and control, SAS, flutter, the full CAD drawing set (G.0), the cost estimate (priced on the G.0 bill; its dash odds predate the CFD), the campaign Monte-Carlo and the layup schedules. Each section's banner says which revision its numbers belong to; the status page lists them.

## 1.5 How this package is built

Every number comes from workstream outputs via a fact register (appendix C of the report); a figure or table that cannot be regenerated is a defect, and a hand-typed number is labelled where it is used. The active baseline is one switch: <code>SSRC_PKG_FACTS=G2</code> (default) reads <code>revG2/out/rc5_k10.json</code>, <code>rc5_k11.json</code>, <code>rc5_k124.json</code> (mass, dash, joint), <code>rc4.json</code> and <code>rc2.json</code> (history), <code>analysis/revG2_*.json</code> and <code>params/ssrc1_revG2.json</code>; <code>G1</code>, <code>G0</code> and <code>F2</code> rebuild on the older files. All four are always available as comparison sets under the <code>g2.</code>, <code>g1.</code>, <code>g0.</code> and <code>f2.</code> prefixes (for example <code>g1.mass.total</code>, <code>f2.mass.total</code>). Where no Rev G.2 file exists yet (budget groups, closure, mc_sens) the active keys fall back to the G.1 file and the status page lists them. Chapters from workstreams whose text predates the baseline are appended with a visible flag and listed on the status page as awaiting rerun. A new revision is a regeneration: update the workstream outputs, run <code>python3 package/build.py --fetch --all</code>, and read the status page.

::open Gate A (afterburner bench) and gate B (engine rating) have not been run, and the dash and joint figures are model results with assumed burner priors (flame 0.85, wall 0.99, efficiency 0.92), not measurements.
