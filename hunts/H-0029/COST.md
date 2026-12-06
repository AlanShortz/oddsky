# H-0029 cloud cost

Project `oddsky-sky-br3c3`. Figures are computed from job durations and list prices (n2d spot about $0.015 per vCPU-hour,
standard storage $0.02 per GB-month); the billing export was not read. Cap set in the prediction document: $60.

| job | what | measured |
|---|---|---|
| local | VSX from the CfA VizieR mirror (72 requests); the pilot region | $0 |
| `oddsky-h0029-extract` | pass 1: 1,788 regions, GaiaSource + EpochPhotometry streamed from ESA's CDN, 40 at a time | COST_EXTRACT |
| `oddsky-h0029-audit-*` | pass 2: every matched entry, plants and noise series judged | COST_AUDIT |
| outputs | light curves of the matched stars and their neighbours, verdicts | COST_STORAGE |
