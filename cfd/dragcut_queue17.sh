#!/bin/bash
# queue 17 (coordinator 05:55Z): belly c2, c2b (then c3b) after the grown tail started by queue16
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
while pgrep -f "tag g2c" > /dev/null; do sleep 20; done
for x in c2 c2b c3b; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
