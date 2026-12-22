#!/bin/bash
# G.0 landing set C: canard past saturation both ways, larger canard 0.115 m2, elevon up; medium alpha 8 and 12 (NP/trim). Then fine alpha 4/8. Waits for queue_g3.sh.
cd "$(dirname "$0")"; while pgrep -f queue_g3.sh >/dev/null; do sleep 20; done
P=../../params/ssrc1_revG.json
r(){ python3 lowspeed_f.py --params $P --tag g0 --cfg all "$@" 2>&1 | tail -1; }
for a in 8 12; do r --elev=-5 medium $a 0; r --elev=-10 medium $a 0; done
for a in 8 12; do r medium $a -10; r medium $a 15; r medium $a 20; done
for a in 8 12; do r --carea 0.115 medium $a 0; r --carea 0.115 medium $a 10; done
r fine 4 0; r fine 8 0
