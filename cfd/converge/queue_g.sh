#!/bin/bash
# Rev G.0 queue (coordinator 08:05Z): clean G.0 vs clean F.2 at M1.05, 9 km; then B-prime, A-prime, main gear fairings, FPV as increments (mapped, 36 ms);
# then clean G.0 at M1.0/0.95/0.9 (restart chain), alpha 1, beta 3, and the all-in G.0 configuration.
cd "$(dirname "$0")"; G="python3 run.py --params params/ssrc1_revG.json --tag g --alt 9000"; F="python3 run.py --params params/ssrc1_revF2.json --tag f2 --alt 9000"
L=results/queue_g.log
$G abase clean 1.05 >> $L 2>&1
$F abase clean 1.05 >> $L 2>&1
for c in bprime aprime gear2; do $G fmap $c 1.05 0 >> $L 2>&1; done
$G arest clean 1.00 1.05 >> $L 2>&1
$G arest clean 0.95 1.00 >> $L 2>&1
$G arest clean 0.90 0.95 >> $L 2>&1
$G arest clean 1.05 1.05 1 >> $L 2>&1
$G arest clean 1.05 1.05 0 3 >> $L 2>&1
$G fmap g0all_b 1.05 0 >> $L 2>&1
