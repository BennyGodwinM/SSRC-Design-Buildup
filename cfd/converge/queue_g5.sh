#!/bin/bash
# Takeoff-roll ground set (wheels on ground, G.0, medium): canard 0/10/15 and elevon -10/-20 at alpha 0, 2.5, 5. Waits for the running free-air case.
cd "$(dirname "$0")"; while pgrep -f lowspeed_f.py >/dev/null; do sleep 15; done
g(){ python3 lowspeed_g.py "$@" 2>&1 | tail -1; }
for a in 2.5 0 5; do g medium $a 0; g medium $a 10; g medium $a 15; done
for a in 2.5 0 5; do g --elev=-10 medium $a 0; g --elev=-20 medium $a 0; done
g --elev=-10 medium 2.5 15
# resume the earlier queue remainder
r(){ python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --tag g0 --cfg all "$@" 2>&1 | tail -1; }
r --carea 0.115 medium 8 10; r --carea 0.115 medium 12 0; r --carea 0.115 medium 12 10; r fine 4 0; r fine 8 0
