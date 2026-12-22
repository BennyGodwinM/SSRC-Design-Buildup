#!/bin/bash
# Rev G.0 low-speed set (wing 0.20 m2; SREF in coefficients stays 0.25 -> rescale in reduce.py). waits for queue_ls.sh
cd "$(dirname "$0")"; while pgrep -f queue_ls.sh >/dev/null; do sleep 20; done
P=../../params/ssrc1_revG.json; T=g0
r(){ python3 lowspeed_f.py --params $P --tag $T --cfg all "$@" 2>&1 | tail -1; }
for c in 0 10 20; do r medium 4 $c; done
for c in 0 10 20; do for a in 0 8 12 14; do r coarse $a $c; done; done
r coarse 16 0; r coarse 18 0
