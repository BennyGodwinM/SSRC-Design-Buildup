#!/bin/bash
# Low-speed canard queue on Rev F.2 (canard 0.068 m2 from params; comparison 0.045). 1200 iterations; medium ~17 min, coarse ~2 min.
cd "$(dirname "$0")"; P=${P:-../../params/ssrc1_revF2.json}; T=${T:-f2}
r(){ python3 lowspeed_f.py --params $P --tag $T --cfg all "$@" 2>&1 | tail -1; }
for c in 0 10 20; do r medium 4 $c; r --carea 0.045 medium 4 $c; done
for c in 0 10 20; do for a in 0 8 12 14; do r coarse $a $c; r --carea 0.045 coarse $a $c; done; done
r --off coarse 4 0; r --off coarse 12 0
r fine 4 0
