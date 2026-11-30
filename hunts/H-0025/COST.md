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
