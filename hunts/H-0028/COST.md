# H-0028 cloud cost

Project `oddsky-sky-br3c3`, region us-west1. **The whole-sky run was approved by Alan on 3 December 2026 on the estimate below (revised at the end).**

All dollar figures are computed from job durations and list prices from memory (n2d-standard-4 spot at about $0.06 an
hour, standard storage $0.02 per GB-month, egress $0.12 per GB). The billing export was not read.

## Measured on the 1% slice (2026-12-03)

| job | what | measured |
|---|---|---|
| `oddsky-h0028-slice-a` | cancelled after 3 minutes (a bug, amendment A1); 8 VMs for a few minutes | under $0.05 |
| `oddsky-h0028-slice-a3` | first pass: 21 regions, 355 files, 75.26 GB, 1,288,638,846 transits of 29,012,177 sources | run time 912 s; sum of task times 4,455 s = 1.24 task-hours = 0.62 VM-hours at 2 tasks per VM; download 2,746 s, compute 3,815 s (they overlap: the next file downloads while one is read) |
| `oddsky-h0028-slice-b` | second pass, same files, no planted events, injections with the detection curve | run time 701 s; sum of task times 3,981 s = 1.11 task-hours = 0.55 VM-hours |
| ESA's bucket | 8 connections at once, 710 file downloads in the two passes | 0 HTTP 429; 10 downloads failed the size or MD5 check and passed when fetched again |
| outputs | `runs/h0028/slice_a2` | 258 MB in the bucket (the second pass writes the same tables) |

Per file: 12.5 task-seconds, of which 7.7 s download (27 MB/s per connection) and 10.7 s compute.
Spend so far on this hunt: **under $0.50.**

## Estimate for the whole sky (33,470 files, 7.075 TB: 94 times the slice)

| item | basis | estimate |
|---|---|---|
| compute, one pass (search, new planted events, injections) | 94 × 1.24 task-hours = 117 task-hours = 58 VM-hours; the slice is by bytes, so the Galactic plane has its share (11 of the 21 regions have a median \|b\| under 10°); allow a factor 2 for what the slice did not meet | $4 to $7 |
| VM start-up, retries after spot preemption | 20 to 30% | $1 to $3 |
| storage of outputs | 94 × 0.26 GB = 24 GB (sample light curves are most of it) | $0.50 a month |
| download of outputs to this Mac | 24 GB | $3 |
| reading from ESA | their bucket is public; inbound traffic to Google is free | $0 |
| **total expected** | | **$8 to $15** |

Not in the estimate: the candidate-level checks (K5 to K8) and the outside surveys run from this Mac against public
archives and cost nothing in cloud; a second whole-sky pass, if an amendment needs one, costs the same again.

**Proposed cap: $60.** Stop rule: cancel if the job passes 600 VM-hours (about $36) or if ESA's bucket answers with
HTTP 429 to more than 1% of requests.

**Time and load on ESA.** At 32 regions at once the pass takes about 4 to 6 hours and holds 32 connections to ESA's
CDN at about 27 MB/s each (the whole 7 TB once). The slice showed no throttling at 8. Proposed: start at 16, go to 32
after the first hour if there is no HTTP 429. No copy of the 7 TB is kept (storing it would cost about $140 a month).

## Revised after the amended task (slice pass 3, 2026-12-03)

The amended rules (amendments A3 and A4: 100 shuffles per star with deep transits, a null realisation, the hole
tier) took 8,517 task-seconds on the slice against 4,455: 2.37 task-hours per 1%. Whole sky: 222 task-hours = 111
VM-hours, **$7 to $14 of compute, $12 to $25 in all**, 7 to 9 hours at 32 regions at once. Alan approved the run on
3 December; the cap of $60 and the stop rules stand.

## Running total

| date | job | cost |
|---|---|---|
| 2026-12-03 | the three slice jobs above | under $0.50 |
| 2026-12-03 | `oddsky-h0028-slice-c`, third pass: run time 1,357 s, 2.37 task-hours | about $0.10 |
| 2026-12-03 19:44 to 2026-12-04 03:46 UTC | `oddsky-h0028-sky`: 1,788 regions, 33,470 files, 7.075 TB, 121,844,977,911 transits of 2,751,275,248 sources; 1,646,115,190 searched stars | run time 28,928 s (8 h 02 min); sum of task times 235.0 task-hours = 117.5 VM-hours at 2 tasks per VM, at most 16 VMs for 8 hours = 129 VM-hours: **$7 to $9** at $0.06 to $0.07 per spot VM-hour |
| | ESA's bucket during that run: 32 connections | 0 HTTP 429 in 33,470 downloads; 74 retries, 24 of them a failed size or MD5 check that passed on the second fetch |
| | outputs in the bucket (`runs/h0028/sky`) | 37.9 GB: $0.76 a month; the small tables (3.1 GB) were copied to this Mac: about $0.40 |
| **total for the hunt so far** | | **about $9 to $11, against a cap of $60** |
