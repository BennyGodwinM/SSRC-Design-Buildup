#!/bin/bash
# Main-gear stowage variants a,d,c,b (G.2 long): medium alpha 8/12 canard 0; then part breakdown reruns of core and old fairings at alpha 12.
cd "$(dirname "$0")"; while pgrep -f lowspeed_f.py >/dev/null; do sleep 15; done
r(){ python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --cfg all "$@" 2>&1 | tail -1; }
r --tag g2lc --stl ../../cad/g2/g2long_core.stl medium 12 0; r --tag g2l --stl ../../cad/g2/g2long.stl medium 12 0
for v in a d c b; do for a in 8 12; do r --tag g2g$v --stl ../../cad/g2/g2gear_$v.stl medium $a 0; done; done
