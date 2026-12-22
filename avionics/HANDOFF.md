# Avionics, servos and power: handoff
Run order: `python3 avionics/src/analysis.py; python3 avionics/src/figs.py; python3 avionics/src/build_outputs.py` (needs numpy scipy matplotlib openpyxl; imports `ssrc` from src/ and params/ssrc1_revE.json).
Outputs: `avionics_chapter.html` (report), `SSRC1_RevE_Avionics_Workbook.xlsx` (BOM with formulas, hinge cases, power, link, latency), `chapter.json` (deliver pipeline), `out/` figures and `avionics.json`.
Key results: canard pivot 0.35 MAC; actuators DA26 (canard), ServoMax20HD x2 (elevons), ServoMax25AD (rudder); net +0.200 kg (canard angle sensor 0.005; anti-backlash spring is an option, +0.020) (aero-balanced elevons arm 0.3, ServoMax20HD, 0.088 kg lead; rudder = fin thread two 83 g servos 3:1 horn + 12 V DC-DC); margin left 0.102 kg; 7S1P P28A x2; avg 32 W, peak 127 W.
Needs from others: SAS thread (q-scheduled deflection limits, rudder authority need); structures (canard shaft, thermal in aft bay); Rev E thread (mass/CG +0.181 kg); CFD (probe placement, hinge moments).
Most prices and small-part masses are ASSUMED (flagged in BOM).

## Roll authority follow-up (2026-12-18)
`avionics/src/roll_option.py` sizes elevons for +/-5 deg at 85.8 kPa. DA 30 per elevon would be +0.97 kg (infeasible). Recommended: arm 0.10 c balanced hinge (pivoting outboard panel) + DA 26 each: +/-5 deg up to ~74 kPa, +/-4.3 deg at 85.8 kPa, +0.228 kg (net +0.428 kg, margin -0.126 kg; offset by canard SM20HD swap -0.114 and 2nd GNSS -0.058). Needs deflected-elevon CFD and structural feasibility on a 4 % wing.

## Four-panel elevons (2026-12-18, wing PR #43)
`avionics/src/panels.py`: hinge moment split inboard 85 % / outboard 15 % (chord^2 integral), not half and half. Recommended DA 26 inboard + DA 15-N-12 outboard: 0.600 kg for 4 (vs 1.080 for 4 x DA 26); lightest 4 x BLS-HV70KG 0.332 kg (backlash unverified). Lead balance assumed in wing mass. 12 V converter needs re-rating.

## SAS failure management (2026-12-18, SAS PR #38 E.4)
Cube triple IMU covers single-chip faults, not common-mode. Added 2 CAN-fed independent MEMS IMUs on air-data nodes (+0.006 kg) for gyro vote/common-mode/roll-bias monitor. Thresholds ASSUMED; HIL fault injection needed. 10 Hz servo bandwidth does not change torque-driven servo picks; it makes the 4 x HV70 hobby option (0.332 kg) credible pending bench test.

## Rev E.5 (2026-12-18 17:10Z)
Rudder dropped (servos 0.166 kg + 12 V DC-DC removed). Baseline: canard DA 26, 4 elevon panels (2 x DA 26 inboard, 2 x DA 15-N-12 outboard, one servo each), 12 V converter 0.015 kg for outboard pair. Pitch servo bandwidth >= 60 rad/s (target 150). Net +0.323 kg vs Rev E allocation (margin -0.021 kg incl. 0.088 kg lead); recovery options: lead shrink for 75 % balanced panels, canard SM20HD (-0.114), 2nd GNSS (-0.058).
