#!/bin/sh
# H-0028: rebuild every result file from the run outputs and the vetting directory (after the whole-sky run, the
# planted-event key and the outside surveys are in). Usage: sh hunts/H-0028/scripts/rebuild.sh RUN_DIR VET_DIR
set -e
RUN=${1:-$HOME/oddsky-runs/h0028/sky}; VET=${2:-$HOME/oddsky-runs/h0028/vet}
S=hunts/H-0028/scripts; W=hunts/H-0028/work; PY=${PYTHON:-.venv/bin/python}
$PY $S/11_outside.py "$VET" $W/sky_planted_ids.txt > /dev/null
$PY $S/13_catalogue.py "$VET" > /dev/null
[ -f "${SCANLAW:-$HOME/oddsky-runs/h0028/scanlaw}/scanlaw.parquet" ] && $PY $S/20_k7.py "$RUN" "$VET" "${SCANLAW:-$HOME/oddsky-runs/h0028/scanlaw}" > /dev/null && $PY $S/13_catalogue.py "$VET" > /dev/null
$PY $S/16_named_controls.py "$RUN" > /dev/null
$PY $S/14_rate.py "$RUN" "$VET" > /dev/null
$PY $S/15_publish.py
$PY $S/17_results.py
