"""Is the star a close binary? Gaia DR4 epoch radial velocities, fetched 2026-12-02 (DataLink EPOCH_PARAMETERS_RVS_SINGLE;
EPOCH_PARAMETERS_RVS_DOUBLE returned no rows). From the repo root:

    uv run python docs/papers/rnaas_os0014/checks/epoch_rv.py

Asks three things: is the scatter more than the quoted errors allow; is there a period; and how large a circular orbit
could hide in these 14 velocities at the periods TESS suggests.
"""
import numpy as np
import pandas as pd
from scipy import stats

d = pd.read_csv("docs/papers/rnaas_os0014/data/gaia_dr4_epoch_rv.csv", dtype={"source_id": "int64", "transit_id": "int64"})
d = d[d.rv_validity_flag].sort_values("obs_time_rv")
d["mjd"] = d.obs_time_rv + 55197.0
t, v, e = d.mjd.values, d.radial_velocity.values, d.radial_velocity_error.values
print(d[["mjd", "radial_velocity", "radial_velocity_error", "rv_outlier_probability", "grvs_mag"]].round(2).to_string(index=False))


def const_fit(v, e):
    w = 1 / e ** 2
    m = (w * v).sum() / w.sum()
    return m, (((v - m) / e) ** 2).sum()


for label, keep in (("all 14", np.ones(len(d), bool)), ("without the transit inside the 2017 ingress", ~d.mjd.between(57831, 57933).values)):
    m, chi2 = const_fit(v[keep], e[keep])
    dof = keep.sum() - 1
    print(f"\n{label}: weighted mean {m:+.1f} km/s, chi2 = {chi2:.1f} for {dof} dof, p = {stats.chi2.sf(chi2, dof):.3f}; "
          f"range {v[keep].max() - v[keep].min():.0f} km/s, median error {np.median(e[keep]):.1f} km/s")

# what peak-to-peak range do 7 and 14 constant-velocity transits with these errors give?
rng = np.random.default_rng(14)
sim = rng.normal(0, e, size=(20000, len(e)))
print(f"\na constant star with these errors: range of 14 transits has median {np.median(np.ptp(sim, axis=1)):.0f} km/s "
      f"(observed {np.ptp(v):.0f}); range of a random 7 has median {np.median(np.ptp(sim[:, :7], axis=1)):.0f} (DR3 quoted 51)")

# circular orbits: best sinusoid over a period grid, and the largest K the data allow at the TESS periods
keep = ~d.mjd.between(57831, 57933).values
tt, vv, ee = t[keep], v[keep], e[keep]
_, chi0 = const_fit(vv, ee)


def sin_fit(P):
    A = np.column_stack([np.ones_like(tt), np.sin(2 * np.pi * tt / P), np.cos(2 * np.pi * tt / P)]) / ee[:, None]
    coef, *_ = np.linalg.lstsq(A, vv / ee, rcond=None)
    cov = np.linalg.inv(A.T @ A)
    return np.hypot(coef[1], coef[2]), ((A @ coef - vv / ee) ** 2).sum(), cov


periods = np.exp(np.linspace(np.log(0.3), np.log(50), 40000))
res = np.array([sin_fit(P)[:2] for P in periods])
best = res[:, 1].argmin()
print(f"\nbest sinusoid, 0.3-50 d: P = {periods[best]:.3f} d, K = {res[best, 0]:.0f} km/s, chi2 {res[best, 1]:.1f} against {chi0:.1f} for a constant")
# how often does pure noise do as well?
drop = []
for _ in range(300):
    fake = rng.normal(0, ee)
    c0 = const_fit(fake, ee)[1]
    best_f = min(((np.column_stack([np.ones_like(tt), np.sin(2 * np.pi * tt / P), np.cos(2 * np.pi * tt / P)]) / ee[:, None]) @
                  np.linalg.lstsq(np.column_stack([np.ones_like(tt), np.sin(2 * np.pi * tt / P), np.cos(2 * np.pi * tt / P)]) / ee[:, None], fake / ee, rcond=None)[0]
                  - fake / ee).__pow__(2).sum() for P in periods[::40])
    drop.append(c0 - best_f)
print(f"noise alone lowers chi2 by a median of {np.median(drop):.1f} (95th percentile {np.percentile(drop, 95):.1f}) on a 40x coarser grid; the data: {chi0 - res[best, 1]:.1f}")

print("\nlargest circular-orbit K still allowed (the K at which chi2 rises by 9 over the constant fit, taken over phase):")
for lo, hi in ((1.75, 2.05), (3.5, 4.1), (0.5, 10.0)):
    sel = (periods >= lo) & (periods <= hi)
    kmax = 0
    for P in periods[sel][::8]:
        for K in np.arange(2, 80, 1.0):
            # best phase for this K: minimise chi2 over phase and mean
            ph = np.linspace(0, 2 * np.pi, 72, endpoint=False)
            model = K * np.sin(2 * np.pi * tt[None, :] / P + ph[:, None])
            w = 1 / ee ** 2
            off = ((vv - model) * w).sum(1) / w.sum()
            chi = ((((vv - model) - off[:, None]) / ee) ** 2).sum(1).min()
            if chi <= chi0 + 9:
                kmax = max(kmax, K)
    print(f"  P = {lo}-{hi} d: K up to {kmax:.0f} km/s")
