# 40 · Gate B: rating (6 % and 8 %) on the sacrificial engine · DRAFT
Published: P550 datasheet, 26,000-83,000 rpm, EGT probe limit 750 C, Ø175 x 419 mm, 4.9 kg. **Not published:** wheel materials, burst speed, overspeed margin. Crude screen (centrifugal stress only): burst-speed margin at 6 % rating Ti 1.26, Al 1.10, hot Inconel turbine wheel 1.06; at 8 % 1.23, 1.08, 1.04. Rating rpm: 88,000 (6 %), 89,600 (8 %). Benchmark only: 14 CFR 33.27 asks certified engines to withstand 120 % of maximum permissible rpm (not read here; hobby engines are not certified).
## Hardware
Own engine controller (see 50) with an independent hardware overspeed trip set at 109 % of 83,000 rpm (90,500) cutting fuel, two accelerometers on the case, EGT probe plus a bare TC at the turbine exit, remote fuel valve, containment ring (10 mm A36, 300 mm ID, 60 mm wide, over the compressor plane, 25 mm gap, 6 mm backup), coupon test of the ring (25 g slug at 250 m/s) before first use. Two engines: one stand engine, one sacrificial.
## Sequence
1. **Baseline** on stock ECU: 30 s holds at 70, 85, 100 % rpm, log thrust-vs-rpm slope, EGT, vibration. Slope gives the real k (deck 2.6-3.5).
2. **Wheel identification** without disassembly beyond the inlet: magnet and spark test on the exposed wheel, density from a scrap wheel of the same type if obtainable. Record the result; it does not replace the proof.
3. **Steps** with the own controller: +2, +4, +6 % above 83,000 rpm, 15 s each, 60 s cool between. Accept a step if vibration at 1x is < 1.5 x baseline, EGT probe < 750 C, rpm overshoot < 1 %, no rub tone, thrust inside the deck band. Any failure stops the sequence at the previous step.
4. **8 % dash hold:** 10 s at 89,600 rpm, twice, with a 5 min cool between; inspect blade-tip clearance and growth by feeler or borescope after each, and after 3 hot cycles.
5. **Proof (second engine only):** 5 s at +11 % (92,100 rpm) behind containment, personnel 10 m away behind a wall. The screen puts the hot wheel's burst speed near 92,900 rpm, so this is 0.99 of it: pass means the screen is conservative, burst means it was right. Do not fly an engine that has seen the proof.
## Seconds needed
Dash needs 5 s of Mach > 1.0; with 1.5 s ramps each side and 1 s margin the rating is held about 8-10 s per dash, inside the 12 s reheat window; about 100 s over ten flights. Retire an engine after 150 s above 83,000 rpm (suggested limit; creep and low-cycle fatigue not computed).
## Pass for flight at 8 %
Steps 1-4 clean and the proof passed. Otherwise fly at 6 % (R-lite gain falls from +24 N to about +8 N, Cv only). If even 6 % fails step 3, fly 4 % and tell the owner the dash chance drops by roughly 30 points.
## Containment energy
Rotor energy 2.1 kJ at 83,000 rpm (assumed wheel mass 0.07 kg, radius 40 mm) rises 17 % to 2.45 kJ at 89,600 rpm; ring thickness grows about 8 %.
## Unproven
Wheel material and burst margin; the +85 K EGT rise per 6 % (predecessor's figure); whether the stock ECU can be re-parameterised instead of replaced.
