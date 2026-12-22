#!/bin/bash
# G.2 long OML neutral point set (canard 0, free air) + wing +0.06 m variant + ground point at alpha 10.
cd "$(dirname "$0")"; P=../../params/ssrc1_revG.json
S=../../cad/g2/g2long.stl; W=../../cad/g2/g2long_w60.stl
r(){ python3 lowspeed_f.py --params $P --cfg all "$@" 2>&1 | tail -1; }
for a in 8 12 4 16; do r --tag g2l --stl $S medium $a 0; done
for a in 8 12 4 16; do r --tag g2lw --stl $W medium $a 0; done
python3 lowspeed_g.py --tag g2l --stl $S --xmain 1.67 medium 10 0 2>&1 | tail -1
for a in 8 12; do r --tag g2l --stl $S fine $a 0; done
