#!/bin/bash
# queue 6 (coordinator 17:41Z): after the mapped control: 235 mm fin swept 45, then sideslip 3 deg for tip fin, 235 mm fin, dorsal
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv $CSV"
while pgrep -f "tag g2c" > /dev/null; do sleep 15; done
$C --base-cfg g2c fmap dc_fin235 1.05 0 >> $L 2>&1
$C arest g2c 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_fin235 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_dorsal 1.05 1.05 0 3 >> $L 2>&1
