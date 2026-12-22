# P550 and P1000 engine decks for the six-DOF thread (customengine, PR #92)

All values include the installation loss 0.935 already in the deck (mission/mission_model_hi.py tables). Units SI; US customary in the reports. Grid: Mach 0-1.2, altitude 0-10,000 m in 1,000 m steps; interpolate linearly. ISA atmosphere.

- `p550_thrust_fuel.csv`: P550 = 0.5 x calibrated P1000 deck (static 550 N). `F_dry_N`, `mf_dry_kg_s` is the full-rpm deck with no Reynolds-index loss; `F_dry_fullRe_N` applies the full loss (`re_factor_full`, from the PR #82 deck up to 8 km and an assumed exponent 0.40 beyond; the study sampled the loss uniformly between none and full, so use the mean of the two columns for a central case). `F_rate4_N`/`F_rate6_N` and fuel: rpm rating +4 %/+6 % (thrust x(1+n)^3.0, fuel x(1+n)^3.2, exponents ASSUMED; thrust gain k is 2.6-3.5 in the study). `F_rh2000_rate0_N`/`rate6_N`: reheat at 2000 K, ratio from the PR #82 reheat model (x1.51-1.60 at M1.1; study uncertainty +/-15 %), `mf_total_rh2000_*`: core plus reheat fuel (combustion efficiency 0.8). Reheat is meant to be lit from M0.80; values at lower Mach are shown for completeness.
- `p1000_thrust_fuel.csv`: P1000 deck at altitude, with the same Reynolds column and the 4 % uprate.
- `idle_windmill.csv`: net idle thrust (negative: ram drag) and idle fuel flow from the mission model idle rules (P550 = 0.5 x P1000, 3.65 g/s at sea level, ASSUMED); `D_windmill_N` = 0.3 q A_inlet (windmill drag coefficient 0.3 ASSUMED, unverified).
- `p550_mass_cg.json`: installed masses and axial offsets from the engine front face (ASSUMED lengths; the absolute station must come from CAD).
- `p550_transients.json`: reheat light-off, rating spool-up, relight.

Mission fuel notes for the P550 route (study, not flown here): climb to 9 km 62-68 s, 1.1-1.2 kg (energy-height with these decks, 21 kg); dash 30 s x 21 g/s = 0.63 kg; return with engine at idle about 230 s x 3.65 g/s = 0.84 kg; the study tank is 5.0 kg for a 45 s reheat budget (4.5 kg at 20 s) including reserve, pattern and landing. The six-DOF simulation should confirm with a real climb and return.
