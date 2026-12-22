#!/bin/bash
# dragcut queue 1: CAD G.2 long airframe at M1.05, 8 km. baseline g2c (impulsive start, 56 ms), then mapped control and E1/E2 variants (36 ms, mapped from the g2c baseline)
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv --alt 8000"
$C abase g2c 1.05 >> $L 2>&1
for c in g2c g2c_fin45 g2c_fin40 g2c_t75; do $C --base-cfg g2c fmap $c 1.05 0 >> $L 2>&1; done
