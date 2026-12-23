#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
while pgrep -f "ls_g.py base medium 6" >/dev/null; do sleep 10; done
for job in "fair medium 6" "base medium 10" "fair medium 10" "base fine 6" "fair fine 6" "base coarse 6" "fair coarse 6" "base fine 10" "fair fine 10"; do
  python3 ls_g.py $job >> /home/user/queue1.log 2>&1
done
