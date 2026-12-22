#!/bin/bash
# sequential transonic mesh-convergence queue (M1.1 and M1.02, three meshes)
cd "$(dirname "$0")"
for M in 1.1 1.02; do for lv in coarse medium fine; do python3 run.py base $M $lv >> results/queue.log 2>&1; done; done
