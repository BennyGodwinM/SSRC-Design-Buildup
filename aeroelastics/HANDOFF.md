# Aeroelastics handoff (2026-12-18, thread "Clear Rev E flutter and aeroelastics", branch claude/project-thread-z2etny, stacked on PR #12 branch)

Done: Ritz plate-mode model validated vs CalculiX; fin/wing/canard/elevon flutter, divergence, reversal; canard hinge statics; fuselage beam + SAS loop; fin Monte-Carlo (N=150); REPORT.md, flutter_chapter.html, GVT_PLAN.md, chapter.json (id "flutter"). Run recipe in README.md (about 65 s).

Findings (details REPORT.md): fin governs; needs installed f1 >= 67 Hz (0.90 x 74 Hz); wing has no issue; canard has no flutter but pivot at 30 % chord needs 35 N-m at 10 deg, recommend 55 % (x = 0.73 m); fuselage f1 >= 60 Hz or gyro notch; recommended placard M1.3 above 10,000 ft and q <= 85 kPa below.

Caveats a successor must know:
- Quasi-steady models only; the line-load downwash must sit at the load point (a 3/4-chord offset without apparent-mass terms gave spurious negative damping and was removed). Piston with kappa cap is not valid below about M1.05; subsonic elevon flutter points from it are NOT findings.
- The 0.75 transonic knock-down and 1 % damping are assumptions. Fuselage EI (t_eff) and elevon geometry (25 % chord, 30 to 95 % span) are assumptions.
- Fin attachment is an idealised root spring; the fin first-mode ratio is the control variable (cliff between 0.875 and 0.85).
- Do not edit other threads' files. Rev E integration owns params; if canard pivot or fin area changes, rerun `ae_run.py` (geometry comes through ssrc.reve.load_E).
Next: DLM/CFD-coupled check, wing cut-out FEA, GVT, feed R2 (pivot) and R5 (placard) back to the integration thread.
