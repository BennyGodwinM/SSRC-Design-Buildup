# SSRC-1 Rev E: ground vibration test (GVT) and flight flutter clearance plan

STATUS: DRAFT, REV E, 2026-12-18. Pass criteria trace to aeroelastics/REPORT.md requirements R1 to R6.

## 1. Purpose

1. Measure modes that the flutter, divergence and SAS-coupling models assume (fin, wing, canard, elevon, fuselage).
2. Verify installed stiffness against R1 to R4 before any taxi or flight.
3. Update the Ritz model with measured frequencies, mode shapes and damping and re-run `python3 aeroelastics/ae_run.py`; require V_f at least 1.15 x V_D (R6).
4. Measure free-play of every moving surface.

## 2. Test article and boundary conditions

- Complete flight-weight airframe, engine installed (dummy or inert), fuel replaced by water ballast at the 60 % fuel mass and the 15 % fuel mass (two runs), batteries and avionics installed, control servos powered and holding mid position (servo-on) and unpowered (servo-off).
- Free-free: airframe hung on soft bungees or an air-bag support so rigid-body frequencies are below 2 Hz (at most 1/5 of the lowest flexible mode, 64 Hz expected for the fuselage). Two suspension points near the nodes of fuselage mode 1 (about 0.35 L and 0.80 L, to be updated from the first run).
- Separate clamped-root tests of loose parts before assembly (fin, canard panel, wing panel with elevon) to compare with the Ritz and CalculiX predictions in Table 9.1 and to give a baseline against installed stiffness.

## 3. Instrumentation

| Item | Count | Locations |
|---|---|---|
| Triaxial accelerometers, 1 to 10 g, mass at most 2 g each | 24 | fin: 6 (root, mid, tip along 3 chord stations); wing panel: 6 per side minimum on a 3 x 2 grid; canard: 2 per side; elevon: 2 per side; fuselage: 6 stations including gyro bay and canard station |
| Impact hammer with soft and hard tips | 1 | roving, 20 to 600 Hz |
| Electrodynamic shaker, 10 lbf, stinger with load cell | 1 to 2 | fuselage tail station and wing tip (multi-point random) |
| Laser vibrometer (optional) | 1 | fin and canard surface scans |
| Dial indicator or LVDT, 0.001 in resolution | 4 | free-play on canard hinge, elevon hinge, rudder if fitted |
| Data system | 32 channels, at least 5 kHz per channel | |

Accelerometer mass must stay below 2 % of the local modal mass (fin modal mass about 0.2 kg).

## 4. Test sequence

1. **Mass and CG** weigh the airframe at each fuel state; record to the 0.01 lb.
2. **Hammer survey** (impact, 5 averages per point) of fin, wing, canard, elevon and fuselage to locate modes between 20 and 800 Hz and choose shaker locations.
3. **Fin installation stiffness (R1).** Excite fin tip laterally, measure f1. Accept f1 at least 67 Hz (installed ratio 0.90 of 74.1 Hz). If f1 is between 63 and 67 Hz, stop and stiffen the fin root joint before further testing. Measure also the fin mode 2 (predicted 283 Hz clamped) and the root rotation by comparing accelerations 2 in apart at the root.
4. **Random multi-point shaker, 10 to 600 Hz,** two force levels (0.5 and 2 lbf rms) to check linearity; derive frequency, damping and mode shapes with a MIMO modal fit (PolyMAX or ERA).
5. **Stepped-sine** on the first four modes at five force levels to check amplitude dependence (free-play signature: frequency rises with amplitude).
6. **Canard and elevon hinge (R2, R4).** With servo powered and holding, apply a hand-held 0 to 4 lbf-ft torque cycle at the surface tip using a calibrated torque arm, record angle: hinge stiffness (target at least 37 lbf-ft/rad for the canard and 150 lbf-ft/rad for the elevon) and free-play (target at most 0.1 deg at the canard, 0.2 deg at the elevon). Repeat with the servo unpowered to measure linkage-only stiffness.
7. **Fuselage mode 1 (R3).** Measure f1 and the mode slope at the gyro bay versus displacement at the canard station: sign and magnitude of phi'(x_gyro) phi(x_canard), the product used in the SAS loop model (Fig 9.5). Accept f1 at least 60 Hz; otherwise implement a gyro notch or low-pass.
8. **Servo-on structural coupling test.** With the flight controller running the SAS at flight gains, tap the fuselage and watch for sustained oscillation. Inject a 20 to 120 Hz swept sine into the gyro summing point and measure loop response to confirm at least 6 dB gain margin at every mode in the band (ground "structural coupling test", MIL-F-9490D).
9. Repeat steps 3, 4 and 7 at 15 % fuel and after any structural repair.

## 5. Acceptance criteria

| Quantity | Predicted (Rev E model) | Accept | Action if outside |
|---|---|---|---|
| Fin f1 | 74 Hz clamped | at least 67 Hz installed | stiffen root; re-run flutter at measured value |
| Fin f2 | 283 Hz | within 10 % of prediction | update model, re-run |
| Wing panel f1 (exposed, clamped) | 377 Hz | at least 250 Hz installed (MR4 note) | re-run; wing attachment study |
| Canard pitch mode | 25 Hz at 5 N-m/rad to 137 Hz at 150 N-m/rad | at least 78 Hz (hinge 50 N-m/rad) | stiffen linkage |
| Elevon hinge mode | 322 Hz at 200 N-m/rad | at least 200 Hz | stiffen linkage, add mass balance |
| Fuselage f1 | 64 to 111 Hz | at least 60 Hz | gyro notch, re-run SAS loop |
| Damping, modes 1 to 4 | 1 % assumed | at least 0.5 % | re-run with measured damping |
| Free-play | none assumed | canard at most 0.1 deg, elevon at most 0.2 deg | re-shim, preload |
| SAS structural loop gain | at most -10 dB at fuselage f1 | at most -6 dB all modes below 200 Hz | notch, lower gains |

Any measured frequency more than 10 % below prediction, or any new mode under 60 Hz in a lifting surface, triggers a model update and a re-run of the flutter and divergence cases before continuing.

## 6. Flutter model correlation

Update `aeroelastics/ae_cases.py` surface properties by scaling E_scale per surface so the model first-mode frequency equals the measured value, rerun `ae_run.py`, and compare the new V_f/V_D margins with Table 9.2. Record the measured mode shapes and damping in `analysis/aeroelastics/gvt_*.json` (to be created by the GVT team).

## 7. Flight flutter envelope expansion (after ground clearance)

1. Build-up in steps of Mach 0.05 up to Mach 0.9 at 10,000 ft, then 0.02 steps from 0.9 to 1.1, with dwell of 10 s at each point.
2. At each point inject a short canard doublet (0.5 deg, 40 ms) and a swept sine (10 to 120 Hz, 0.3 deg) from the SAS, log fin, wing and fuselage accelerometers at 2 kHz plus the telemetry downlink at 100 Hz.
3. Track fin f1 and its damping ratio by the half-power or ERA fit; plot damping and frequency versus Mach and versus dynamic pressure. Extrapolate with the flutter margin of Zimmerman and Weissenburger (1964). **Stop and abort the dash** if fin mode damping falls below 0.8 % or the extrapolated V_f drops below 1.15 x the next target speed, or if any lifting-surface frequency falls more than 10 % from the Mach 0.5 value.
4. Fly the dash profile at 10,000 ft first (q at Mach 1.1 is 59 kPa) before any low-altitude high-q run.
5. Between flights inspect fin root bond lines, canard and elevon hinge free-play and re-measure fin f1 by tap test (at least 67 Hz).

## 8. Safety

Engine not running during GVT. Shaker current limit set so tip acceleration stays below 5 g. Airframe supported against bungee failure; operators clear of the engine plane.

## 9. Sources

- MIL-A-8870C and MIL-F-9490D (structural coupling and flutter clearance).
- Zimmerman, N. H. and Weissenburger, J. T., "Prediction of Flutter Onset Speed Based on Flight Testing at Subcritical Speeds," J. Aircraft 1(4), 1964.
- Ewins, D. J., Modal Testing: Theory, Practice and Application, 2nd ed., Research Studies Press, 2000.
- Aeroelastics analysis: aeroelastics/REPORT.md.
