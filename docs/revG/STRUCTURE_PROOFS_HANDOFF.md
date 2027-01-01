# Handoff: rc8 structure proofs (thread "Close remaining structure proofs")
Report: REV_G2_RC8_STRUCTURE_PROOFS.md. Code: structlight/proofs_rc8.py (PYTHONPATH=. from repo root).
Key findings: (1) lug check in PR #124 sec 9 omitted the pin couple: use R5 5 mm ears + 6 mm pin at 23 mm spacing (+0.012 kg), sec 1.3a; (2) "830 N" is the strut reaction, proof load is (0,257,578) N at the contact point; (3) petals cannot be closed by analysis, Gate A test; (4) MR1 and 3-coupon are test-only; (5) X10 servo makes the 18-ply doubler unnecessary unless BT-07 shows holding > 5.9 N m.
Open: ear spacing and strut line of action not in any sheet; pivotfe2 does not run under ccx 2.21 (non-positive Jacobian), so pedestal stiffness is a bench item; bill not edited (recommend +0.003 kg).
