#!/bin/bash
# Which blister moves the NP: core+gear fairings, core+spine+nose pocket (medium alpha 8/12), then fine alpha 12.
cd "$(dirname "$0")"; while pgrep -f lowspeed_f.py >/dev/null; do sleep 15; done
r(){ python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --cfg all "$@" 2>&1 | tail -1; }
for a in 8 12; do r --tag g2lf --stl ../../cad/g2/g2long_fair.stl medium $a 0; r --tag g2ls --stl ../../cad/g2/g2long_spk.stl medium $a 0; done
r --tag g2l --stl ../../cad/g2/g2long.stl fine 12 0
