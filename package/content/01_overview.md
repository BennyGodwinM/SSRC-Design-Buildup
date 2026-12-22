---
id: overview
num: 1
title: Overview and honest status
group: Overview
status: draft
blurb: The story in order: F.2 cannot meet 55 lb, the closure study and engine survey, the altitude insight, Rev G.0 and G.1, and Rev G.2 (provisional) as the baseline candidate with its gates, placeholders and reconciled probabilities.
links: [requirements, revg, mass, performance, unconventional]
---
::key MTOW bill, Rev G.2 (provisional) | {{mass.total}}
::key MTOW bill, Rev G.1 / Rev F.2 reference | {{g1.mass.total}} / {{f2.mass.total}}
::key P(MTOW ≤ 25 kg), basis F | {{mass.p_le25}}
::key P(dash) M1.05, 8 km, none / mid / full Reynolds loss | {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}}
::key Joint with flame, wall, efficiency factors (none / mid / full) | {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}}
::status PROVISIONAL. Rev G.2 is the baseline candidate, not a closed design, and it is a frozen reference until the clean-CFD drag and the fuel Monte-Carlo land. The booked bill is {{mass.total}} against the {{fuel.cap_rule}} rule, but the margin after the growth allowance is {{mass.margin}}. On basis F (lumpy growth) the MTOW P50 is {{mass.mc_p50}} and P(MTOW ≤ 25 kg) is {{mass.p_le25}}. The Mach 1.05 dash at 8 km has P(T/D ≥ 1) of {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}} (none / mid / full Reynolds-index loss, with a +10 N tail-drag placeholder), so the joint probability with the mass rule is {{g2.gjmd.none}} / {{g2.gjmd.mid}} / {{g2.gjmd.full}}, and {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}} once the assumed flame-holding ({{g2.factor.flame}}), wall ({{g2.factor.wall}}) and burner-efficiency ({{g2.factor.eff}}) factors are applied. Those three factors, the tail drag, the 5.0 kg tank and the 3.025 kg module are placeholders until the owners report. Gates: the ABM-1 afterburner bench test and the engine rating test. Rev F.2, the P1000 reference, is {{f2.mass.total}} and cannot meet the rule.

## 1.1 The aircraft

SSRC-1 is a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. The Rev G.2 (provisional) baseline candidate has a 2.5 m fuselage, a delta wing of {{geom.wing_area}}, a canard of {{geom.canard}}, up fins only (the down fins are out), one JetCat P550 with a 6 % rating and the 127 mm ABM-1 afterburner (26 mm gutter, staged fuel, fuller tail, engine moved 0.07 m forward) in the aft body, a belly pod for avionics and FPV, and retractable tricycle gear. It dashes at Mach 1.05 at 8 km (26,000 ft) under a {{g2.qcap}} dynamic-pressure cap enforced by the SAS. The tank is {{g2.tank}} (hand-typed from REV_G2_PROVISIONAL.md; sized at the six-DOF 8 km P90, see 11B.4).

::fig base:package/assets/photos/bell_x1_e52-0670.jpg | Reference photo: the Bell X-1 (aircraft 6063), the first aeroplane to fly supersonic; the SSRC-1 is a much smaller unmanned vehicle chasing a similar Mach number. | Credit: NASA (AFRC photo E52-0670), public domain, https://images.nasa.gov/details/E52-0670

## 1.2 The story in order
1. <b>Rev F.2 is the P1000 reference and cannot meet 55 lb.</b> With a JetCat P1000-PRO and no reheat the bill is {{f2.mass.total}} against {{fuel.cap_rule}}; the Monte-Carlo gives only {{f2.mass.p_le25}} for meeting the rule, and the dash at 3 to 5 km is thin (T/D at M1.1, 4 km {{f2.td.h4.m1p1}}). F.2 also needs more fuel than its tank holds and lands fast (sections 11, 12, 13).
2. <b>The closure study and the engine survey show why.</b> The closure study (11.7) walks the lever ladder and finds the realistic F.2 weight is about 58 lb; the survey (25.5) shows no COTS engine closes 25 kg with a good dash probability at 4 km (engines run about 90 to 130 N/kg).
3. <b>The altitude insight.</b> Drag at fixed Mach scales with static pressure while thrust falls with density to a power below one, so flying the dash at 8 to 9 km instead of 3 to 5 km lifts the dry dash probability from about {{j:inv:invention/out/dash_alt.json#P.1.1_4000|pct|0}} to {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} for the P1000 at M1.1 (sections 12 and 25.2). Altitude lets a lighter engine dash.
4. <b>Rev G.0: the first altitude baseline.</b> One P550 with a 2000 K reheat module (3.70 kg) and a 6 % rating, wing 0.20 m², bill {{g0.mass.total}} against {{f2.mass.total}}. Dash target Mach 1.05 at 8 to 9 km.
5. <b>Rev G.1: booked inputs.</b> A shorter M6 reheat module (3.32 kg), lighter gear and avionics, bill {{g1.mass.total}}. The mass probabilities were then reconciled: the earlier 57 % and 30 % came from a stale constant and a wrong mechanism, and the reconciled basis F gave {{g1.mass.p_le25}} (section 11B.5).
6. <b>Rev G.2 (provisional): the ABM-1 afterburner.</b> The afterburner thread (PR #92) verified the M5/M6 reheat modules by two methods each and found the 2 % film does not protect the liner and the 6 mm gutters will probably not hold a flame. The ABM-1 (127 mm duct, 26 mm gutter, staged fuel, 3.025 kg with its controller and insulation) replaces them, with a fuller tail, the engine 0.07 m forward, down fins out, up-fin patch, a {{g2.tank}} tank and a {{g2.qcap}} cap. The bill falls to {{mass.total}} and P(MTOW ≤ 25 kg) rises to {{mass.p_le25}} (section 11B).
7. <b>Two gates.</b> The afterburner bench test (reheat gain is unvalidated; the model samples 0.75 to 1.08 of nominal) and the engine rating test (6 % over-rating needs a vendor controller; the P550 high-altitude envelope is unstated).

## 1.3 Honest probabilities: Rev G.1 to Rev G.2

PROVISIONAL: Rev G.2 numbers come from <code>revG2/out/g2_mc.json</code>. The flame, wall and efficiency factors, the +10 N tail drag and the 5.0 kg tank are placeholders (11B.8); the G.1 columns are the reviewed Rev G.1 results from <code>revG2/out/mass_basis.json</code> (G.1 bill), shown for progression.

| Quantity | Rev G.1 (reviewed, basis F) | Rev G.2 (provisional, basis F) |
|---|---:|---:|
| Bill against 25 kg | {{g1.mass.total}} | {{mass.total}}, margin after growth {{mass.margin}} |
| P(MTOW ≤ 25 kg) | {{g1.mass.p_le25}} (P50 {{g1.mass.mc_p50}}) | {{mass.p_le25}} (P50 {{mass.mc_p50}}); basis D {{g2.mbD.p_le25}}; basis A {{g2.mbA.p_le25}} (retired flat 0.77 kg) |
| P(dash), Mach 1.05, 8 km (none / mid / full Reynolds loss) | {{g1.gd.bill.none}} / {{g1.gd.bill.mid}} / {{g1.gd.bill.full}} | {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}} (+10 N tail-drag placeholder) |
| Joint, mass × dash | {{g1.gj.bill.none}} / {{g1.gj.bill.mid}} / {{g1.gj.bill.full}} | {{g2.gjmd.none}} / {{g2.gjmd.mid}} / {{g2.gjmd.full}} |
| Joint with flame, wall, efficiency factors | not modelled | {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}} (basis D {{g2.gjD.none}} / {{g2.gjD.mid}} / {{g2.gjD.full}}; basis A {{g2.gjA.none}} / {{g2.gjA.mid}} / {{g2.gjA.full}}) |

Earlier optimistic claims (43 to 52 % basis A, 63 to 77 % from unbooked G.0 levers) are retired; the basis A line above is shown only for comparison. Improvements that are not booked remain tracker opportunities (11B.6).

## 1.4 What else does not close, and what awaits the G.2 rerun

1. <b>Fuel.</b> The Rev G.2 tank is {{g2.tank}}, sized at the six-DOF fuel Monte-Carlo P90 at 8 km (hand-typed from the coordinator: tank needed P50 {{g2.fuel.p50}}, P90 {{g2.fuel.p90}}, P99 {{g2.fuel.p99}}; 3 of 24 runs did not land, no reheat cut-off applied). The earlier concern that fuel does not fit the annulus (6.9 L needed against 11.2 L usable with the swell trimmed) is a CAD item.
2. <b>Takeoff and landing.</b> Chain approach speed {{g1.app.kt}} (Rev G.1 chain, a 110 kt alpha-limiter floor, about 125 kt as F.2); the Rev F.2 six-DOF liftoff was near 160 to 170 kt and the F.2 no-chute roll {{gear.roll}}; not rerun on G.2.
3. <b>Awaiting the Rev G.2 rerun.</b> Sections 3 to 5, 7 to 11, 17, 18 and 23 to 24A still describe Rev F.2 subsystems (banner "Rev F.2 reference"); sections 6, 13 to 16 and 19 to 21 carry Rev G.0/G.1 results (banner "Awaiting Rev G.2 rerun"); sections 1, 2, 11 (11.7), 11B, 12, 25 and the requirements matrix are on Rev G.2 (provisional) where a G.2 file supports them. The status page lists every one. Not rerun: 3-D CFD, FEA, flutter on the new wing, SAS plant, CAD master, gear stations, pitch calibration, cost and schedule.

## 1.5 How this package is built

Every number comes from workstream outputs via a fact register (appendix C of the report); a figure or table that cannot be regenerated is a defect, and a hand-typed number is labelled where it is used. The active baseline is one switch: <code>SSRC_PKG_FACTS=G2</code> (default, PROVISIONAL) reads <code>revG2/out/g2_mc.json</code>, <code>analysis/revG2_*.json</code> and <code>params/ssrc1_revG2.json</code>; <code>G1</code>, <code>G0</code> and <code>F2</code> rebuild on the older files. All four are always available as comparison sets under the <code>g2.</code>, <code>g1.</code>, <code>g0.</code> and <code>f2.</code> prefixes (for example <code>g1.mass.total</code>, <code>f2.mass.total</code>). Where no Rev G.2 file exists yet (budget groups, closure, mc_sens) the active keys fall back to the G.1 file and the status page lists them. Chapters from workstreams whose text predates the baseline are appended with a visible flag and listed on the status page as awaiting rerun. A new revision is a regeneration: update the workstream outputs, run <code>python3 package/build.py --fetch --all</code>, and read the status page.

::open The afterburner bench test and the engine rating test have not been run; until they pass, Rev G.2 (provisional) is a candidate and the joint figure with the assumed flame, wall and efficiency factors ({{g2.gj.mid}}, mid Reynolds loss) is the honest one; it will move when the placeholders are replaced.
