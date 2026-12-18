# Propulsion workstream sources

All [S#] tags in propulsion/ and docs/thrust_rig_test_plan.md refer to this list. UNVERIFIED = not read from a primary source in this workstream.

- **S1** JetCat P1000-PRO Datasheet V1.2 (07/2025): thrust 45-1,100 N, SFC 0.136 kg/N/h, EGT 480-750 C, mass flow 1.8 kg/s, fuel 550-3,200 mL/min, ~11,000 g, 234 mm, 10-35 V DC, integrated ECU/pumps/starter-generator; variants incl. P1000-PRO-GH-I3 (internal/ducted install).  
  https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf
- **S2** JetCat P1000-PRO Basic Technical Information (2023-01-02): operating envelope (start 0-6,000 m and 0-150 m/s; operation 0-10,000 m, 0-0.9 M; +20 g axial, +/-8 g lateral), EGT limits (900 C 3 s start, 750 C normal), start energy 400 mAh / 25 A / 220 W for 30 s, running 24-85 W, generator 500 W (1,600 W GH), bleed 2.7 bar, 0.4 bar tank relief, oil pump 30 mL/h, spool 5 s idle-max, 50 h inspection.  
  https://hepf.com/mediafiles/downloads/JetCat/P1000-BasicTechn-Information-2023-01-02.pdf
- **S3** JetCat PRO Engines 2024 table (P1000-PRO: 1,100 N, 11,350 g, 444 mm, 61,500 rpm, EGT 480-720 C, PR 4.0, 1.8 kg/s, 2,900 mL/min; GH 505 mm, 11,570 g).  
  https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf
- **S4** Liljewall, AIAA paper on JetCat P140-RX: measured static thrust 136-139 N vs 142 N rated (rated values can read a few percent high).  
  https://www.slideshare.net/DavidLiljewall/aiaa-paper-52609657
- **S5** AMT Netherlands engines, Processes 13(10) 3200 (MDPI): sea-level ISA data; authors warn against extrapolating to altitude.  
  https://www.mdpi.com/2227-9717/13/10/3200
- **S6** MIL-E-5008B inlet recovery fit eta = 1 - 0.075 (M-1)^1.35 (M>1): UNVERIFIED primary; from project research notes.  
  docs/research/notes/propulsion_and_inlets.md
- **S7** NASA NTRS 20110014468 (supersonic inlet recovery benchmarks) and NTRS 19680007559 (transonic inlet additive drag vs recovery).  
  https://ntrs.nasa.gov/citations/20110014468 ; https://ntrs.nasa.gov/citations/19680007559
- **S8** Repo: params/ssrc1_revE.json (install_loss 0.935), analysis/revE_perf.json (Rev E CFD-corrected drag), src/ssrc/engine.py (original cycle model), docs/HANDOFF.md.  
  this repository
- **S9** General textbook practice (Mattingly, Elements of Propulsion; Walsh and Fletcher, Gas Turbine Performance) for theta/delta correction, thrust-stand momentum balancing, installation-loss categories: NOT fetched here, UNVERIFIED.  
  textbooks
