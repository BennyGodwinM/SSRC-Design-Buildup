# Rev G.2 final prep (2026-12-22 11:00Z): mass items booked; aero chain, drag basis and engine law still to come
Run `SSRC_REV=G2F` (params/revG2F_spec.json -> params/ssrc1_revG2F.json; mass-only: the aero/performance chain has not been rerun). Changes vs rc1 (47aba85): item 8 booked (new spec key `mass_length_m` 2.5: fuselage rows scale with the 2.5 m body, the 0.07 m tail is carried only by the structure thread's +0.015 kg; -0.05 kg), gear O1 (G14, -0.10 kg, gear plus chute 1.85 kg).
**Bill 23.92 kg (52.7 lb); margin after policy growth -0.15 kg vs 24.9.** Side by side (basis F, `revG2/growth_audit.py`, `revG2/out/growth_audit.json`):
| Basis | Growth kg | Row sd kg | P50 kg | P(<=25 kg) |
|---|---:|---:|---:|---:|
| Old policy table (status 2/5/10/15 %) | 1.68 | 0.68 | 24.95 | 52 % |
| Audited (module 10 %/10 %, fuel a load, catalogue gear 3 %, avionics parts 5 %, custom structure unchanged, engine unweighed) | 1.09 | 0.36 | 24.35 | 78 % |
Audited growth follows the coordinator's acceptance (10:22Z): no growth on the fuel load (tank sized at the six-DOF P90), reduced growth on catalogue gear and avionics parts with published masses, 10 % kept on the unbuilt module and all custom structure.
Still to do for G.2 final: fitted-skin CFD drag and the interference/area-rule recovery, deck-law rating (6 %) and R-lite in `engine.py`, rerun of the chain, dash and joint tables on the new engine and drag basis, tank policy (4.8-5.0 kg), items 1-7 of MASS_LIST_G2.md as their threads report, name fields (G2F params read "Rev G2F").

## 11:05Z: avionics firm set booked (avionics_f/G2_AVIONICS_FIRM.md)
G15: -0.056 kg net (X10 elevon and chute-door servos -0.106, harness -0.010, controller +0.060 for the 8 % rating, staged valves and accelerometer). Gated values, not booked: -0.26 kg net after bench tests (single X10 per canard panel, return-only pack B, shared buck), -0.36 kg with all gates; these replace the 0.19-0.32 kg range of item 5 in MASS_LIST_G2.md (book -0.056 now, gated -0.26 with evidence: bench torque and cell tests, range tests). Bill after G15 shown in the run: see below.
