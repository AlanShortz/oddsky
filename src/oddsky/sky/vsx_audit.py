"""Hunt H-0029: does Gaia DR4 see the period that VSX gives for a star? The rules of hunts/H-0029/PREREGISTRATION.md.

One function, `audit`, takes a star's Gaia DR4 G-band transits and a catalogued period and returns the statistics and a
verdict. Everything here is deterministic, uses numpy, scipy and astropy only, and is copied next to the cloud task.

The statistic is a K-harmonic Fourier fit. At a frequency f its fraction of variance explained, R2(f), turns into an
F statistic with 2K and N-2K-1 degrees of freedom. A catalogued period is tested over the frequency window its own
quoted precision allows (and at half and twice the period, the usual eclipsing-binary ambiguity); the p-value is
Bonferroni-corrected for the independent frequencies in those windows. The star's own best period comes from a
Lomb-Scargle search refined with the same harmonic fit, and its p-value is corrected for the whole search.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy import stats

K = 3                   # harmonics in the fit (7 parameters)
ERR_FLOOR = 0.003       # mag, added in quadrature to Gaia's per-transit error
MIN_POINTS = 20         # transits with a valid G
FMAX_DEFAULT = 20.0     # cycles per day searched (periods down to 0.05 d)
FMAX_CAP = 50.0         # never search faster than 0.02 d
OVERSAMPLE = 5          # Lomb-Scargle grid step 1/(OVERSAMPLE*T)
N_CAND = 12             # Lomb-Scargle peaks refined with the harmonic fit
REFINE_HALF = 1.0       # refine within +/- REFINE_HALF/T of a candidate
REFINE_STEP = 0.05      # in units of 1/T
WINDOW_STEP = 0.1       # grid inside a catalogued period's window, in units of 1/T
MAX_WINDOW = 50.0       # a window wider than this many 1/T is too imprecise to test
FAMILY = (0.5, 1.0, 2.0)    # multiples of the catalogued period tested (P/2, P, 2P)
ALIAS_WINDOW_POWER = 0.25   # a spectral-window power at least this high makes a frequency offset an alias

P_SEEN = 1e-3           # catalogued period detected
P_ABSENT = 0.1          # catalogued period not detected (in the light curve and after removing the best period)
P_STRONG = 1e-6         # the star's own best period is significant after the whole search
R2_STRONG = 0.25        # ... and explains at least a quarter of the variance
NOT_SEEN_AMP = 0.1      # mag (half the VSX amplitude): NOT_SEEN only for variables this large
VISIT_GAP = 1.0         # days: transits closer than this are one visit
PREFER_SHORT = 0.97     # in the search, P/2 or P/3 replaces P when its R2 is at least this fraction
DOMINANT = 0.7          # catalogued period confirmed outright if R2 there >= DOMINANT * R2 at the best period


@dataclass
class Result:
    n: int = 0
    baseline: float = float("nan")
    rms: float = float("nan")
    med_err: float = float("nan")
    fmax: float = float("nan")
    window_width: float = float("nan")     # in units of 1/T
    r2_cat: float = float("nan")
    p_cat: float = float("nan")
    f_cat: float = float("nan")            # where in the window(s) the fit is best
    k_cat: float = float("nan")            # which multiple of the catalogued period
    p_cat_resid: float = float("nan")      # after removing the best period's fit
    r2_best: float = float("nan")
    p_best: float = float("nan")
    f_best: float = float("nan")
    amp_best: float = float("nan")         # peak-to-peak of the harmonic model at the best period, mag
    best_in_family: bool = False
    best_alias_of_family: bool = False
    window_alias_power: float = float("nan")
    n_visits: int = 0
    daily_alias: int = 0                   # CONTRADICTED: catalogued = DR4 +/- this many cycles per day
    sampling_power: float = float("nan")   # the spectral window at the best frequency itself
    period_dr4: float = float("nan")       # refined period where the catalogue's is seen
    period_dr4_err: float = float("nan")
    expected_r2: float = float("nan")      # if the catalogued amplitude were there
    expected_p: float = float("nan")
    verdict: str = ""
    reason: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


def period_precision(period_text: str) -> float:
    """One unit in the last non-zero decimal place of the period as VSX prints it (generous on purpose)."""
    s = period_text.strip()
    if not s or "." not in s:
        return 1.0 if s else float("nan")
    dec = s.split(".", 1)[1].rstrip("0")
    return 10.0 ** (-len(dec)) if dec else 1.0


def clean(t: np.ndarray, flux: np.ndarray, flux_err: np.ndarray, zp: float = 25.6874) -> tuple:
    """Valid transits in magnitudes: finite, positive flux and error, and error under ten times the median."""
    t, f, e = (np.asarray(x, float) for x in (t, flux, flux_err))
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0)
    t, f, e = t[ok], f[ok], e[ok]
    if len(t):
        ok = e / f <= 10 * np.median(e / f)
        t, f, e = t[ok], f[ok], e[ok]
    mag = zp - 2.5 * np.log10(f)
    err = np.sqrt((1.0857 * e / f) ** 2 + ERR_FLOOR**2)
    o = np.argsort(t)
    return t[o], mag[o], err[o]


def _design(t: np.ndarray, freqs: np.ndarray) -> np.ndarray:
    ph = 2 * np.pi * np.outer(freqs, t)                       # (F, N)
    cols = [np.ones_like(ph)]
    for k in range(1, K + 1):
        cols += [np.cos(k * ph), np.sin(k * ph)]
    return np.stack(cols, axis=-1)                            # (F, N, 2K+1)


def harmonic_r2(t: np.ndarray, y: np.ndarray, w: np.ndarray, freqs: np.ndarray, chunk: int = 2048) -> np.ndarray:
    """Weighted R2 of the K-harmonic fit at each frequency."""
    freqs = np.atleast_1d(np.asarray(freqs, float))
    sw = np.sqrt(w)
    ybar = np.sum(w * y) / np.sum(w)
    chi0 = np.sum(w * (y - ybar) ** 2)
    out = np.empty(len(freqs))
    yw = y * sw
    for i in range(0, len(freqs), chunk):
        X = _design(t, freqs[i:i + chunk]) * sw[None, :, None]
        A = np.einsum("fnp,fnq->fpq", X, X)
        b = np.einsum("fnp,n->fp", X, yw)
        A += np.eye(A.shape[-1])[None] * 1e-12 * np.trace(A, axis1=1, axis2=2)[:, None, None]
        coef = np.linalg.solve(A, b[..., None])[..., 0]
        chi = np.sum(yw**2) - np.einsum("fp,fp->f", coef, b)
        out[i:i + chunk] = 1 - chi / chi0
    return np.clip(out, 0, 1)


def harmonic_model(t: np.ndarray, y: np.ndarray, w: np.ndarray, f: float, at: np.ndarray | None = None) -> np.ndarray:
    X = _design(t, np.array([f]))[0]
    sw = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return (_design(at if at is not None else t, np.array([f]))[0]) @ coef


def p_single(r2: np.ndarray | float, n: int) -> np.ndarray:
    d1, d2 = 2 * K, n - 2 * K - 1
    r2 = np.clip(np.asarray(r2, float), 0, 1 - 1e-15)
    F = (r2 / d1) / ((1 - r2) / d2)
    return stats.f.sf(F, d1, d2)


def window_power(t: np.ndarray, df: np.ndarray) -> np.ndarray:
    df = np.atleast_1d(df)
    z = np.exp(2j * np.pi * np.outer(df, t))
    return np.abs(z.mean(axis=1)) ** 2


def _peaks(power: np.ndarray, n: int, min_sep: int) -> np.ndarray:
    idx = np.flatnonzero((power[1:-1] > power[:-2]) & (power[1:-1] >= power[2:])) + 1
    idx = idx[np.argsort(power[idx])[::-1]]
    chosen: list[int] = []
    for i in idx:
        if all(abs(i - j) > min_sep for j in chosen):
            chosen.append(int(i))
        if len(chosen) == n:
            break
    return np.asarray(chosen, int)


def search(t: np.ndarray, y: np.ndarray, e: np.ndarray, fmax: float) -> tuple[float, float]:
    """The star's best frequency and its R2: Lomb-Scargle candidates (and their halves and doubles), refined."""
    from astropy.timeseries import LombScargle

    T = t[-1] - t[0]
    fmin = 2.0 / T
    df = 1.0 / (OVERSAMPLE * T)
    freq = np.arange(fmin, fmax, df)
    power = LombScargle(t, y, e).power(freq, method="fast", assume_regular_frequency=True)
    cand = freq[_peaks(power, N_CAND, OVERSAMPLE)]
    cand = np.unique(np.concatenate([cand, cand / 2, cand * 2]))
    cand = cand[(cand >= fmin) & (cand <= FMAX_CAP)]
    w = 1 / e**2
    offs = np.arange(-REFINE_HALF, REFINE_HALF + 1e-9, REFINE_STEP) / T
    grid = (cand[:, None] + offs[None, :]).ravel()
    grid = grid[grid > 0]
    r2 = harmonic_r2(t, y, w, grid)
    i = int(np.argmax(r2))
    f, best = float(grid[i]), float(r2[i])
    # a K-harmonic fit at f/2 contains the one at f, so the search leans to twice the period: take the shorter
    # period (f*2, then f*3) when it explains nearly as much (PREFER_SHORT of the best)
    for m in (2, 3):
        g = f * m + offs
        g = g[(g > 0) & (g <= FMAX_CAP)]
        if not len(g):
            continue
        r2m = harmonic_r2(t, y, w, g)
        j = int(np.argmax(r2m))
        if r2m[j] >= PREFER_SHORT * best:
            return float(g[j]), float(r2m[j])
    return f, best


def catalogue_windows(t: np.ndarray, period: float, precision: float) -> list[tuple[float, np.ndarray]]:
    T = t[-1] - t[0]
    out = []
    for k in FAMILY:
        p_lo, p_hi = (period - precision) * k, (period + precision) * k
        f_hi = 1 / p_lo if p_lo > 0 else np.inf
        f_lo = 1 / p_hi
        lo, hi = f_lo - 0.5 / T, f_hi + 0.5 / T
        out.append((k, np.arange(lo, hi + 1e-12, WINDOW_STEP / T)))
    return out


def test_period(t, y, w, windows, n) -> tuple[float, float, float, float]:
    """(p corrected for the windows, best R2, frequency, multiple) of the catalogued period."""
    T = t[-1] - t[0]
    best = (0.0, np.nan, np.nan)
    m_eff = 0.0
    for k, grid in windows:
        m_eff += max(1.0, (grid[-1] - grid[0]) * T)
        r2 = harmonic_r2(t, y, w, grid)
        i = int(np.argmax(r2))
        if r2[i] > best[0]:
            best = (float(r2[i]), float(grid[i]), k)
    p = float(min(1.0, p_single(best[0], n) * m_eff))
    return p, best[0], best[1], best[2]


def audit(t, flux, flux_err, period: float, period_text: str, amplitude: float = np.nan,
          zp: float = 25.6874) -> Result:
    """The verdict on one catalogued period for one star. Neighbours are judged by the caller (MISIDENTIFIED)."""
    r = Result()
    t, y, e = clean(t, flux, flux_err, zp)
    r.n = n = len(t)
    if n < MIN_POINTS:
        r.verdict, r.reason = "UNTESTABLE", f"{n} valid transits"
        return r
    T = r.baseline = float(t[-1] - t[0])
    w = 1 / e**2
    r.rms = float(np.sqrt(np.average((y - np.average(y, weights=w)) ** 2, weights=w)))
    r.med_err = float(np.median(e))
    if not np.isfinite(period) or period <= 0:
        r.verdict, r.reason = "UNTESTABLE", "no period"
        return r
    if period < 1 / FMAX_CAP or period > T / 2:
        r.verdict, r.reason = "UNTESTABLE", f"period outside {1 / FMAX_CAP:.2f} d to T/2 = {T / 2:.0f} d"
        return r
    prec = period_precision(period_text)
    windows = catalogue_windows(t, period, prec)
    r.window_width = float((windows[1][1][-1] - windows[1][1][0]) * T)
    if r.window_width > MAX_WINDOW:
        r.verdict, r.reason = "UNTESTABLE", f"period quoted to {prec:g} d: window {r.window_width:.0f}/T"
        return r

    r.fmax = fmax = float(min(FMAX_CAP, max(FMAX_DEFAULT, 2.5 / period)))
    r.p_cat, r.r2_cat, r.f_cat, r.k_cat = test_period(t, y, w, windows, n)
    r.f_best, r.r2_best = search(t, y, e, fmax)
    if r.r2_cat > r.r2_best:      # the catalogue's window held a better fit than the search found
        r.f_best, r.r2_best = r.f_cat, r.r2_cat
    m_search = (fmax - 2.0 / T) * T * 3      # independent frequencies, times the halves and doubles
    # Gaia's transits come in visits (two fields of view 106.5 min apart, sometimes several 6-h spins) that share
    # calibration errors, so the star's own period is judged with one degree of freedom per visit, not per transit
    r.n_visits = n_vis = int(1 + np.sum(np.diff(t) > VISIT_GAP))
    r.p_best = float(min(1.0, p_single(r.r2_best, max(n_vis, 2 * K + 2)) * m_search))
    r.sampling_power = float(window_power(t, np.array([r.f_best]))[0])
    model = harmonic_model(t, y, w, r.f_best)
    grid = np.linspace(0, 1 / r.f_best, 200)
    curve = harmonic_model(t, y, w, r.f_best, at=grid + t[0])
    r.amp_best = float(curve.max() - curve.min())

    # is the best frequency the catalogued one (or a multiple), or a window alias of it?
    tol = 1.0 / T
    r.best_in_family = any(grid_[0] - tol <= r.f_best <= grid_[-1] + tol for _, grid_ in windows)
    fam = np.array([1 / (period * k) for k in FAMILY])
    offs = np.abs(r.f_best - fam)
    wp = window_power(t, offs)
    r.window_alias_power = float(wp.max())
    r.best_alias_of_family = bool(not r.best_in_family and wp.max() >= ALIAS_WINDOW_POWER)

    # the catalogued period with the best period's signal removed (a secondary period)
    if not r.best_in_family:
        r.p_cat_resid = test_period(t, y - model, w, windows, n)[0]

    # what the catalogued amplitude would give, if it were there (a sinusoid of that peak-to-peak)
    if np.isfinite(amplitude) and amplitude > 0:
        s = amplitude**2 / 8
        # the noise is Gaia's error or the light curve's own robust scatter, whichever is larger
        noise = max(float(np.median(e)), 1.4826 * float(np.median(np.abs(y - np.median(y))))) ** 2
        r.expected_r2 = s / (s + noise)
        n_vis = int(1 + np.sum(np.diff(t) > VISIT_GAP))
        r.expected_p = float(min(1.0, p_single(r.expected_r2, max(n_vis, 2 * K + 2)) * max(1.0, r.window_width) * len(FAMILY)))

    strong = r.p_best < P_STRONG and r.r2_best >= R2_STRONG
    # Seen: in the light curve when the best period is the catalogued one (or nearly as strong); otherwise in what is
    # left after the best period's fit is removed, because a strong signal leaks into every other frequency.
    if r.p_cat < P_SEEN and (r.best_in_family or r.r2_cat >= DOMINANT * r.r2_best):
        r.verdict, r.reason = "CONFIRMED", "the catalogued period is DR4's strongest (or within 70% of it)"
    elif not r.best_in_family and r.p_cat_resid < P_SEEN:
        r.verdict, r.reason = "CONFIRMED_SECONDARY", "seen after removing a stronger DR4 period"
    if r.verdict:
        r.period_dr4 = 1 / r.f_cat
        resid = y - harmonic_model(t, y, w, r.f_cat)
        amp = max(float(np.ptp(harmonic_model(t, y, w, r.f_cat, at=grid + t[0]))), 1e-6)
        # frequency error of a sinusoid fit (Montgomery & O'Donoghue 1999), with the fit's own residual scatter
        sig_f = np.sqrt(6.0 / n) * np.std(resid) / (np.pi * T * amp / 2)
        r.period_dr4_err = float(sig_f / r.f_cat**2)
        return r
    absent = r.p_cat_resid > P_ABSENT if not r.best_in_family else r.p_cat > P_ABSENT
    if absent and strong and not r.best_in_family:
        if r.sampling_power >= ALIAS_WINDOW_POWER:
            r.verdict, r.reason = "INSTRUMENTAL", "DR4's strongest period is a frequency of Gaia's own sampling"
        elif r.best_alias_of_family:
            r.verdict, r.reason = "ALIAS", "DR4's period is a spectral-window alias of the catalogued one"
        else:
            r.verdict, r.reason = "CONTRADICTED", "DR4 has a strong period and nothing at the catalogued one"
            # the classic ground-based mistake: the catalogued frequency is DR4's plus or minus a whole number of
            # cycles per day (or per sidereal day); Gaia, in space, has no daily alias
            for k_fam in FAMILY:
                d = r.f_best - 1 / (period * k_fam)
                for day in (1.0, 1.0027379):
                    j = round(d / day)
                    if j != 0 and abs(j) <= 3 and abs(d - j * day) < 2.0 / T:
                        r.daily_alias = int(j)
        return r
    if r.p_cat > P_ABSENT and not strong:
        if np.isfinite(r.expected_p) and r.expected_p < P_STRONG and amplitude >= NOT_SEEN_AMP:
            r.verdict, r.reason = "NOT_SEEN", "the catalogued amplitude would be obvious and no period is there"
        else:
            r.verdict, r.reason = "UNTESTABLE", "no period in DR4, and the catalogued amplitude (if any) does not require one"
        return r
    r.verdict, r.reason = "INCONCLUSIVE", "between the thresholds"
    return r
