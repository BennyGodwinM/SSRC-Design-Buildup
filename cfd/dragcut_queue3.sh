#!/bin/bash
# dragcut queue 3 (coordinator 12:14Z: bookkeeping first): tapered plume check, then E1/E2/E5, control, sideslip
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv --alt 8000"
while pgrep -f "tag g2c" > /dev/null; do sleep 15; done
$C --base-cfg g2c fmap dc_plumeC 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap g2c_fin40 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap g2c_t75 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap dc_dorsal 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap g2c_ctl 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap dc_t75o 1.05 0 >> $L 2>&1
$C arest g2c 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_dorsal 1.05 1.05 0 3 >> $L 2>&1
