---
id: overview
num: 1
title: Overview and honest status
group: Overview
status: draft
blurb: The story in order: F.2 cannot meet 55 lb, the closure study and engine survey, the altitude insight, and Rev G.0 as the baseline candidate with its gates and honest probabilities.
links: [requirements, revg, mass, performance, unconventional]
---
::key MTOW bill, Rev G.0 | {{mass.total}}
::key MTOW bill, Rev F.2 reference | {{f2.mass.total}}
::key P(MTOW ≤ 25 kg), booked | {{mass.p_le25}}
::key P(dash) M1.05, 9 km | {{g.pdash.1p05.h9}}
::key Joint probability, booked | {{g.jointbooked.1p05.h9}}
::status Rev G.0 is the baseline candidate, not a closed design. The booked bill is {{mass.total}} against the {{fuel.cap_rule}} rule, but the margin after growth is {{mass.margin}}; the Monte-Carlo P50 is {{mass.mc_p50}} and P(MTOW ≤ 25 kg) is {{mass.p_le25}}. The Mach 1.05 dash at 9 km has P(T/D ≥ 1) of {{g.pdash.1p05.h9}}, so the joint probability on booked numbers is about {{g.jointbooked.1p05.h9}}. Two gates, an afterburner bench test and an engine rating test, decide whether it is real. Rev F.2, the P1000 reference, is {{f2.mass.total}} and cannot meet the rule.

## 1.1 The aircraft

SSRC-1 is a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. The Rev G.0 baseline candidate has a 2.5 m fuselage, a delta wing of {{geom.wing_area}}, a canard of {{geom.canard}}, tip fins, one JetCat P550 with a 2000 K dash reheat module and a 6 % rating in the aft body, a belly pod for avionics and FPV, and retractable tricycle gear. It dashes at Mach 1.05 at 8 to 9 km (26,000 to 30,000 ft), the project owner's choice.

::fig base:package/assets/photos/bell_x1_e52-0670.jpg | Reference photo: the Bell X-1 (aircraft 6063), the first aeroplane to fly supersonic; the SSRC-1 is a much smaller unmanned vehicle chasing a similar Mach number. | Credit: NASA (AFRC photo E52-0670), public domain, https://images.nasa.gov/details/E52-0670

## 1.2 The story in order

1. <b>Rev F.2 is the P1000 reference and cannot meet 55 lb.</b> With a JetCat P1000-PRO and no reheat the bill is {{f2.mass.total}} against {{fuel.cap_rule}}; the Monte-Carlo gives only {{f2.mass.p_le25}} for meeting the rule, and the dash at 3 to 5 km is thin (T/D at M1.1, 4 km {{f2.td.h4.m1p1}}). F.2 also needs more fuel than its tank holds and lands fast (sections 11, 12, 13).
2. <b>The closure study and the engine survey show why.</b> The closure study (11.7) walks the lever ladder and finds the realistic F.2 weight is about 58 lb; the survey (25.5) shows no COTS engine closes 25 kg with a good dash probability at 4 km (engines run about 90 to 130 N/kg).
3. <b>The altitude insight.</b> Drag at fixed Mach scales with static pressure while thrust falls with density to a power below one, so flying the dash at 8 to 9 km instead of 3 to 5 km lifts the dry dash probability from about {{j:inv:invention/out/dash_alt.json#P.1.1_4000|pct|0}} to {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} for the P1000 at M1.1 (sections 12 and 25.2). Altitude lets a lighter engine dash.
4. <b>Rev G.0 is the baseline candidate.</b> One P550 with a 2000 K reheat module and a 6 % rating, wing 0.20 m², bill {{mass.total}} against {{f2.mass.total}} (section 11B). Dash target Mach 1.05 at 8 to 9 km.
5. <b>Two gates.</b> The afterburner bench test (reheat gain is unvalidated; the model samples 0.75 to 1.08 of nominal) and the engine rating test (6 % over-rating needs a vendor controller; the P550 high-altitude envelope is unstated).

## 1.3 Honest probabilities: reviewed (booked) and claimed

| Quantity | Reviewed, booked numbers | Claimed (optimistic) |
|---|---:|---:|
| Bill against 25 kg | {{mass.total}}, margin after growth {{mass.margin}} | n/a |
| P(MTOW ≤ 25 kg) | {{mass.p_le25}} (P50 {{mass.mc_p50}}), lever shortfall included | {{g.mc_noshort.p_le25}} without lever shortfall (P50 {{g.mc_noshort.p50}}) |
| P(dash), Mach 1.05 | {{g.pdash.1p05.h9}} at 9 km, {{g.pdash.1p05.h8}} at 8 km, with the Reynolds-index loss | 96 % without it (REV_G0.md) |
| Joint | about {{g.jointbooked.1p05.h9}} at 9 km | 63 to 77 % (stacks unbooked levers, drops the Reynolds loss; REV_G0.md) |
| Dash at Mach 1.1 | {{g.pdash.1p1.h9}} at 9 km | n/a |

The claimed numbers need about 1 kg of levers that are not in the bill (hatches, weigh-as-built, down fins, engine length, paint, thin ply, lattice); they remain tracker opportunities, not booked savings (11B.6).

## 1.4 What else does not close, and what is still Rev F.2

1. <b>Fuel.</b> The Rev G.0 tank holds {{fuel.tank}}; the six-DOF run burns about 5.0 kg to Mach 1.05 at 9 km, but the reheat lasts about 13 s against a 30 s budget, and two reciprocal runs need two bursts.
2. <b>Takeoff and landing.</b> Chain approach speed {{app.kt}} with a 110 kt alpha-limiter floor (about 125 kt as F.2); the Rev F.2 six-DOF liftoff was near 160 to 170 kt and the F.2 no-chute roll {{gear.roll}}; not rerun on G.0.
3. <b>Still Rev F.2.</b> Sections 3 to 10 and 14 to 24A describe Rev F.2 subsystems and say so in a banner ("Rev F.2 reference"); the status page lists them as awaiting their Rev G.0 rerun. Not rerun: 3-D CFD, FEA, flutter on the new wing, SAS plant, CAD master, gear stations, pitch calibration, cost and schedule.

## 1.5 How this package is built

Every number comes from workstream outputs via a fact register (appendix C of the report); a figure or table that cannot be regenerated is a defect. The active baseline is one switch: <code>SSRC_PKG_FACTS=G</code> (default) reads <code>analysis/revG_*.json</code> and <code>params/ssrc1_revG.json</code>; <code>SSRC_PKG_FACTS=F2</code> rebuilds the package on the F.2 files. The F.2 numbers are always available under the <code>f2.</code> prefix (for example <code>f2.mass.total</code>) for comparison. Chapters from workstreams whose text predates the baseline are appended with a visible flag and listed on the status page as awaiting rerun. A new revision is a regeneration: update the workstream outputs, run <code>python3 package/build.py --fetch --all</code>, and read the status page.

::open The afterburner bench test and the engine rating test have not been run; until they pass, Rev G.0 is a candidate and the 20 % joint figure is the honest one.
