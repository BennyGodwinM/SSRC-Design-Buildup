#!/bin/bash
# queue 25 (coordinator 09:13Z): after d3h4 (net body, running): d3h5 net; then g2o: d3h5, d3h3, d3e, c2; then c2b, c3b, tail
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv; OML=profiles/area_curve_G2_long_omlbody.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
while pgrep -f "run.py" > /dev/null; do sleep 20; done
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_d3h5 1.05 0 >> $L 2>&1
for x in d3h5 d3h3 d3e c2; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
for x in c2b c3b; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
