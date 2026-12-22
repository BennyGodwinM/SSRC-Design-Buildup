#!/bin/bash
# Queue v3 (coordinator 09:51Z): finish F.2 clean, then G.2 primary (2.57 m, reheat-on plume) at M1.05 9 km, then G.0 gear fairings, sideslip (fin load), waist, smooth nose, swell, Mach sweep
cd "$(dirname "$0")"; L=results/queue_g.log
G="python3 run.py --params params/ssrc1_revG.json --tag g --alt 9000"
G2="python3 run.py --params params/ssrc1_revG2long.json --tag g2l --alt 9000 --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv"
while pgrep -f "tag f2 --alt 9000 abase clean" > /dev/null; do sleep 20; done
$G2 abase g2long 1.05 >> $L 2>&1
$G fmap gear2 1.05 0 >> $L 2>&1
$G arest clean 1.05 1.05 0 3 >> $L 2>&1
$G fmap smoothwaist 1.05 0 >> $L 2>&1
$G fmap smooth 1.05 0 >> $L 2>&1
$G fmap tailR 1.05 0 >> $L 2>&1
$G arest clean 1.00 1.05 >> $L 2>&1
$G arest clean 0.95 1.00 >> $L 2>&1
$G arest clean 0.90 0.95 >> $L 2>&1
$G arest clean 1.05 1.05 1 >> $L 2>&1
$G fmap swell15 1.05 0 >> $L 2>&1
