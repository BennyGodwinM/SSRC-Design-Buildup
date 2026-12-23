#!/bin/bash
# queue 8 (coordinator 19:03Z): 235 mm STRAIGHT fin (18.1 deg LE sweep) at alpha 0 and 3 deg sideslip, after queue 7
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv $CSV"
while pgrep -f dragcut_queue7.sh > /dev/null; do sleep 20; done
$C --base-cfg g2c fmap dc_fin235s 1.05 0 >> $L 2>&1
$C arest dc_fin235s 1.05 1.05 0 3 >> $L 2>&1
