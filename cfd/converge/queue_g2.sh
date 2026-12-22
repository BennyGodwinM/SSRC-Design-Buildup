#!/bin/bash
# Rev G.0 landing set A (free air): medium alpha 8/12/14/16, canard 0/10, elevon droop 5/10. ~5 min per run.
cd "$(dirname "$0")"; P=../../params/ssrc1_revG.json; T=g0
r(){ python3 lowspeed_f.py --params $P --tag $T --cfg all "$@" 2>&1 | tail -1; }
for a in 8 12 14 16; do r medium $a 0; done
for a in 8 12 16; do r medium $a 10; done
for e in 5 10; do for a in 8 12 16; do r --elev $e medium $a 0; done; done
r --elev 10 medium 12 10
