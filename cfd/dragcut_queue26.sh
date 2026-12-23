#!/bin/bash
# queue 26 (coordinator 11:44Z): after the running OML d3e: OML d3h6, d3h8, d3h7 (STL-only fairings, repaired with /tmp/fixfair.py-style cap and manifold union, STLs pre-built in cad/revE); then OML c2; net-body best-case run and c2b, c3b, tail by hand later
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
OML=profiles/area_curve_G2_long_omlbody.csv
O="python3 run.py --params params/ssrc1_revG2long.json --tag g2o --alt 8000 --body-csv $OML"
while pgrep -f "run.py" > /dev/null; do sleep 20; done
for x in d3h6 d3h8 d3h7 c2; do $O --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
