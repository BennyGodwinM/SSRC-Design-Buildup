"""Chapter registry: one entry per component/workstream. Each workstream publishes <its subfolder>/chapter.json
(schema in deliver/README.md); ingest.py copies it to deliver/chapters/<id>/ and build.py merges it here."""
CHAPTERS = [
 # id, number, title, scope (what a finished chapter must contain)
 ("summary",     "0",  "Executive summary and configuration", "Rev E key numbers, decisions, open risks, one-page three-view."),
 ("requirements","1",  "Requirements and compliance", "Boom prize rules, 24.9 kg cap, M1.1 at 4-5 km, compliance matrix."),
 ("config",      "2",  "Configuration and parametric source", "params/ssrc1_revE.json, geometry, CAD/OpenVSP/FreeCAD parametric chain."),
 ("aero",        "3",  "Aerodynamics model", "Fast parametric aero, drag buildup, lift/moment slopes, AeroBuildup cross-check."),
 ("sc",          "4",  "Stability and control", "Static margin, trim, control power, dynamic modes, SM vs Mach/CG."),
 ("sas",         "5",  "Flight control, SAS and servos", "Loop design, servo bandwidth, gust response, failure cases."),
 ("propulsion",  "6",  "Propulsion and inlet", "Engine cycle, installed thrust, inlet/duct, EGT, thrust rig."),
 ("cfd",         "7",  "CFD", "OpenFOAM and DUST cases, meshes, convergence, force tables."),
 ("structures",  "8",  "Structures and FEA", "Wing, canard, fin, fuselage, engine mount FEA, margins of safety."),
 ("flutter",     "9",  "Aeroelasticity and flutter", "Flutter screens, mode shapes, GVT plan."),
 ("mass",        "10", "Mass, CG and inertia", "Component mass roll-up against the 24.9 kg cap, CG envelope."),
 ("performance", "11", "Performance and mission", "T/D vs Mach/altitude, dash profile, fuel, Monte-Carlo pass probability."),
 ("systems",     "12", "Systems and avionics", "Fuel, electrical, air data, telemetry, recovery."),
 ("manufacturing","13","Manufacturing and BOM", "Build methods (print/composite/CNC), BOM, cost, schedule."),
 ("test",        "14", "Test and flight operations", "Thrust rig, GVT, ground and flight test cards, range and FAA path."),
 ("risks",       "15", "Risk register and open issues", "Ranked risks, owners, mitigations."),
]
