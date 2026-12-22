#!/bin/bash
# G.0 landing set B: ground effect (medium), then fine-mesh pitch-up check. Waits for queue_g2.sh.
cd "$(dirname "$0")"; while pgrep -f queue_g2.sh >/dev/null; do sleep 20; done
g(){ python3 lowspeed_g.py "$@" 2>&1 | tail -1; }
for a in 8 12 14 16; do g medium $a 0; done
g --elev 10 medium 12 0; g medium 12 10
python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --tag g0 --cfg all fine 12 0 2>&1 | tail -1
python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --tag g0 --cfg all fine 16 0 2>&1 | tail -1
