#!/bin/bash
# queue 10: gear_d3b (CAD part set of 22:47Z), then gear_c; waits for any running case (gear_d3)
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv $CSV"
while pgrep -f "tag g2c" > /dev/null; do sleep 20; done
$C --base-cfg g2c fmap dc_gear_d3b 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap dc_gear_c 1.05 0 >> $L 2>&1
