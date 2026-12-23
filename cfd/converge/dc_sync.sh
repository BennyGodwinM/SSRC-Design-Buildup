#!/bin/bash
# mirror the drag-cut database and log into cfd/dragcut/results and /mnt/project-files/cfd_dragcut/
cd "$(dirname "$0")/../.."; mkdir -p cfd/dragcut/results /mnt/project-files/cfd_dragcut/results
cat cfd/converge/results/runs_dragcut.jsonl > cfd/dragcut/results/runs_dragcut.jsonl
grep -h '"name": "cv_g2c_dc\|"name": "cv_g2c_g2c_fin\|"name": "cv_g2c_g2c_t75\|"name": "cv_g2c_g2c_ctl' cfd/converge/results/runs.jsonl >> cfd/dragcut/results/runs_dragcut.jsonl 2>/dev/null
cp cfd/converge/results/dragcut.log cfd/dragcut/results/ 2>/dev/null; cp cfd/converge/results/splitdc_*.json cfd/dragcut/results/ 2>/dev/null
cp -r cfd/dragcut/results/. /mnt/project-files/cfd_dragcut/results/
