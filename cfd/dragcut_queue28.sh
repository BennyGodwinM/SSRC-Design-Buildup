#!/bin/bash
# queue 28 (coordinator 12:59Z): after the running OML d3h6 (repaired original STL): OML d3h7b, d3h8b (CAD watertight re-export), c2, d3h6b
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
OML=profiles/area_curve_G2_long_omlbody.csv
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
while pgrep -f "run.py" > /dev/null; do sleep 20; done
for x in d3h7b d3h8b c2 d3h6b; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
