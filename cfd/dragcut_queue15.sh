#!/bin/bash
# queue 15 (coordinator 01:33Z): gear_d3f_cadskin after the running d3e; last case of this thread
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
while pgrep -f "tag g2c" > /dev/null; do sleep 20; done
$C --body-csv $CSV --base-cfg g2c fmap dc_gear_d3f 1.05 0 >> $L 2>&1
