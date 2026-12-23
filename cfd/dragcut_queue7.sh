#!/bin/bash
# queue 7: sideslip 3 deg (restart 44 ms) for baseline tip fin, 235 mm fin, dorsal
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv $CSV"
$C arest g2c 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_fin235 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_dorsal 1.05 1.05 0 3 >> $L 2>&1
