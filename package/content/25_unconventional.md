---
id: unconventional
num: 25
title: Studies behind Rev G.0 to G.2 rc8 and the open options (custom engine, altitude engines, high-altitude links, ABM-1)
group: Program
status: draft
blurb: The altitude and engine studies that led to Rev G.0, G.1 and G.2 (now at rc8; the baseline is described in sections 11B and 11C), the afterburner thread's ABM-1 that Rev G.2 adopts, and the custom-engine and link options that remain options.
links: [revg, mass, propulsion, performance]
---
::key Rev F.2 dry dash probability, M1.1 at 4 km | {{j:base:engine_survey/out/survey.json#cands.0.p.1.1_4000|pct|0}}
::key Rev G altitude concept (PR #91), P50 MTOW as claimed (all levers, relight policy A) | {{j:inv:invention/out/rev_g.json#ladder.5.p50|kg|2}}; dead-stick option B {{j:inv:invention/out/rev_g.json#ladder.6.p50|kg|2}}
::key Rev G.2 rc8 baseline (active) | bill {{rc5.bill_c01}} incl. C01 ({{mass.total}} ex-C01), P50 {{mass.mc_p50}} policy / {{g2c.aud.p50}} audited, P(MTOW <= 25 kg) {{mass.p_le25}} / {{g2c.aud.p_le25}}; dash M1.05 at 8 km {{rc5.dash.a.mid}} (6 % rating, k 1.0, booked airframe drag {{rc5.drag8}} plus the d3h6 gear fairing at +{{rc8.gear_drag_book}}, mid Reynolds); joint {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}, per attempt incl. fuel {{rc7.attempt.pol}} / {{rc7.attempt.aud}}
::key Custom-engine concept A nominal MTOW | {{j:ceng:customengine/out/results.json#concepts.12.mtow|kg|2}}
::status Rev G is no longer an option under study: it was frozen as Rev G.0, booked as Rev G.1 and is now Rev G.2 rc8 (SSRC_REV=G2H), the baseline (single P550 with the ABM-1 reheat module in R-lite form, dash at Mach 1.05 and 8 km), and is described, with its bill, the reconciled mass basis and honest probabilities, in sections 11B and 11C. This section keeps the studies behind it (the altitude insight, the engine survey, PR #91's claims) and the options that are still options: the custom engine (PR #92) and the high-altitude link note. Every claim below is the source thread's claim; the review items that could change it are listed with it and again in 25.7. The Rev F.2 P1000 (bill {{f2.mass.total}}, dry dash probability {{j:base:engine_survey/out/survey.json#cands.0.p.1.1_4000|pct|0}} at 4 km) is the reference that cannot meet 55 lb; Rev G.0 weighed {{g0.mass.total}}, Rev G.1 {{g1.mass.total}} and Rev G.2 rc8 {{mass.total}} ex-C01 ({{rc5.bill_c01}} with C01). The afterburner thread of the custom-engine study (PR #92) is no longer only an option: its ABM-1 module is part of Rev G.2 (25.8).

## 25.0 Rev G.2 rc8: where the studies landed

The active baseline is <b>Rev G.2 rc8</b> (docs/revG/REV_G2_RC8_GEAR.md, 16:00Z rebooking, SSRC_REV=G2H, 2026-12-23): one COTS JetCat P550 (5.00 kg booked) with the 127 mm ABM-1 reheat module in its R-lite form ({{g2c.module}}, 20 s burn limit, light-off at Mach 0.90 to 0.95), dash Mach 1.05 at 8 km (26,250 ft), fuselage 2.57 m, wing 0.20 m&sup2;, fuel load {{g2c.tank}}, main gear at the wing root under the d3h6 teardrop fairing. Bill {{rc5.bill_c01}} incl. C01 ({{mass.total}} ex-C01, C01 {{g2c.c01}}); P50 {{mass.mc_p50}} and P(MTOW ≤ 25 kg) {{mass.p_le25}} on policy growth, {{g2c.aud.p50}} and {{g2c.aud.p_le25}} on audited growth (rc8 doc, typed). History of the odds: 55 % and 80 % at rc5, 43 % and 70 % at rc6.1, 77 % and 94 % at rc7, moved by the engine row (5.40 to 5.00 kg on the P550-PRO datasheet, 4.90 kg; GL variant 5.305 kg, unbooked) and by lever G26 for the gear (+0.025 kg at rc8). Dash drag at M1.05 and 8 km is booked at {{rc5.drag8}} for the airframe (CFD basis; +10 N ABM-1 tail growth carried; the chain value {{g2c.D8}} of rc2c to rc4 is history) with the gear fairing booked on top at +{{rc8.gear_drag_book}} (CFD +{{rc8.gear_drag_cfd}} true skin, trim drag {{rc8.trim_drag}}, 2 N band ring). Dash probability against the six-DOF rc8 curve is flat to about +40 N of gear drag, so the booking leaves it at about 100 % (24 of 24 hold M1.02 for 5 s and land, section 11C.3); the rc5 mid Reynolds figure is {{rc5.dash.a.mid}} at k 1.0, {{rc5.dash.k11.a.mid}} at k 1.1, {{rc5.dash.k124.a.mid}} at k 1.24 (R-lite {{rc5.dash.b.mid}} / {{rc5.dash.k11.b.mid}} / {{rc5.dash.k124.b.mid}}); joint with the mass rule and the assumed flame 0.85, wall 0.99 and efficiency 0.92 factors {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited, and {{rc7.attempt.pol}} / {{rc7.attempt.aud}} per attempt after the fuel adequacy prior {{rc7.adeq}}. **FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune** (interim: alpha 6° dCL −0.0305, dCm +0.0145; alpha 10° −0.0363 / +0.0223 at 126 kt; landing 14 of 24 against 17 of 24; P90 sink 2.78 against 1.06 m/s; Mach 1.05 dCL −0.031, dCm +0.0062); these are not in the booked odds. The studies of 25.2 to 25.7 are the route that led here; they are <b>not</b> G.2 results.

| Study | Revision of its numbers | What G.2 rc8 takes from it |
|---|---|---|
| Altitude insight (PR #91, 25.3) | Rev F.2 P1000 | Dash flown at 8 km, not 4 km. Its dry-P1000 probabilities are history. |
| Custom core A, P1000 uprate (PR #92, 25.4) | Rev F.2 / G.0 | Nothing booked; kept as options. |
| Engine survey (PR #74 addendum, 25.5) | Rev F.2 | Why the P550 plus reheat is the candidate. |
| ABM-1 and R-lite (PR #92 abm, 25.8) | G.2 rc2 (R3.1 to R3.5), rc7 booking | Module {{g2c.module}} booked (rc7, unchanged in rc8); 8 % rating and Cv 0.99 are the R-lite credit. |
| Shaping proposal (invention/p550, PROPOSAL_G2_SHAPING.md, rev 2 on the aft-fold gear) | G.2, Euler-calibrated | Body 2.57 m; <b>no shaping drag credit booked</b> (0 N, REV_G2_RC2 placeholder list). The gear fairing it discussed (A2 / A3) is replaced by the CFD-ranked d3h6 (11C.2). |

<b>What the shaping study says and what is booked.</b> From PROPOSAL_G2_SHAPING.md (rev 2, aft-fold gear; hand-typed, labelled): one Euler calibration point (96 N for a 2.7 m body against 117 N for the G.0 body, axisymmetric, M1.05, 9 km) shows that area-rule deltas at smoothing SM 25 must be scaled by 0.38, uncertain by at least ±0.15. On that basis the gear fairing variants A2 / A3 cost +4 to +5 N against none (history: the later true-skin CFD of the wing-root fairings gives +12.6 N for d3h6 and +30 to +75 N for the earlier shapes, so these early estimates were low); a re-shaped body at the 2.57 m length gains only 1 to 3 N; a 2.7 m body with a 0.13 m plug would gain 10 to 14 N for +0.05 to +0.08 kg and a CAD reflow; fin sweep of 40 to 45 degrees (E1, 10 to 14 N expected) and thickness ×0.75 (E2, 15 to 30 N expected) are physical arguments awaiting 3-D CFD. The note's own conclusion is that shaping alone at 2.57 m cannot supply the 40 N it was asked for. Rev G.2 rc2c therefore books <b>zero</b> shaping, fin-sweep and thickness credit; those items are the recovery levers that decide the joint (REV_G2F_PREP.md, 11:30Z and 11:40Z tables: at 8 km, drag recovery of 40 to 70 N moves the 6 % rating joint from single digits to 15 to 33 % on the audited basis of that revision).

::fig pf:customengine/abm/figL1_levers_8000.png | ABM thrust levers at M1.05, 8 km (REPORT_ABM_R3.md, round 3): the recommended maximum-thrust set R and the lighter R-lite (8 % rating plus Cv 0.99, +24 N P50 in the source). | customengine/abm (PR #92), 2026-12-22
::fig pf:customengine/abm/figG1_g2_tail.png | G.2 tail fit of the 127 mm burner against the 2.57 m skin (R3.2 to R3.4). | customengine/abm (PR #92)

Not carried: the 2100 K and 2200 K options (late fuelling, tapered liner), the C-D nozzle (+6 N for 0.15 kg, not worth it per R3.1) and the 10 % rating. Credit split for R-lite (REV_G2F_PREP.md, 11:25Z): 8 % rating +17 N (proved or refuted at gate B) and nozzle Cv +8 N (unprovable on the static stand at nozzle pressure ratio about 1.15 against 3.3 to 3.9 in flight).

## 25.1 Why these options exist

The Rev F.2 closure study (11.7) found that the 55 lb (25 kg) Boom mass rule is not met and that the M1.1 dash closes on thrust only with a thin margin at 4 km. Two quantities are in tension. Heavier engines or reheat buy dash probability and cost mass. Lighter engines save mass and lose the dash. Rev G.0 (11B) is the route taken. The studies below attack that tension from four sides: change <i>where</i> the dash is flown (the Rev G concept, now realised in G.0), change <i>the engine</i> (custom core, reheat, uprate), survey <i>other engines</i> (the PR #74 addendum), and make the vehicle <i>controllable at the new altitude</i> (links).

## 25.2 Theory common to the options

<b>Thrust lapse.</b> A turbojet's net thrust falls with ambient density roughly as a power law, <i>F/F<sub>0</sub> ≈ (ρ/ρ<sub>0</sub>)<sup>n</sup></i> with <i>n</i> between 0.7 and 0.8 for small gas turbines [@Mattingly; @Kerrebrock; @WalshFletcher]. The standard atmosphere [@USStdAtm1976] gives ρ and the static pressure <i>p</i>.

::gen alt.lapse | Thrust ratio against altitude for lapse exponents 0.7, 0.8 and 1.0 (model curves, standard atmosphere). | analysis; US Standard Atmosphere 1976

<b>Mach-dash T/D against altitude.</b> At fixed Mach the dynamic pressure is <i>q = ½ γ p M²</i>, so drag scales with the static pressure <i>p</i>, not with ρ:

$$ D = q\,S\,C_D = \tfrac12\gamma\,p\,M^2\,S\,C_D, \qquad \frac{T}{D}\;\propto\;\frac{\sigma^{\,n}}{\delta} $$

where σ = ρ/ρ<sub>0</sub> and δ = p/p<sub>0</sub>. In the troposphere σ<sup>n</sup>/δ rises with height for n below 1, because drag falls faster than thrust. The Rev G source finds the P1000 deck lapse within 3 % of ρ<sup>0.7</sup> and the chain drag equal to the static-pressure ratio within 0.5 %, with a possible Reynolds-number correction of 3 to 6 % to drag (source caveat). The consequence is the central claim of Rev G: the same engine and airframe have much more T/D at 8 km than at 4 km.

::gen alt.pdash | P(T/D >= 1) for the dry P1000-PRO against dash altitude at three Mach numbers (PR #91 dash_alt.json, 400-sample thrust and drag prior). | inv:invention/out/dash_alt.json

::fig inv:invention/figs/fig2_lapse.png | Source figure: P1000 deck lapse against textbook ρ^0.7 and ρ^0.8 (PR #91). | PR #91 invention/figs

<b>Engine-off glide range.</b> With the engine idle or stopped, the energy method for a constant-speed glide gives the range from altitude <i>h</i> down to the relight altitude <i>h<sub>r</sub></i>:

$$ R = \frac{L}{D}\,(h-h_r), \qquad \dot h = -\frac{V}{L/D}, \qquad \left(\frac{L}{D}\right)_{eff} = \frac{L}{D + D_{wm}} $$

where <i>D<sub>wm</sub></i> is the windmilling drag of the stopped rotor [@AndersonPerf; @Raymer]. The source gives clean L/D {{j:inv:invention/out/validate.json#V2_glide.7000.clean.LD|x|1}} at 7 km and a windmill increment that cuts it to {{j:inv:invention/out/validate.json#V2_glide.7000.windmill0.8.LD|x|1}} in its worst case, for glide range to 3,300 ft (1 km) of {{j:inv:invention/out/validate.json#V2_glide.7000.clean.range_km_to_1km|x|0}} km clean and {{j:inv:invention/out/validate.json#V2_glide.7000.windmill0.8.range_km_to_1km|x|0}} km worst case from 7 km, against {{j:inv:invention/out/validate.json#V2_glide.4000.clean.range_km_to_1km|x|0}} km from 4 km. The flown dash-and-return needs roughly 15 to 18 km (source text), so the glide only returns the aircraft from about 6 km and up.

::gen alt.glide | Left: engine-off glide range against start altitude for clean and windmilling rotor (PR #91 validate.json, V2). Right: the straight-line energy relation. | inv:invention/out/validate.json

::fig inv:invention/figs/fig4_glide.png | Source figure: engine-off glide return (PR #91). | PR #91 invention/figs

<b>Relight envelope.</b> A windmilling relight needs combustor pressure and flow high enough to ignite and hold a flame. The only compression source with the rotor stopped is ram pressure, <i>p<sub>t</sub> = p(1+0.2M²)<sup>3.5</sup></i>, scaled by the windmilling compressor pressure ratio, and the lean ignition and blow-out limits tighten as combustor pressure falls [@LefebvreBallal]. The relight envelope is therefore a Mach-altitude window that narrows with height. The review limited it to 6,000 m (see 25.3). No JetCat in-flight restart data was retrieved by any thread.

## 25.3 Rev G altitude concept (PR #91): superseded by Rev G.0 and G.1 (section 11B)

<b>Claims.</b> Flying the M1.1 dash at 8 km instead of 4 km lifts the dry P1000 dash probability from {{j:inv:invention/out/dash_alt.json#P.1.1_4000|pct|0}} (4 km) to {{j:inv:invention/out/dash_alt.json#P.1.1_7000|pct|0}} (7 km) and {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} (8 km), with {{j:inv:invention/out/validate.json#V1_robust.8000_drag+10%|pct|0}} remaining at 8 km with drag +10 % and {{j:inv:invention/out/validate.json#V1_robust.8000_both: thrust-10%, drag+10%|pct|0}} with thrust -10 % and drag +10 % together. Engine-off glide home with relight at about 2 km (policy A) saves about {{j:inv:invention/out/rev_g.json#fuel.save_A|kg|2}} of fuel and shrinks the mission tank from {{j:inv:invention/out/rev_g.json#fuel.alt_only.mean|kg|2}} (8 km dash, engine on) to {{j:inv:invention/out/rev_g.json#fuel.A.mean|kg|2}}; a dead-stick return with no relight (option B) would save {{j:inv:invention/out/rev_g.json#fuel.save_B|kg|2}} and give {{j:inv:invention/out/rev_g.json#fuel.B.mean|kg|2}}. With all levers and policy A the claimed MTOW is P50 {{j:inv:invention/out/rev_g.json#ladder.5.p50|kg|2}}, P80 {{j:inv:invention/out/rev_g.json#ladder.5.p80|kg|2}}, and P(≤25.0 kg) {{j:inv:invention/out/rev_g.json#ladder.5.P25|pct|1}}; option B reaches P50 {{j:inv:invention/out/rev_g.json#ladder.6.p50|kg|2}} and P(≤25.0 kg) {{j:inv:invention/out/rev_g.json#ladder.6.P25|pct|0}}. Policy A needs {{j:inv:invention/out/rev_g.json#need_for_P50_25_A|kg|2}} more for a P50 and {{j:inv:invention/out/rev_g.json#need_for_P80_25_A|kg|2}} for a P80 at 25 kg; option B needs {{j:inv:invention/out/rev_g.json#need_for_P50_25_B|kg|2}} more for a P50. These are the PR #91 file's keys as of its current head; the earlier single 'ladder.8' and 'save_shut' claims of this section no longer exist in that file.

<b>Review result.</b> After the Rev F owner's review (relight envelope limited to 6,000 m, three weight levers removed) the coordinator's figure is about 26.2 kg P50 (hand-typed from the coordinator's brief; the revised run is not in PR #91's files, so this number is unverified here). The source ladder's last policy-A step (ladder.5) is {{j:inv:invention/out/rev_g.json#ladder.5.p50|kg|2}}, consistent in magnitude with the review figure but not that run. Limiting relight to 6 km also lowers the dash altitude benefit: {{j:inv:invention/out/dash_alt.json#P.1.1_6000|pct|0}} at 6 km against {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} at 8 km.

::gen alt.ladder | Rev G MTOW ladder from the F.2 baseline through each lever (PR #91 rev_g.json); the green line is the post-review figure from the coordinator, not a source run. | inv:invention/out/rev_g.json
::fig inv:invention/figs/fig1_pdash.png | Source figure: dash probability against altitude (PR #91). | PR #91 invention/figs
::fig inv:invention/figs/fig6_levers.png | Source figure: lever contributions (PR #91). | PR #91 invention/figs

<b>Dash-engine sizing at altitude.</b> To reach an 80 % dash probability at M1.1 the static thrust needed falls with altitude: 938, 888 and 850 N at 8, 9 and 10 km (hand-typed from the PR #91 handoff; the plot below shows the P50, P80 and P90 requirement). That sets a bare-engine mass limit of {{j:inv:invention/out/engine_spec.json#engine_mass_max_P50|kg|1}} (P50) for a 25.0 kg MTOW.

::gen alt.spec | Static thrust required for T/D = 1 at M1.1 against dash altitude, at P50, P80 and P90 (PR #91 engine_spec.json). | inv:invention/out/engine_spec.json

<b>Rejected by the source with analysis</b> (rule references are to the Boom rules): a dive or zoom-dive dash (rule 3.4), a 10 m slack on the altitude rule (changes Mach by 0.001), fin deletion with thrust-vector control (Munk pole 20 to 26 rad/s), electric-ducted-fan boost, structural batteries, denser fuel, and assisted launch (rules 3.1 and 3.2).

<b>Review and verification items.</b> (1) JetCat in-flight relight is unproven and the manual was not retrieved. (2) The mission-model burn (3.3 to 3.5 kg) against the six-DOF need (5.0 to 5.4 kg) is unreconciled by about 1.3 kg; the baseline uses the six-DOF figure. (3) Lever probabilities and ranges (source Table 6.1) are the author's judgement. (4) The stability floor is tight with a 4.1 kg tank. (5) The mission model ignores M<sub>climb</sub> and q<sub>max</sub>, so the minimum-fuel climb is untested. (6) Control authority and structural loads at 8 km, and the six-DOF runs, were not repeated.

## 25.4 Option B: custom engine and dash uprate (PR #92, draft)

<b>Thermodynamics.</b> A reheat (afterburner) raises the nozzle total temperature <i>T<sub>t7</sub></i> at nearly constant nozzle pressure ratio, so the exhaust velocity rises as the square root of that temperature and the net thrust follows:

$$ F = \dot m_a\left[(1+f)\,V_e - V_0\right], \qquad V_e \propto \sqrt{T_{t7}}, \qquad \frac{F_{ab}}{F_{dry}} \approx \frac{\sqrt{T_{t7,ab}/T_{t7,dry}}\,V_{e,dry}-V_0}{V_{e,dry}-V_0} $$

Because <i>V<sub>0</sub></i> at M1.1 is a large share of <i>V<sub>e</sub></i>, a modest rise in <i>V<sub>e</sub></i> raises net thrust by a larger fraction, which is why reheat helps most in the dash [@Mattingly; @HillPeterson]. The cost is fuel flow (about 3 to 4 times the dry flow per unit thrust gain) and module mass. A rating uprate raises rotor speed and exhaust gas temperature instead: thrust varies with rpm as <i>F ∝ N<sup>k</sup></i>, with <i>k</i> from 2.6 to 3.5 taken from the P550 datasheet slope (source assumption; the P1000 deck slope of 5.5 would double the gain and is not used), so +4 % rpm gives about +11 to +15 %. The rotor stress and turbine life limits are the price.

<b>Claims.</b> A P1000 dash uprate (rpm +4 %, EGT +55 K, own controller) raises the 4 km dash probability from {{j:ceng:customengine/out/results.json#concepts.0.p.1.1_4000|pct|0}} to {{j:ceng:customengine/out/results.json#concepts.2.p.1.1_4000|pct|0}} with no mass change, for a P50 cost of ${{j:ceng:customengine/out/results.json#cost.2 P1000 dash uprate.usd.1|int|0}} and {{j:ceng:customengine/out/results.json#cost.2 P1000 dash uprate.months.1|x|1}} months at 3 x 20 h/week. A lite-core strip saves about 0.5 kg. Only the custom concept A (0.62-scale core, 2000 K dash reheat, 5 % dash rating) closes the mass: nominal {{j:ceng:customengine/out/results.json#concepts.12.mtow|kg|2}} (P50 24.85 kg, hand-typed from the source handoff), P(mass ≤ 25 kg) {{j:ceng:customengine/out/results.json#concepts.12.p_mass25|pct|0}}, dash probability {{j:ceng:customengine/out/results.json#concepts.12.p.1.1_4000|pct|0}} at 4 km. It needs a new 682 N core at 105 N/kg including accessories, with P50 cost ${{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.usd.1|int|0}}, {{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.hours.1|int|0}} h and {{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.months.1|x|0}} months at 3 x 20 h/week. P(finished by 31 December 2030) is {{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.p_by_2030|pct|0}} at 20 h/week each and {{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.p_by_2030_vs_hours.40|pct|0}} at 40 h/week each.

<b>Cost and schedule Monte-Carlo.</b> The cost model is a work-breakdown sum of task hours, material and test costs, with an amateur learning factor and rework growth, sampled with the schedule so cost and finish date are correlated (as in section 19). Months scale inversely with hours per week, which is why the staffing assumption dominates the custom-core finish probability.

::gen alt.compare | MTOW against dash probability at M1.1 and 4 km: COTS survey (grey), custom and modified concepts (blue), Rev F.2 (red diamond). | engine_survey/out/survey.json; PR #92 results.json
::fig ceng:customengine/figs/fig1_map.png | Source figure: concept map (PR #92). | PR #92 customengine/figs
::fig ceng:customengine/figs/fig5_cost.png | Source figure: cost and schedule distributions (PR #92). | PR #92 customengine/figs
::fig ceng:customengine/figs/fig6_td.png | Source figure: T/D of the lead concept (PR #92). | PR #92 customengine/figs

<b>Review and verification items.</b> (1) The reheat realisation factor is 0.85 to 1.12 (model 8 % below the J85 and 25 % below the TJ-90). (2) The core mass exponent 1.10 is from a JetCat fit. (3) The fuel split 1.25/1.69/2.26 of 5.2 kg is an assumption. (4) Water injection is likely banned ("steam injection"). (5) The fuel volume (7.5 L needed against 4.2 L) is unsolved. (6) No vendor or Boom contact was made. (7) The six-DOF takeoff was not rerun with a 0.62 core. (8) The COTS P550 plus ramjet bypass burner result (25.4 to 26.4 kg) depends on an assumed 4.1 kg module at 0.0055 m²; no published M1.1 small-ramjet data exists. (9) Uprate reduces the margin to the rotor and EGT limits and needs a rig measurement before it counts.

## 25.5 Option C: altitude engine survey (PR #74 addendum)

The survey in <code>engine_survey/</code> ranks off-the-shelf candidates by MTOW and by the same 400-sample dash Monte-Carlo as PR #82. Hand-typed from its markdown answer: no engine on the market closes 25 kg (55 lb) with a dash probability above 80 %; the closest dry and light case is 2 x PBS TJ40-G1 at 55.3 lb (25.08 kg) with P(dash) about 1 % at 4 km; the P1000 stays the best dry choice at 62 lb (27.5 kg) and 35 %; engine thrust-to-weight is about 90 to 130 N/kg across makers, and engines at about 150 N/kg including accessories (none exists) would be needed for 24.4 kg. Combined with Rev G's altitude, the Rev G engine-alternatives run (PR #91 engine_alt.json) gives, at the 8 km dash:

| Engine (Rev G run, 8 km, all levers) | Static thrust | MTOW P50 | P(MTOW ≤ 25 kg) |
|---|---|---|---|
| JetCat P1000-PRO (baseline) | {{j:inv:invention/out/engine_alt.json#rows.0.F|N|0}} | {{j:inv:invention/out/engine_alt.json#rows.0.mtow_P50|kg|2}} | {{j:inv:invention/out/engine_alt.json#rows.0.P25|pct|0}} |
| 2 x JetCat P550-PRO-GH | {{j:inv:invention/out/engine_alt.json#rows.4.F|N|0}} | {{j:inv:invention/out/engine_alt.json#rows.4.mtow_P50|kg|2}} | {{j:inv:invention/out/engine_alt.json#rows.4.P25|pct|0}} |
| AMT Nike (single) | {{j:inv:invention/out/engine_alt.json#rows.2.F|N|0}} | {{j:inv:invention/out/engine_alt.json#rows.2.mtow_P50|kg|2}} | {{j:inv:invention/out/engine_alt.json#rows.2.P25|pct|0}} |
| 2 x PBS TJ40-G1 | {{j:inv:invention/out/engine_alt.json#rows.7.F|N|0}} | {{j:inv:invention/out/engine_alt.json#rows.7.mtow_P50|kg|2}} | {{j:inv:invention/out/engine_alt.json#rows.7.P25|pct|0}} |

The two surveys do not conflict but answer different questions: at 4 km no lighter engine keeps the dash, at 8 km lighter engines may (source dash figures for 2 x P550: 78 % at 8 km and 91 % at 9 km; for 2 x TJ40: 41 % and 62 %, hand-typed from the PR #91 handoff). The thrust lapse assumption (n = 0.7) is therefore load-bearing for the whole option.

::fig base:engine_survey/figs/fig_survey.png | Source figure: engine survey, MTOW against dash probability (PR #74 addendum). | engine_survey/figs

<b>Review and verification items.</b> Availability of OEM/defence engines (TJ40, TJ80, Nike) is "quote" only; multi-engine installations widen the fuselage and carry an area-rule drag penalty that the survey includes and the Rev G engine run treats through a drag factor; relight and altitude start on any of them is untested.

## 25.6 Option D: high-altitude links (avionics_f/HIGH_ALT_LINKS.md)

Flying at 8 km makes the slant range to the ground about 20 km. The free-space loss follows the Friis relation [@Friis1946]:

$$ L_{fs} = 20\log_{10}\!\left(\frac{4\pi d f}{c}\right),\qquad M_{link} = P_t + G_t + G_r - L_{fs} - S_{rx} $$

At 20 km, L<sub>fs</sub> is 117.5 dB at 900 MHz and 133.7 dB at 5.8 GHz (computed from the equation), a 16 dB penalty for the higher band. Source claims (hand-typed from the markdown, preliminary): ELRS 900 MHz at 1 W has +30 dB margin; DJI O4 with its stock ground antenna is -3.7 dB and does not close; O4 plus a 14 dBi patch on the tracker is +7 dB before a 5 to 10 dB derate (marginal); a 1.3 GHz analog 2 W link with a 10 dBi ground antenna is about +11 dB. The plan is control and MAVLink on ELRS 900 and video on O4 with an antenna tracker, with an optional 1.3 GHz analog fallback (amateur licence needed in the US). Mass added is about 0.19 kg (0.42 lb) and power about +8 W transmit and 5 W heater. At -43 °C (ISA at 9 km) the P42A cells are weak below -20 °C and the O4 minimum is -10 °C, so the bay needs insulation and a heater and a freezer or dry-ice bench test. There is no generator, so an isolated engine pack is needed for relight (4S 20 Wh against about 2 Wh for the start burst).

The note adds 0.19 kg to any 8 km option. It differs from the earlier avionics finding of -7 dB at 11 km (section 21 open items) mainly in assumed ground-antenna gain; reconcile the two before either is relied on.

## 25.7 Comparison with Rev F.2

Rev G.2 rc8 (25.0) is not a column here: it is the baseline, with bill {{rc5.bill_c01}} incl. C01, P50 {{mass.mc_p50}} and P(≤ 25 kg) {{mass.p_le25}} on policy growth, P(dash) {{rc5.dash.a.mid}} (6 % rating, k 1.0) / {{rc5.dash.b.mid}} (R-lite) at Mach 1.05, 8 km (mid Reynolds loss, before the gear fairing) and a joint of {{rc5.joint.k10.a.mid.pol}} on policy growth; Rev G.1 had {{g1.mass.total}}, {{g1.mass.p_le25}} and {{g1.gj.bill.mid}}. The columns below are the studies and options.

| Quantity | Rev F.2 baseline | A: Rev G (claimed) | B: custom core A | B: P1000 uprate | C: 2 x P550 at 8 km |
|---|---|---|---|---|---|
| MTOW | {{f2.mass.total}} bill | P50 {{j:inv:invention/out/rev_g.json#ladder.5.p50|kg|2}}; about 26.2 kg after review | nominal {{j:ceng:customengine/out/results.json#concepts.12.mtow|kg|2}} | {{j:ceng:customengine/out/results.json#concepts.2.mtow|kg|2}} | P50 {{j:inv:invention/out/engine_alt.json#rows.4.mtow_P50|kg|2}} |
| T/D at M1.1, 4 km | {{f2.td.h4.m1p1}} | n/a (flown at 8 km) | {{j:ceng:customengine/out/results.json#concepts.12.td.1.1_4000.1|x|2}} | not given | n/a |
| Dash probability | {{j:base:engine_survey/out/survey.json#cands.0.p.1.1_4000|pct|0}} at 4 km | {{j:inv:invention/out/dash_alt.json#P.1.1_8000|pct|0}} at 8 km | {{j:ceng:customengine/out/results.json#concepts.12.p.1.1_4000|pct|0}} at 4 km | {{j:ceng:customengine/out/results.json#concepts.2.p.1.1_4000|pct|0}} at 4 km | 78 % at 8 km (hand-typed) |
| Cost (P50) | see section 19 | not costed | ${{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.usd.1|int|0}} | ${{j:ceng:customengine/out/results.json#cost.2 P1000 dash uprate.usd.1|int|0}} | quote only |
| Added time | baseline schedule | not scheduled | {{j:ceng:customengine/out/results.json#cost.A custom core + reheat + rating.months.1|x|0}} months | {{j:ceng:customengine/out/results.json#cost.2 P1000 dash uprate.months.1|x|1}} months | n/a |

The MTOW rows are not directly comparable: Rev G includes all its levers on the P1000, while custom core A has its own mass model. Neither passes the rule at P50 without relying on an unproven item.

## 25.8 Afterburner thread (PR #92) and how Rev G.2 uses it (rc8)

The custom-engine study (25.4) had a second part, <code>customengine/abm/</code>, that designed and verified a P550 reheat module (ABM-1) and its throttled-inlet test rig. Rev G.2 adopts that module (section 6.12, 11B.10); this subsection records the study's own sensitivity picture and the options it did not take. All numbers are hand-typed from <code>REPORT_ABM.md</code> and <code>REPORT_ABM_R2.md</code>.

::fig pf:customengine/abm/figs/figA1_tornado.png | Tornado of the ABM-1 joint probability against the assumed inputs (wake factor, spray size, wall layer factor, rating, burner efficiency). The stability prior dominates. | Source: customengine/abm/figs/figA1_tornado.png (PR #92)

::fig pf:customengine/abm/figs/figA5_sweep.png | Design sweep of 36 module designs over duct diameter, gutter width and liner concept; ABM-1 sits on the knee of the joint probability. | Source: customengine/abm/figs/figA5_sweep.png (PR #92)

::fig pf:customengine/abm/figs/figC1_sequence.png | Reheat light-off and nozzle release sequence (arm logic, fuel stage, igniter, one-shot nozzle release). | Source: customengine/abm/figs/figC1_sequence.png (PR #92)

Options the afterburner thread kept as options and Rev G.2 does not book: the can pilot (rig option), the fuel jacket liner (fallback at 97 mm; channels and coking not designed), the reclosable nozzle (+0.10 to 0.15 kg, only if the six-DOF shows a go-around requirement), and the smaller ABM-1b (110 to 95 mm, 0.57 m, thin envelope margin, efficiency P10 0.60). A stuck-open nozzle gives 0.44 to 0.73 of the closed thrust (closed form). At rc8 the burner priors in the program model are efficiency 0.92, flame holding 0.85 and wall 0.99 (gate A pass about 77 % in the cost run, section 19), and the ABM-1 tail growth (+18.4 mm radius for the 127 mm module) adds a +10 N drag allowance until the drag-cut CFD runs the grown tail (REV_G2_RC7.md, 23:15Z; grown tail CFD still open at rc8). Six-DOF rc8 adds flight-code requirements that touch the burner: light-off at Mach 0.95 with an abort when the 20 s limit expires without Mach 1.02, abort to idle on reheat flameout (8 of 8 land with the rule, 1 of 8 without), and a dead-stick pattern for core loss at the dash, which is not designed (0 of 8 land today; windmill drag ASSUMED). The ABM is an envelope only in the rc8 CAD part set, its petals are unproven, and Gates A and B (section 20) decide whether the candidate is real (sources: REPORT_RC8_SIXDOF.md, PR #134).

::open Rev G concept review (superseded by the Rev G.0 freeze and Rev G.1, 11B): the post-review 26.2 kg P50 (relight limited to 6,000 m, three levers removed) is the coordinator's figure and is not in PR #91's files. Rerun the Rev G model with the 6 km relight limit and publish it before quoting a mass.
::open JetCat altitude relight and windmilling start are unproven; the engine manual and restart procedure were not retrieved. A rig test in a cold, low-pressure chamber or a flown test at 3 to 6 km decides whether any engine-off glide credit survives.
::open Thrust lapse (ρ^0.7) and the chain-drag-equals-static-pressure assumption carry the Rev G dash result. Verify them with the CFD on Rev F geometry at 8 km Reynolds number, and with a pressure-altitude engine rig or the 4 km flights.
::open Mission-model burn 3.3 to 3.5 kg against the six-DOF rc6 Monte-Carlo (60 runs, analysis/sixdof/rc6_mc_fuel.json on l8rgy8): burn P50 / P90 / P99 3.98 / 4.70 / 5.15 kg in all air (3.95 / 4.31 / 4.55 kg excluding moderate turbulence, from REV_G2_RC7.md) is reduced but not closed; the load is {{g2c.tank}} with adequacy prior {{rc7.adeq}}. Rev G's tank saving depends on which is right.
::open Custom core A needs a 682 N core at 105 N/kg including accessories (no such unit exists), 54 months at 3 x 20 h/week and has P(done by 2030) of one in three. Staffing at 40 h/week each is a program decision, not an engineering result.
::open Reheat realisation (0.85 to 1.12), rating exponent k (2.6 to 3.5 against a deck slope of 5.5), water-injection legality and fuel volume (7.5 L against 4.2 L) are unresolved in the custom-engine study; the P1000 uprate needs a rig measurement of rpm, EGT and thrust.
::open Control and structural loads, six-DOF dynamics and flutter at 8 km (dynamic pressure about 30 kPa against 52 kPa at 4 km) were not re-run for Rev G.
::open High-altitude links: the 14 dBi patch, derate and cold-soak margins are unmeasured; the earlier -7 dB at 11 km against BT-10 +10 dB conflict (section 21) remains. Add the 0.19 kg and the isolated engine pack to the mass bill if Rev G is adopted.
::refs
