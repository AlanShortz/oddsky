# H-0029 cloud cost

Project `oddsky-sky-br3c3`. Figures are computed from job durations and list prices (n2d spot about $0.015 per vCPU-hour,
standard storage $0.02 per GB-month); the billing export was not read. Cap set in the prediction document: $60.

| job | what | measured |
|---|---|---|
| local | VSX from the CfA VizieR mirror (72 requests); the pilot region | $0 |
| `oddsky-h0029-extract` | pass 1: 1,788 regions, GaiaSource + EpochPhotometry streamed from ESA's CDN, 40 at a time | 107 task-hours on n2d-standard-4 spot (2 tasks per VM: 54 VM-hours), 7.655 TB from ESA with 0 HTTP 429, 0 retries, 0 checksum failures: **about $3** |
| `oddsky-h0029-audit-*` | pass 2: every matched entry, plants and noise series judged | 73 task-hours of 2 vCPU on n2d-standard-16 spot in us-west1, us-central1 and us-west2 (2,467 tasks), plus about 10 minutes of a first submission cancelled for thread oversubscription; match, split and results on one n2d-highmem-8 for about 1.5 hours: **about $3** |
| outputs | light curves of the matched stars and their neighbours, verdicts | 55 GB in the bucket (light curves of 19.3 million stars, verdicts): **about $1.10 a month**; the 0.46 GB full table is also a GitHub release asset |

**Total: about $7, against a cap of $60.** Estimated from durations and list prices, not read from the billing export.
