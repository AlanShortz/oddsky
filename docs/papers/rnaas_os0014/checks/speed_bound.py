"""How slowly can anything cross the star and still dim it as fast as Gaia saw? Run from the repo root:

    uv run python docs/papers/rnaas_os0014/checks/speed_bound.py

The two Gaia DR4 ingress transits are 4.23 hr apart and the star dims from 77.6% to 60.9% of normal in G.

Claim. Let a screen of transmission T(p) in [0, 1], of ANY shape, move rigidly across the sky by a displacement d
between two looks at a star whose surface brightness is I(p). The dimming between the looks is

    dF = integral I(p) [T(p) - T(p - d)] dp = integral T(q) [I(q) - I(q + d)] dq  <=  integral max(0, I(q) - I(q + d)) dq,

because 0 <= T <= 1. The right-hand side depends only on the star and on d: it is the light in the part of the disc
that the shifted disc does not out-shine. For a uniform disc it is the lune between two circles a distance d apart.
So the bound needs no straight edge and no monotonic opacity: clumps, holes, curved or ragged edges all obey it. It
needs a rigid screen (one that does not change shape or opacity in 4.2 hr) moving at one velocity.

This script (1) evaluates the bound for uniform and limb-darkened discs and solves it for the least displacement, hence
speed, that the Gaia pair allows; (2) evaluates the simpler straight-edge bound used in the note; (3) tries to break
the general bound with 4,000 random screens (blobs, stripes, gradients, holes).
"""
import numpy as np
import pandas as pd

R_SUN_KM, AU_KM, GM_SUN = 6.957e5, 1.495979e8, 1.32712e11
N = 1201                                    # pixels across a box 2.4 stellar diameters wide
half = 2.4
x = np.linspace(-half, half, N)             # in stellar radii
px = x[1] - x[0]
X, Y = np.meshgrid(x, x)


def disc(u):
    r2 = X ** 2 + Y ** 2
    img = np.where(r2 < 1, 1 - u * (1 - np.sqrt(np.clip(1 - r2, 0, 1))), 0.0)
    return img / img.sum()


def shifted(img, k):                        # the image moved k pixels along +x
    out = np.zeros_like(img)
    if k == 0:
        return img.copy()
    out[:, k:] = img[:, :-k]
    return out


def general_bound(img, k):                  # integral of max(0, I(q) - I(q + d)), d = k pixels
    return np.clip(img - shifted(img, -k) if False else img - np.roll(img, -k, axis=1), 0, None).sum()


def straight_edge_bound(img, k):            # the brightest strips of total width d
    strip = np.sort(img.sum(0))[::-1]
    return strip[:k].sum()


g = pd.read_csv("docs/papers/rnaas_os0014/data/gaia_dr4_epoch_photometry.csv")
g["mjd"] = g.g_obs_time + 55197.0
base = g[g.mjd < 57800].g_mag.median()
ing = g[g.mjd.between(57831, 57834)].sort_values("mjd")
flux = 10 ** (-0.4 * (ing.g_mag.values - base))
err = flux / ing.g_flux_over_error.values
dF = flux[0] - flux[1]
dt = (ing.mjd.values[1] - ing.mjd.values[0]) * 86400
print(f"Gaia: {100 * flux[0]:.1f}% -> {100 * flux[1]:.1f}% of normal in {dt / 3600:.2f} hr; dF = {dF:.4f} +/- {np.hypot(*err):.4f}")
bp = 10 ** (-0.4 * (ing.bp_mag.values - g[g.mjd < 57800].bp_mag.median()))
print(f"BP:   {100 * bp[0]:.1f}% -> {100 * bp[1]:.1f}% (an independent instrument on the same two transits)")

print("\nleast displacement in 4.23 hr, in stellar radii, and the speed it implies")
rows = []
for u in (0.0, 0.5, 0.6, 0.7):
    img = disc(u)
    for name, f in (("any rigid screen", general_bound), ("straight edge", straight_edge_bound)):
        k = next(k for k in range(1, N) if f(img, k) >= dF)
        d = k * px
        for r in (1.1, 1.2):
            rows.append((u, name, r, d, d * r * R_SUN_KM / dt))
t = pd.DataFrame(rows, columns=["limb_u", "screen", "R_sun", "d_radii", "v_km_s"])
print(t.pivot_table(index=["limb_u", "screen"], columns="R_sun", values="v_km_s").round(1).to_string())
vmin = t.v_km_s.min()
print(f"\nlowest speed over all cases: {vmin:.1f} km/s")
print(f"size if the star is covered 72 d at that speed: {vmin * 72 * 86400 / AU_KM:.2f} AU")
a = GM_SUN * 1.1 / vmin ** 2 / AU_KM
print(f"circular orbit at that speed round 1.1 Msun: a = {a:.1f} AU, P = {np.sqrt(a ** 3 / 1.1):.1f} yr")

# ---- try to break the general bound
rng = np.random.default_rng(14)
img = disc(0.6)
worst = 0.0
for trial in range(4000):
    kind = trial % 4
    T = np.ones((N, N))
    if kind == 0:                                           # opaque or grey blobs of random size
        for _ in range(rng.integers(1, 40)):
            cx, cy, rad = rng.uniform(-2, 2), rng.uniform(-1.2, 1.2), rng.uniform(0.02, 1.5)
            T[(X - cx) ** 2 + (Y - cy) ** 2 < rad ** 2] = rng.choice([0.0, rng.uniform(0, 1)])
    elif kind == 1:                                         # stripes at a random angle, random duty cycle
        th, per = rng.uniform(0, np.pi), rng.uniform(0.02, 2.0)
        T = ((X * np.cos(th) + Y * np.sin(th) + rng.uniform(0, per)) % per > per * rng.uniform(0.1, 0.9)).astype(float)
    elif kind == 2:                                         # an edge with a random curved or ragged outline
        edge = rng.uniform(-1, 1) + sum(rng.normal(0, 0.3 / (m + 1)) * np.sin(m * Y * rng.uniform(1, 6) + rng.uniform(0, 6)) for m in range(6))
        T = np.clip((X - edge) / rng.uniform(1e-3, 1.0), 0, 1)
    else:                                                   # an opaque sheet with holes
        T = np.zeros((N, N))
        for _ in range(rng.integers(1, 30)):
            cx, cy, rad = rng.uniform(-2, 2), rng.uniform(-1.2, 1.2), rng.uniform(0.02, 0.8)
            T[(X - cx) ** 2 + (Y - cy) ** 2 < rad ** 2] = 1.0
    k = int(rng.integers(1, 200))
    drop = (img * T).sum() - (img * np.roll(T, k, axis=1)).sum()      # the screen moves k pixels along +x
    bound = general_bound(img, k)
    worst = max(worst, drop / bound)
    assert drop <= bound * (1 + 1e-9), (trial, drop, bound)
print(f"\n4,000 random screens: none dims the star faster than the bound; the closest reaches {100 * worst:.1f}% of it")

# ---- the assumptions
# (a) the radius. Gaia DR3: G = 12.455, parallax 2.347 mas (GSP-Phot distance 418 pc), A_G = 0.169, Teff = 6007 K.
G, AG, TEFF = 12.455, 0.169, 6007.0
print("\nradius from luminosity (bolometric correction in G of +0.05 +/- 0.05 at this temperature):")
for dist in (418.3, 426.0):
    mbol = G - 5 * np.log10(dist / 10) - AG + 0.05
    lum = 10 ** (0.4 * (4.74 - mbol))
    print(f"  d = {dist:.0f} pc: L = {lum:.2f} Lsun, R = {np.sqrt(lum) / (TEFF / 5772) ** 2:.2f} Rsun")
print("  two equal stars instead of one: each has half the light and R smaller by sqrt(2), and the speed limit falls by the same factor")

# (b) the star's own motion. The bound is on the RELATIVE speed of star and screen. Gaia DR3 gives this star a robust
# radial-velocity amplitude of 51 km/s (7 transits, 4 deblended) and TESS shows a 1.8-2.0 d signal. If both are an orbit:
K = 51 / 2
for P in (1.8, 2.0, 3.6, 4.0):                             # days; twice the photometric period if the signal is ellipsoidal
    a1 = K * P * 86400 / (2 * np.pi)
    print(f"  K = {K:.0f} km/s, P = {P} d: the star moves at up to {K:.0f}/sin(i) km/s on an orbit of radius {a1 / R_SUN_KM:.1f}/sin(i) Rsun")
print("  that is enough to supply 12 km/s by itself, so the occulter's own speed is then not bounded by the Gaia pair")
