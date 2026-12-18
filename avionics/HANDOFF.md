# Avionics, servos and power: handoff
Run order: `python3 avionics/src/analysis.py; python3 avionics/src/figs.py; python3 avionics/src/build_outputs.py` (needs numpy scipy matplotlib openpyxl; imports `ssrc` from src/ and params/ssrc1_revE.json).
Outputs: `avionics_chapter.html` (report), `SSRC1_RevE_Avionics_Workbook.xlsx` (BOM with formulas, hinge cases, power, link, latency), `chapter.json` (deliver pipeline), `out/` figures and `avionics.json`.
Key results: canard pivot 0.35 MAC; actuators DA26 (canard), ServoMax20HD x2 (elevons), ServoMax25AD (rudder); net +0.200 kg (canard angle sensor 0.005; anti-backlash spring is an option, +0.020) (aero-balanced elevons arm 0.3, ServoMax20HD, 0.088 kg lead; rudder = fin thread two 83 g servos 3:1 horn + 12 V DC-DC); margin left 0.102 kg; 7S1P P28A x2; avg 32 W, peak 127 W.
Needs from others: SAS thread (q-scheduled deflection limits, rudder authority need); structures (canard shaft, thermal in aft bay); Rev E thread (mass/CG +0.181 kg); CFD (probe placement, hinge moments).
Most prices and small-part masses are ASSUMED (flagged in BOM).
