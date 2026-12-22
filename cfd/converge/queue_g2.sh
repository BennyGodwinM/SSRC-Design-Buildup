#!/bin/bash
# second Rev G.0 queue: trimmed swell and ABM-1 tail variants (coordinator 08:42Z), after queue_g.sh finishes
cd "$(dirname "$0")"; G="python3 run.py --params params/ssrc1_revG.json --tag g --alt 9000"; L=results/queue_g.log
while pgrep -f queue_g.sh > /dev/null; do sleep 30; done
for c in bprime20 tailA tailAj tailB tailBj; do $G fmap $c 1.05 0 >> $L 2>&1; done
