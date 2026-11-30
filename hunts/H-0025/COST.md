# H-0025 cloud cost

Project `oddsky-sky-br3c3`, region us-west1. Hard cap for this hunt: $100.

## Estimate, written before any paid job (2026-11-29)

| item | basis | estimate |
|---|---|---|
| Run sky5fade: 10,145 pixels, 254 tasks of 40 pixels, n2d-standard-4 spot, 2 tasks per VM | Pixel 11960 (24,206 sources read, 6.7 M frames) took 19 s of compute on a laptop; the earlier passes read a pixel in 13-30 s from us-west1. At 60-120 s per pixel: 170-340 task-hours = 85-170 VM-hours at about $0.05-0.07 per spot VM-hour | $4-12 |
| Boot disks (30 GB each), logging | small | < $1 |
| Storage of outputs (a few GB) for a month | $0.02 per GB-month | < $0.20 |
| Download of outputs (a few GB egress) | $0.12 per GB | < $1 |
| Reading NEOWISE from AWS | IRSA's bucket is in the AWS Open Data programme; anonymous reads are free to us | $0 |
| **Total expected** | | **$5-15** |

Stop rule: if the job has not finished after 400 VM-hours (about $28), cancel it and report what ran.

## Running total

| date | job | measured | cost |
|---|---|---|---|
| 2026-11-30 00:09-01:13 UTC | `oddsky-sky5fade`: 254 tasks, 10,145 pixels, 15.3 billion frames read | Job run time 3,775 s; sum of per-pixel times 159,083 s = 44.2 task-hours = 22.1 VM-hours at 2 tasks per n2d-standard-4 spot VM, plus start-up; at most 32 VMs for 63 minutes = 34 VM-hours | $1.3-2.4 at $0.06-0.07 per VM-hour (upper figure: 34 VM-hours); billing export not read |
| 2026-11-30 00:30-01:11 UTC | `oddsky-sky5fade-controls`: 10 tasks, 20 pixels | Run time 259 s on at most 5 VMs | < $0.05 |
| | Storage: 541 MB under `runs/sky5fade`, 30 MB under `runs/sky5fade_controls` | $0.02 per GB-month | < $0.02 per month |
| | Egress of the outputs to this machine (0.6 GB, twice in part) | $0.12 per GB | about $0.10 |
| **Total** | | | **about $2-3, against a cap of $100** |

The figures are computed from job durations and list prices, not read from the billing account. No BigQuery query was run.
