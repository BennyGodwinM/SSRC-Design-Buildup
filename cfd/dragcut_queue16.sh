#!/bin/bash
# queue 16 (successor): rebuild g2c baseline (check vs 215.9 N), gear_c belly, gear_d3g, grown tail with d3c fairings (coordinator 03:40Z)
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
$C --body-csv $CSV abase g2c 1.05 >> $L 2>&1
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_c 1.05 0 >> $L 2>&1
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_d3g 1.05 0 >> $L 2>&1
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
