#!/bin/bash
# queue 12 (coordinator 23:46Z): gear_d3c_cadskin first, then (low priority) the grown-tail body with d3c fairings; d3b superseded and killed at 7 ms
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_d3c 1.05 0 >> $L 2>&1
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
