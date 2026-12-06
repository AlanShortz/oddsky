#!/bin/sh
# H-0029 pass 2: split the audit task list across regions with spare N2D quota and write one job spec per region.
#   sh infra/gcp/split_h0029_audit.sh TASKS_TXT
set -eu
T="$1"
n=$(wc -l < "$T" | tr -d ' ')
third=$(( (n + 2) / 3 ))
i=0
for loc in us-central1 us-west2 us-west1; do
  start=$(( i * third + 1 ))
  sed -n "${start},$(( start + third - 1 ))p" "$T" > "/tmp/h0029_tasks_${loc}.txt"
  k=$(wc -l < "/tmp/h0029_tasks_${loc}.txt" | tr -d ' ')
  gcloud storage cp -q "/tmp/h0029_tasks_${loc}.txt" "gs://oddsky-sky-br3c3-data/code/h0029a/tasks_${loc}.txt" --project=oddsky-sky-br3c3
  par=96; [ "$loc" = us-west1 ] && par=48
  H0029_MACHINE=n2d-standard-16 H0029_LOCATION=$loc python3 infra/gcp/make_vsx_job.py "h0029_audit_${loc}" vsx_audit_job.py \
    "h0029a/tasks_${loc}.txt" "$k" "$par" h0029a -- --extract {root}/runs/h0029/extract \
    --matches {root}/code/h0029a/matches --out {root}/runs/h0029/audit --procs 2
  i=$(( i + 1 ))
done
