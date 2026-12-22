# 30 · Gate A: burner test procedure · DRAFT
Purpose: decide go/no-go for the burner before flight hardware. Measures efficiency, cold loss, stability, wall temperature, exit profile, and the nozzle discharge coefficient (unchoked only).
## Stages
| Stage | Setup | Runs | Pass |
|---|---|---|---|
| 0 | cold-flow blower, diffuser, plate | 2 weeks | recovery >= 0.9 ideal, no separation, plate uniformity within 3 % |
| 1 | hot static, plate removed (about 2x flight burner pressure, thermal worst case) | 6-10 | sequencing, nozzle release 10/10, liner skin <= 1300 K at 15 s, no leaks |
| 2 | throttled 0.64 bar (and 0.55 bar), 6 % rating off first | 40-60 | below |
| 3 | duty | 20 reheat runs of 15 s | no gutter or liner damage |
## Stage 2 run matrix
Fuel split reheat/core set by phi_total 0.4, 0.55, 0.65, 0.79, 0.90 (each in 3 steps of 5 s, increasing, then decreasing to find hysteresis). Each point twice, at inlet Tt5 as the engine gives it. **Staging test:** every point with staging on and off; the result decides whether staging (+0.10 kg) is kept (keep unless the flame holds to phi 0.79 with margin at the 26 mm gutter alone and the lean-blow-out phi is below 0.70 without staging). **Late outer fuelling test:** outer-layer manifold off for 10 s then on for 5 s, log wall TCs (this is the 2100 K fallback; run it only after the 2000 K points).
## Data reduction
Efficiency: eta = (m_n cp7 Tt7 - m_g cp5 Tt5)/(m_f LHV) with Tt7 as the area-weighted mean of the 3-point type B rake (radiation-corrected, +-40 K) and cp from the Cantera table in `chemA.json`; second method from thrust and pt7 (momentum balance). Both must agree within 0.05 or the run is repeated. Cold loss: (pt5 - pt7)/pt5 with fuel off. Nozzle discharge coefficient: m / (A8 pt7 flow function) at the unchoked NPR; record the scatter, treat Cv at flight NPR as unproven. Screech: RMS of the 100 kHz pressure as % of pt7. Wall: peak of each TC; compare with the model (1163 K nominal, 1292 K hot for 0.5 mm, 15 s).
## Criteria
| Quantity | Go | Amber | No-go |
|---|---|---|---|
| Efficiency (mean of the two methods) | >= 0.72 | 0.64-0.72 (repeat, review measurement) | < 0.64 |
| Blow-out | none above phi 0.79 | blow-out between 0.7 and 0.79 | blow-out below 0.7 |
| Light-off | 20 of 20 | 18-19 of 20 | < 18 |
| Screech | < 3 % of pt7 | 3-5 % | > 5 % |
| pt7/pt5 | >= 0.87 | 0.83-0.87 | < 0.83 |
| Liner skin peak at 15 s | <= 1300 K | 1300-1400 K | > 1400 K or any burn-through |
| Wet/dry thrust at the throttled state | >= 1.12 | 1.05-1.12 | < 1.05 |
| Outer layer (wall-side gas rise / bulk) | <= 0.8 | 0.8-0.9 | > 0.9 |
After an amber: one redesign loop (gutter width, bar position, spray angle) and repeat only the failed rows. After any no-go: stop and report to the design owner.
## Records
Run sheet with date, engine hours, inlet state, plate, fuel flow, result per criterion; raw 1 kHz logs; photos of liner and gutter after every 5 runs; weight of module before and after the campaign.
## Unproven
All criteria thresholds except 0.72 are my choices; the stability model uses a log-uniform wake factor prior (0.2-3.6) that these runs replace with a measurement; the engine's own pt5 response to the module back pressure is assumed small.
