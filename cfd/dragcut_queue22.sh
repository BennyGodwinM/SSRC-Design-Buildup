#!/bin/bash
# queue 22 (coordinator 07:17Z): after c2: d3h2 (net body); true-skin baseline g2o, d3h2, d3e, c2 on it; c2b, c3b, tail
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv; OML=profiles/area_curve_G2_long_omlbody.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
while pgrep -f "run.py" > /dev/null; do sleep 20; done
for x in d3h2; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
$O abase g2c 1.05 >> $L 2>&1
for x in d3h2 d3e c2; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
for x in c2b c3b; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
