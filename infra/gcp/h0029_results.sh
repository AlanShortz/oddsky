#!/bin/bash
# H-0029 steps 4-6 on a cloud VM (the Mac's disk is full): collect, ZTF referee, results. Runs from a copy of the repo
# at /tmp/repo (gs://.../code/h0029r/repo.tar), writes everything back to gs://.../runs/h0029/results/.
set -euo pipefail
R=/mnt/disks/oddsky
mkdir -p /tmp/repo && tar -xf $R/code/h0029r/repo.tar -C /tmp/repo
cd /tmp/repo
pip install -q --root-user-action=ignore --no-cache-dir . matplotlib==3.* 2>&1 | tail -2
export OMP_NUM_THREADS=1
mkdir -p hunts/H-0029/work $R/runs/h0029/results/collected
if [ -s $R/runs/h0029/results/collected/verdicts.parquet ]; then
  mkdir -p /tmp/collected && cp $R/runs/h0029/results/collected/*.parquet /tmp/collected/
else
  python -u hunts/H-0029/scripts/04_collect.py $R/runs/h0029/audit $R/code/h0029a/matches /tmp/collected
  cp /tmp/collected/*.parquet $R/runs/h0029/results/collected/
fi
# the ZTF replies of an earlier run are reused, so a rerun referees the same light curves
[ -d $R/runs/h0029/results/work/ztf_referee.cache ] && cp -r $R/runs/h0029/results/work/ztf_referee.cache hunts/H-0029/work/
python -u hunts/H-0029/scripts/05_ztf.py /tmp/collected/verdicts.parquet $R/code/h0029a/vsx_periodic.parquet hunts/H-0029/work/ztf_referee.csv
python -u hunts/H-0029/scripts/06_results.py /tmp/collected $R/code/h0029a/vsx_periodic.parquet hunts/H-0029/work/ztf_referee.csv /tmp/h0029_period_audit.parquet
OUT=$R/runs/h0029/results
mkdir -p $OUT/work $OUT/catalogues $OUT/collected
cp -r hunts/H-0029/work/. $OUT/work/
cp hunts/H-0029/RESULTS.md $OUT/
cp src/oddsky/catalogues/h0029_* $OUT/catalogues/
cp /tmp/h0029_period_audit.parquet $OUT/catalogues/
cp /tmp/collected/*.parquet $OUT/collected/
echo done
