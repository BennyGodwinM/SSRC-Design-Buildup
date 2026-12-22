#!/bin/bash
# G.2 long, core (body+wing+canard+fins only) to isolate what moves the NP. waits for queue_g2long.sh
cd "$(dirname "$0")"; while pgrep -f queue_g2long.sh >/dev/null; do sleep 20; done
for a in 8 12 4; do python3 lowspeed_f.py --params ../../params/ssrc1_revG.json --cfg all --tag g2lc --stl ../../cad/g2/g2long_core.stl medium $a 0 2>&1 | tail -1; done
