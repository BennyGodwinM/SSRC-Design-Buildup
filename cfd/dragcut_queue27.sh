#!/bin/bash
# queue 27: OML d3h6 and d3h8 with properly repaired STLs (fixfair_stl.py, no cut/cap), then OML c2
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
OML=profiles/area_curve_G2_long_omlbody.csv
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
for x in d3h6 d3h8 c2; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
