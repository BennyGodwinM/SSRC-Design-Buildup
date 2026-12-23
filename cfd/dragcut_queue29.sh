#!/bin/bash
# queue 29 (coordinator 15:04Z): OML d3h6b, then c2
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
OML=profiles/area_curve_G2_long_omlbody.csv
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
for x in d3h6b c2; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
