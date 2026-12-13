# US regulatory and range-safety path for a 25 kg (55 lb) supersonic turbojet RC aircraft (as of 2026-12-11)

Not legal advice. Confidence flags: [H] primary source read directly, [M] secondary or partial read, [L] inference or unverified. Several fetches returned "stored copy" summaries from a small model, so verbatim eCFR text should be re-checked before filing anything.

Research-process note: roughly 20 tool calls. Several questions were not fully answered (see Gaps in each section).

## 1. FAA 49 U.S.C. 44809 recreational exception, CBO (AMA) rules, AMA turbine program

### Takeaway
At 25 kg (55.1 lb) the aircraft sits just above the 55 lb line. Above it, 44809 allows flight only if it meets CBO standards approved by the FAA Administrator and only from an FAA-approved fixed site. AMA's Large Model Airplane and turbine programs are the existing mechanism, and the airframe must be built under the weight limit if the team wants to avoid that tier. Nothing found sets an explicit AMA speed cap for jets, but the AMA turbine document gives practical speed bands and pilot-experience requirements well below Mach 1.

### Cited Findings
- 44809(a) recreational conditions: strictly recreational; follows a CBO's safety guidelines; visual line of sight (or a co-located visual observer); yields to manned aircraft; authorization for Class B/C/D/surface E; Class G ceiling 400 ft AGL; aeronautical knowledge test; registration. [H/M] — [49 USC 44809 (Cornell LII)](https://www.law.cornell.edu/uscode/text/49/44809)
- 44809(c): aircraft weighing 55 lb or more (including attachments) may be flown only if they meet CBO standards approved by the Administrator, and only from an approved fixed site; fixed sites in Class G allow up to 400 ft AGL, and above that needs prior FAA authorization. [M] — [49 USC 44809](https://www.law.cornell.edu/uscode/text/49/44809)
- "Strictly recreational" matters: a prize attempt with sponsorship or commercial or R&D purpose may fall outside the exception. This is my inference; I found no FAA ruling on prize flights. [L]
- AMA Safety Code: models over 55 lb including fuel may be flown only if certified under AMA's Large Model Airplane Program; turbine models may fly only under AMA's Gas Turbine Program; the model must be capable of sustained flight within VLOS without visual enhancement. [M] — [AMA 105 Safety Code](https://www.modelaircraft.org/sites/default/files/105.pdf)
- AMA 520-A (turbine / large model program), per the fetched summary: LMA-1 and LTMA-1 cover 55 to 77 lb 2 oz; LTMA-1 max speed 200 mph; LTMA-2 (77 to 100 lb) max 170 mph; LMA-2 level-flight speed not above 120 mph. [M] — [AMA 520-A](https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf)
- 520-A thrust limits: LTMA-1 max installed static thrust is the ready-to-fly weight plus 5 lb, or 75 lb, whichever is less. Note the 25 kg airframe at about 55 lb would be limited to roughly 60 lb static thrust, which constrains a supersonic design. [M for the rule, L for the application] — [AMA 520-A](https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf)
- 520-A other requirements: owner must have a turbine waiver or affidavit on file (Form 4); failsafe that retards throttle on signal loss; transmitter-operable engine shut-off in addition to throttle kill; dual battery systems; max wing loading 100 oz/sq ft for turbine models; 100 ft minimum spectator distance during permit test flights; pilot needs at least 50 turbine flights (LTMA-1) or 100 flights (LTMA-2) in models of 25 lb dry weight or more; inspector cannot be builder, pilot or owner. [M] — [AMA 520-A](https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf)
- AMA turbine waiver holder listing and program pages exist at the AMA site. [M] — [Turbine Waiver Holders](https://www.modelaircraft.org/turbine-waiver-holders)

### Inferences
- A Mach 1 vehicle (about 340 m/s, 760 mph near sea level, lower in cold air) exceeds every AMA speed band found (120 to 200 mph) by a factor of 4 or more. It would need a special AMA waiver or sanctioned-event permit; I found no evidence AMA has ever granted this. [L]
- With 25 kg takeoff weight, treat the aircraft as 55 lb class; staying under 55 lb (under 24.9 kg) would remove the 44809(c) fixed-site and CBO-approval requirement but not the AMA speed question. [L]
- 400 ft AGL and VLOS in 44809 make a Mach 1 pass at about 340 m/s very hard to fly legally under the recreational exception: 120 m altitude and a ground track of several km per pass. Likely not practical. [L]

### Gaps
- AMA document 520-B: search returned nothing relevant; I could not confirm it exists or its content.
- No explicit AMA speed record or waiver precedent for supersonic RC found.
- Whether FAA treats a prize attempt as "strictly recreational": no source found.
- Full text of the LTMA speed and waiver language was a summary only; verify against the PDF.

## 2. Part 107, Part 101, experimental certificates, ranges, NOTAM and airspace

### Takeaway
Part 107 cannot work: it covers aircraft under 55 lb and caps groundspeed at 87 kt (100 mph). A 25 kg aircraft is both over the weight threshold and far above the speed cap. Realistic paths are an FAA Special Airworthiness Certificate (experimental) with a COA or similar, a Part 11 exemption, public-aircraft or test-range operation, or an offshore or restricted-area location.

### Cited Findings
- 14 CFR 107.51: groundspeed may not exceed 87 knots (100 mph); altitude may not exceed 400 ft AGL (with a structure exception); minimum visibility 3 sm and cloud clearance 500 ft below and 2,000 ft horizontally. [H] — [14 CFR 107.51](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-B/section-107.51)
- 107.205 lists waivable sections including "107.51" at the section level (the fetched summary did not break out paragraph (a)). From my memory, the FAA treats 107.51(b),(c),(d) as waivable and 107.51(a) groundspeed as not waivable; this needs confirmation. [M / L] — [14 CFR 107.205](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-D/section-107.205)
- FAA states drones weighing 55 lb or more at takeoff fall outside Part 107. Pathways: type certificate or exemption under 49 U.S.C. 44807 via Part 11; Special Airworthiness Certificate in experimental category under 14 CFR 21.191 (research and development, showing compliance, crew training, exhibition, market surveys) using Form 8130-7; public aircraft operations; recreational flying. The same document says the 44807 authority expires Sep 30, 2023, so check the current state of 44807 after the 2024 reauthorization. [M] — [FAA, How to: Drone Operations Over 55 lbs](https://www.faa.gov/sites/faa.gov/files/uas/resources/events_calendar/archive/How_To_Drone_Operations_Over_55_lbs.pdf)
- The same FAA document lists seven UAS Test Sites (Alaska, Nevada, New York, North Dakota, Texas, Virginia, New Mexico). [M] — same link
- FAA Part 107 waiver info and sample certificates of waiver are public. [M] — [FAA Part 107 Waivers](https://faa.gov/uas/commercial_operators/part_107_waivers)
- Mojave / R-2508 complex: Boom's XB-1 flew supersonic under an FAA special flight authorization, in the Black Mountain Supersonic Corridor and part of the High Altitude Supersonic Corridor in R-2515 airspace, after an Environmental Assessment. [M] — [CompositesWorld](https://compositesworld.com/news/xb-1-supersonic-jet-authorized-for-flights-exceeding-mach-1)
- Edwards AFB publishes the R-2515 airspace handbook (access and procedures). [M] — [R-2515 Handbook](https://www.edwards.af.mil/Portals/50/R2515_Handbook_250725_.pdf)
- Part 108 BVLOS: NPRM published Aug 7, 2025; the FAA Reauthorization Act of 2024 sets a Dec 7 final-rule deadline; the final rule has been at OIRA since July 10, 2026; as of the Dec 3, 2026 article it "remain[s] under federal review". [M] — [AVweb, Dec 2026](https://avweb.com/aviation-news/faa-deadline-part-108-approaches/); [UAV Coach, Sep 2026](https://uavcoach.com/part-108-stuck/)
- Part 107 waivers remain the current BVLOS path, and the Part 108 effective date may lag publication. [M] — [UAV Coach](https://uavcoach.com/part-108-stuck/)

### Inferences
- Part 108 is about BVLOS operations and would not remove the speed or weight issues; I did not verify its speed provisions. [L]
- A supersonic RC attempt most plausibly happens on a restricted or military range (R-2508 or similar) under the host's authority, or a Spaceport America or Mojave-type facility with an FAA experimental certificate. Neither Spaceport America nor Black Rock/Mojave-specific policies for model-scale supersonic jets were found. [L]
- NOTAM and airspace: any flight needs a NOTAM and either a restricted/warning area, a COA, or a temporary flight restriction; I found no specific doc. [L]

### Gaps
- Part 101 subpart E (model aircraft, now largely superseded by 44809): not researched in this pass.
- Black Rock Desert, Spaceport America, Mojave Air & Space Port policies for unmanned model aircraft: no direct sources found. "Pacific Spaceport" not researched.
- Current legal status of 44807 and whether the FAA has issued any supersonic UAS experimental certificates: not found.

## 3. Supersonic overland restriction (14 CFR 91.817 / 91.818), sonic boom estimates

### Takeaway
91.817 bars civil aircraft from exceeding Mach 1 in the US except under a 91.818 special flight authorization, and the text refers to "civil aircraft," not specifically piloted ones. The FAA definition of aircraft covers unmanned aircraft, so it very likely applies. 91.818 requires applying to FAA Office of Environment and Energy with an environmental assessment and justification.

### Cited Findings
- 91.817(a): no person may operate a civil aircraft in the United States at a true flight Mach number greater than 1 except in compliance with an authorization under 91.818. [M] — [14 CFR 91.817](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-91/subpart-I/subject-group-ECFR9cb4ce8a7e5e4dd/section-91.817)
- 91.818: application to the FAA Office of Environment and Energy; must include operator, aircraft, number and dates of flights, time of day, flight area, environmental information, and conditions ensuring no measurable sonic boom overpressure reaches the surface outside the flight area; permitted purposes are limited (airworthiness compliance, sonic boom research, noise measurement as listed); applicant must explain why it cannot be done over the ocean; NEPA review applies. [M] — [14 CFR 91.818](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-91/subpart-I/subject-group-ECFR1f1c2e5ac6fe6ad/section-91.818)
- Precedent: XB-1 received an SFA after an Environmental Assessment. [M] — [CompositesWorld](https://compositesworld.com/news/xb-1-supersonic-jet-authorized-for-flights-exceeding-mach-1)
- NASA NTRS holds sonic-boom scaling references (Whitham theory and sub-scale modeling); I surfaced them in search but did not read them. [L] — [NTRS 19740008612](https://ntrs.nasa.gov/api/citations/19740008612/downloads/19740008612.pdf), [NTRS 20040001029](https://ntrs.nasa.gov/api/citations/20040001029/downloads/20040001029.pdf), [sub-scale sonic boom patent](https://patents.google.com/patent/US7634941)

### Inferences
- Applicability to unmanned/RC aircraft: the text says "civil aircraft", so an RC jet likely falls within it; I found no FAA statement to the contrary. A prize attempt for speed alone is probably not among the listed 91.818 purposes unless framed as research. [L]
- Overpressure: no number was sourced. Boom strength scales roughly with aircraft weight to the 3/4 and length to the -3/4... so a 25 kg, ~2 to 3 m vehicle gives overpressure on the order of a few Pa or lower at ground level from altitude (my estimate, to be computed in the design model, not a cited fact). Low-altitude passes would raise it significantly. [L]

### Gaps
- No quantitative source for sonic-boom overpressure of a small RC aircraft; no sources on ground-observer risk.
- Whether FAA has ever applied 91.817 to model aircraft: not found.

## 4. ITAR/EAR, export, Remote ID

### Takeaway
Domestic flight by a US team has no export-licensing issue; issues arise if foreign nationals access technology or engines are exported. BIS finalized a drone-export streamlining rule effective Aug 13, 2026. Remote ID applies to unmanned aircraft needing registration unless flown in an FAA-recognized identification area (FRIA) or with a broadcast module.

### Cited Findings
- BIS final rule, 91 FR 52501, effective Aug 13, 2026, expands the Jan 2026 interim rule: small UAVs under ECCN 9A012.a.1 are controlled for AT1 only unless they reach 300 km range (MT1) or meet 9A120; software and technology NS controls removed; 9A610 and USML Cat VIII cover military UAVs; MTCR still applies at 300 km range. [M] — [Federal Register 2026-16628](https://www.federalregister.gov/documents/2026/08/14/2026-16628/streamlining-export-controls-for-drone-exports)
- That rule does not change 9A991 gas turbine engines (still listed in Supp. 2 to Part 744 for military end-use controls) or 9A101 (turbojet engines under MTCR, appears only in 9D001/9D002 scope text). [M] — same link
- 14 CFR 89.115: aircraft without standard Remote ID must carry a broadcast module with an FAA-accepted declaration of compliance and be visible to the pilot, or fly only within a FRIA. [M] — [14 CFR 89.115](https://www.law.cornell.edu/cfr/text/14/89.115)

### Inferences
- A one-off hobby turbojet is likely EAR99 or 9A991-type for export, but classification of a specific engine (thrust, supplier) must be taken from the manufacturer or a BIS classification request. [L]
- The aircraft would only be "military" under 9A610 if specially designed for military use; a speed-record airframe probably is not, but a 300 km range threshold is irrelevant here. [L]
- Wassenaar-specific restrictions on RC jets: nothing found. [L]
- Part 89 Remote ID exceptions (e.g., amateur-built, operation by government) were not verified; check 89.105 and 89.120. [L]
- "US person" eligibility for a Boom Prize: no source found; check the prize rules.

### Gaps
- ITAR (USML) treatment: not researched beyond Cat VIII mention.
- Wassenaar controls on small turbojets: no sources.
- Remote ID exceptions for amateur-built aircraft: not confirmed.

## 5. Spectrum, telemetry, failsafe, flight termination

### Takeaway
FCC Part 15.247 permits up to 1 W conducted power in 902 to 928 MHz and 2.4 GHz for digital modulation (and hopping systems with enough channels) with 6 dBi antenna assumption; this is enough for ELRS-class links. Specific failsafe and flight-termination requirements come from AMA 520-A and range rules.

### Cited Findings
- 15.247(b): 902 to 928 MHz frequency hopping, 1 W with at least 50 channels (0.25 W with 25 to 49); 2400 to 2483.5 MHz hopping, 1 W with at least 75 non-overlapping channels, otherwise 0.125 W; digital modulation in 902 to 928, 2400 to 2483.5, 5725 to 5850 MHz, 1 W; PSD 8 dBm per 3 kHz; antenna gain above 6 dBi requires equal dB reduction in conducted power (point-to-point exceptions). [M] — [47 CFR 15.247](https://www.law.cornell.edu/cfr/text/47/15.247)
- AMA 520-A: throttle-retard failsafe on signal loss, transmitter-operable engine shut-off, dual battery systems, one pack able to support three full flights. [M] — [AMA 520-A](https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf)

### Inferences
- Links must be certified radios used as certified; ELRS hardware in 915 MHz band is typically sold under FCC rules, but I did not verify specific product certification. Range of a link at supersonic speed with antenna pattern/nulls has to be analyzed in the design. [L]
- A range-grade flight termination system (separate receiver, independent power, commanded or loss-of-link engine cut and recovery/parachute) is likely required by a range operator; no source found for specific requirements. [L]

### Gaps
- Range operators' FTS requirements: none found.
- ELRS range data with sources: not collected.

## 6. Insurance and liability

### Takeaway
AMA member liability coverage exists but is tied to compliance with AMA programs; a supersonic attempt outside AMA rules is unlikely to be covered. Seek a dedicated aviation or event policy.

### Cited Findings
- AMA publishes insurance guidance and claim procedure documents (coverage details not read). [L] — [How to report a claim](https://WWW.MODELAIRCRAFT.ORG/sites/default/files/Howtoreportaclaim.pdf), [AMA 500-A](https://Modelaircraft.Org/sites/default/files/documents/500-A.pdf)

### Inferences
- Because the AMA Safety Code requires turbine models to fly under the Gas Turbine Program, flying outside it likely voids AMA coverage. [L]
- Range hosts (military or commercial) typically require their own liability policy and indemnity; not sourced. [L]

### Gaps
- Coverage terms, exclusions and premiums: not read or found. No source on commercial UAS insurers for experimental supersonic tests.

## Priority next steps (my suggestion, not sourced)
1. Confirm exact current eCFR text of 107.205/107.51(a), 91.818, 89.105/89.120, and the AMA 520-A/B documents.
2. Ask FAA UAS Integration Office / Office of Environment and Energy early about 91.817 applicability and an SFA.
3. Contact a range operator (R-2508 or Spaceport America) about hosting and FTS requirements.
4. Read the NTRS sonic boom references to produce a defensible overpressure number.
