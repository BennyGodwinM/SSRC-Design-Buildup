#!/bin/bash
# queue 19 (coordinator 06:07Z): after d3g (running): c2 on the net body; then true-skin (S_body_oml) baseline tag g2o, d3e and c2 on it; then c2b, c3b, grown tail on the net body
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv; OML=profiles/area_curve_G2_long_omlbody.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
while pgrep -f "run.py" > /dev/null; do sleep 20; done
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_c2 1.05 0 >> $L 2>&1
$O abase g2c 1.05 >> $L 2>&1
$O --base-cfg g2c fmap dc_gear_d3e 1.05 0 >> $L 2>&1
$O --base-cfg g2c fmap dc_gear_c2 1.05 0 >> $L 2>&1
for x in c2b c3b; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
