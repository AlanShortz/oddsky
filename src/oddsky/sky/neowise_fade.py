"""Stars that went dark in NEOWISE: the detection statistic of hunt H-0025, on arrays.

A star's NEOWISE record is a set of single exposures ("frames") grouped into visits of about a day, one every six
months. This module turns frames into per-star, per-epoch arrays and looks for one block of consecutive epochs in
which the star is strongly fainter in both W1 and W2, or is not detected at all although its neighbours are, with
quiet epochs before and after.

Two lessons of earlier hunts are built in. H-0016 found that a third of one-visit "fades" taken from visit medians
were carried by a minority of bad frames, so the depth of a visit is measured at its bright side: the k-th brightest
good frame with k = 1 + floor(0.2 (n - 1)), which is deep only if at least four fifths of the frames are deep. And a
star that is 99% occulted is not fainter in the catalogue, it is missing from it, so an epoch with no usable frame
counts ("dark") when the six nearest bright stars were all well covered and no frame of any quality shows the star
near its normal brightness.

The file imports only numpy and pandas (scipy inside one function), so that the same code runs on a cloud worker
(infra/gcp/neowise_fade_job.py), on stored frames, and under injection (oddsky.analysis.injection).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
IntArray = NDArray[np.int64]

VISIT_GAP = 30.0  # days: frames closer than this belong to one epoch
SURVEY_START, SURVEY_END = 56640.0, 60523.0  # MJD of the NEOWISE reactivation survey, 2013-12-13 to 2024-08-01


@dataclass(frozen=True)
class FadeCuts:
    """Every threshold of the search. The defaults are the preregistered values of H-0025."""

    w1_bright: float = 8.0          # baseline W1 must be fainter than this (saturation)
    w1_faint: float = 13.5          # and not fainter than this
    w2_bright: float = 7.0
    min_frames: int = 4             # good frames per band for an epoch to be "measured"
    min_measured: int = 12          # measured epochs for a star to be searched
    min_typical_frames: int = 6     # mean good W1 frames over the quiet epochs; also what a neighbour needs
    max_unmeasured: int = 2         # expected epochs where the star is seen but not measurable
    max_multi_frac: float = 0.05    # share of frames with more than one AllWISE source within 3 arcsec
    quiet_mag: float = 0.2          # an epoch is quiet within max(quiet_mag, quiet_sigma * scatter) in both bands
    quiet_sigma: float = 4.0
    down_w1: float = 0.5            # a "down" epoch is fainter at its bright side by at least this in W1
    down_w2: float = 0.25           # and by this in W2
    down_sigma: float = 6.0
    seen_margin: float = 0.75       # a frame within this of the baseline (SNR >= seen_snr) means the star was seen
    seen_snr: float = 3.0
    scatter_floor: float = 0.02
    max_block: int = 6              # the event block spans at most this many epochs
    min_quiet: int = 10             # quiet epochs in all
    min_quiet_side: int = 3         # quiet epochs before the block, and after it
    bright_quantile: float = 0.2


CUTS = FadeCuts()


@dataclass
class VisitArrays:
    """Per-star, per-epoch summaries, each of shape (stars, epochs). NaN or 0 where there is no frame."""

    t: FloatArray       # median time of the star's frames in the epoch
    n1: IntArray        # good W1 frames
    n2: IntArray
    m1: FloatArray      # median W1 of the good frames
    m2: FloatArray
    b1: FloatArray      # bright-side level: the k-th brightest good frame
    b2: FloatArray
    f1: FloatArray      # faint-side level (the mirror of b1, for the sign-flip control)
    f2: FloatArray
    a1: FloatArray      # brightest W1 of any frame with SNR >= seen_snr, whatever its flags
    a2: FloatArray
    nbx: BoolArray      # any frame fitted with more than one component


def epoch_bounds(times: FloatArray, gap: float = VISIT_GAP) -> FloatArray:
    """Edges that split a set of frame times into epochs: midpoints of every gap longer than `gap` days.

    `np.searchsorted(edges, t)` then gives the epoch index of a time; there are len(edges) + 1 epochs.
    """
    t = np.sort(np.asarray(times, dtype="float64"))
    if t.size == 0:
        return np.empty(0)
    step = np.diff(t)
    cut = np.nonzero(step > gap)[0]
    return (t[cut] + t[cut + 1]) / 2.0


def _order_stat(key: IntArray, val: FloatArray, n_cells: int, q: float) -> FloatArray:
    """For each cell, the element of rank floor(q (n - 1)) of its values (ascending); NaN for empty cells."""
    out = np.full(n_cells, np.nan)
    if key.size == 0:
        return out
    order = np.lexsort((val, key))
    k, v = key[order], val[order]
    start = np.r_[0, np.nonzero(np.diff(k))[0] + 1]
    n = np.diff(np.r_[start, k.size])
    out[k[start]] = v[start + np.floor(q * (n - 1) + 1e-9).astype(np.int64)]
    return out


def _median(key: IntArray, val: FloatArray, n_cells: int) -> FloatArray:
    out = np.full(n_cells, np.nan)
    if key.size == 0:
        return out
    order = np.lexsort((val, key))
    k, v = key[order], val[order]
    start = np.r_[0, np.nonzero(np.diff(k))[0] + 1]
    n = np.diff(np.r_[start, k.size])
    out[k[start]] = (v[start + (n - 1) // 2] + v[start + n // 2]) / 2.0
    return out


def visit_arrays(frames: pd.DataFrame, n_stars: int, n_epochs: int, cuts: FadeCuts = CUTS) -> VisitArrays:
    """Collapse frames to (star, epoch) arrays.

    `frames` needs: `star` (row index 0..n_stars-1), `ep` (epoch index), `mjd`, `w1`, `w2` (mag, NaN if none),
    `s1`, `s2` (signal to noise), `g1`, `g2` (the frame passes the quality cuts in that band), `nbx` (bool).
    """
    key = frames["star"].to_numpy(dtype=np.int64) * n_epochs + frames["ep"].to_numpy(dtype=np.int64)
    n_cells = n_stars * n_epochs
    shape = (n_stars, n_epochs)
    out: dict[str, np.ndarray] = {"t": _median(key, frames["mjd"].to_numpy(dtype="float64"), n_cells).reshape(shape)}
    for b in ("1", "2"):
        w = frames[f"w{b}"].to_numpy(dtype="float64")
        s = np.nan_to_num(frames[f"s{b}"].to_numpy(dtype="float64"), nan=0.0)
        good = frames[f"g{b}"].to_numpy(dtype=bool) & np.isfinite(w) & (s >= cuts.seen_snr)
        kg, wg = key[good], w[good]
        out[f"n{b}"] = np.bincount(kg, minlength=n_cells).astype(np.int64).reshape(shape)
        out[f"m{b}"] = _median(kg, wg, n_cells).reshape(shape)
        out[f"b{b}"] = _order_stat(kg, wg, n_cells, cuts.bright_quantile).reshape(shape)
        out[f"f{b}"] = _order_stat(kg, wg, n_cells, 1.0 - cuts.bright_quantile).reshape(shape)
        seen = np.isfinite(w) & (s >= cuts.seen_snr)
        out[f"a{b}"] = _order_stat(key[seen], w[seen], n_cells, 0.0).reshape(shape)
    nbx = np.zeros(n_cells, dtype=bool)
    nbx[key[frames["nbx"].to_numpy(dtype=bool)]] = True
    return VisitArrays(nbx=nbx.reshape(shape), **out)  # type: ignore[arg-type]


def expected_epochs(ra: FloatArray, dec: FloatArray, is_ref: BoolArray, va: VisitArrays, cuts: FadeCuts = CUTS,
                    k: int = 6, max_sep_arcmin: float = 15.0) -> BoolArray:
    """Where a star should have been measured: its `k` nearest reference stars all were, with frames to spare.

    A reference star is a bright, well-observed one (the caller chooses). An epoch is expected for a star when each
    of its k nearest reference stars (itself excluded) has at least `min_typical_frames` good frames in both bands
    there, and the k-th lies within `max_sep_arcmin`. NEOWISE coverage tapers by one frame per ~4 arcmin at the edge
    of an interrupted scan, so neighbours with frames to spare mean the star itself was covered.
    """
    from scipy.spatial import cKDTree

    n_stars, n_epochs = va.n1.shape
    ref = np.nonzero(is_ref)[0]
    if ref.size <= k:
        return np.zeros((n_stars, n_epochs), dtype=bool)
    r, d = np.radians(ra), np.radians(dec)
    xyz = np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
    dist, idx = cKDTree(xyz[ref]).query(xyz, k=k + 1)
    nbr = ref[idx]
    own = nbr[:, 0] == np.arange(n_stars)          # a reference star finds itself first
    pick = np.where(own[:, None], nbr[:, 1:], nbr[:, :k])
    far = np.where(own, dist[:, k], dist[:, k - 1])
    covered = (va.n1 >= cuts.min_typical_frames) & (va.n2 >= cuts.min_typical_frames)
    ok = covered[pick].all(axis=1)
    near = 2 * np.arcsin(np.clip(far / 2, 0, 1)) <= np.radians(max_sep_arcmin / 60.0)
    return ok & near[:, None]


def _baseline(m: FloatArray, mask: BoolArray, floor: float) -> tuple[FloatArray, FloatArray]:
    x = np.where(mask, m, np.nan)
    with np.errstate(all="ignore"):
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(x, axis=1)
            sig = 1.4826 * np.nanmedian(np.abs(x - med[:, None]), axis=1)
    return med, np.maximum(sig, floor)


def detect(va: VisitArrays, expected: BoolArray, multi_frac: FloatArray, cuts: FadeCuts = CUTS,
           mirror: bool = False, epoch_t: FloatArray | None = None) -> pd.DataFrame:
    """One row per star: is it in the searched set (`parent`), and does it hold one dark block (`event`)?

    `epoch_t` (one time per epoch) dates an epoch in which the star has no frame at all.

    `mirror=True` runs the sign-flip control: the same rule for brightenings (bright and faint side exchanged, no
    dark channel), which no occultation can produce.
    """
    n_stars, n_epochs = va.n1.shape
    measured = (va.n1 >= cuts.min_frames) & (va.n2 >= cuts.min_frames)
    with np.errstate(invalid="ignore"):
        med1, s1 = _baseline(va.m1, measured, cuts.scatter_floor)
        med2, s2 = _baseline(va.m2, measured, cuts.scatter_floor)
        loud = measured & ((np.abs(va.m1 - med1[:, None]) > np.maximum(cuts.quiet_mag, cuts.quiet_sigma * s1)[:, None])
                           | (np.abs(va.m2 - med2[:, None]) > np.maximum(cuts.quiet_mag, cuts.quiet_sigma * s2)[:, None]))
        base1, q1 = _baseline(va.m1, measured & ~loud, cuts.scatter_floor)
        base2, q2 = _baseline(va.m2, measured & ~loud, cuts.scatter_floor)
        d1, d2 = va.m1 - base1[:, None], va.m2 - base2[:, None]
        tol1 = np.maximum(cuts.quiet_mag, cuts.quiet_sigma * q1)[:, None]
        tol2 = np.maximum(cuts.quiet_mag, cuts.quiet_sigma * q2)[:, None]
        quiet = measured & (np.abs(d1) <= tol1) & (np.abs(d2) <= tol2)
        thr1 = np.maximum(cuts.down_w1, cuts.down_sigma * q1)[:, None]
        thr2 = np.maximum(cuts.down_w2, cuts.down_sigma * q2)[:, None]
        if mirror:
            e1, e2 = base1[:, None] - va.f1, base2[:, None] - va.f2
            dark = np.zeros_like(measured)
        else:
            e1, e2 = va.b1 - base1[:, None], va.b2 - base2[:, None]
            seen = (va.a1 < base1[:, None] + cuts.seen_margin) | (va.a2 < base2[:, None] + cuts.seen_margin)
            dark = expected & ~measured & ~seen & ~va.nbx
        down = measured & (e1 >= thr1) & (e2 >= thr2)
        other = measured & ~quiet & ~down
        sgn = -1.0 if mirror else 1.0
        shoulder_bad = other & ~((sgn * d1 > 0) & (sgn * d2 > -tol2))
    unmeasured = expected & ~measured & ~dark
    hit = down | dark
    act = hit | other
    any_act = act.any(axis=1)
    first = np.where(any_act, act.argmax(axis=1), 0)
    last = np.where(any_act, n_epochs - 1 - act[:, ::-1].argmax(axis=1), -1)
    col = np.arange(n_epochs)[None, :]
    inside = (col >= first[:, None]) & (col <= last[:, None])
    n_quiet = quiet.sum(axis=1)
    q_before = (quiet & (col < first[:, None])).sum(axis=1)
    q_after = (quiet & (col > last[:, None])).sum(axis=1)
    typical = np.where(quiet, va.n1, 0).sum(axis=1) / np.maximum(n_quiet, 1)  # mean good frames over quiet epochs
    with np.errstate(invalid="ignore"):
        parent = ((base1 > cuts.w1_bright) & (base1 <= cuts.w1_faint) & (base2 > cuts.w2_bright)
                  & (measured.sum(axis=1) >= cuts.min_measured) & (typical >= cuts.min_typical_frames)
                  & (unmeasured.sum(axis=1) <= cuts.max_unmeasured) & (np.asarray(multi_frac) <= cuts.max_multi_frac))
    event = (parent & hit.any(axis=1) & (last - first + 1 <= cuts.max_block) & ~shoulder_bad.any(axis=1)
             & ~(quiet & inside).any(axis=1) & (n_quiet >= cuts.min_quiet)
             & (q_before >= cuts.min_quiet_side) & (q_after >= cuts.min_quiet_side))
    # summaries of the block (meaningful where `event`)
    e1h = np.where(down, e1, -np.inf)
    j = e1h.argmax(axis=1)
    rows = np.arange(n_stars)
    has_down = down.any(axis=1)
    t_all = va.t if epoch_t is None else np.where(np.isfinite(va.t), va.t, np.asarray(epoch_t, dtype="float64")[None, :])
    tq = np.where(quiet, t_all, np.nan)
    th = np.where(hit, t_all, np.nan)
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        t_prev = np.nanmax(np.where(col < first[:, None], tq, np.nan), axis=1)
        t_next = np.nanmin(np.where(col > last[:, None], tq, np.nan), axis=1)
        t_first, t_last = np.nanmin(th, axis=1), np.nanmax(th, axis=1)
    return pd.DataFrame({
        "parent": parent, "event": event, "base1": base1, "base2": base2, "q1": q1, "q2": q2,
        "n_measured": measured.sum(axis=1), "n_quiet": n_quiet, "n_down": down.sum(axis=1), "n_dark": dark.sum(axis=1),
        "n_other": other.sum(axis=1), "n_unmeasured": unmeasured.sum(axis=1), "typical_frames": typical,
        "ep_first": first, "ep_last": last,
        "depth1": np.where(has_down, e1[rows, j], np.nan), "depth2": np.where(has_down, e2[rows, j], np.nan),
        "med_d1": np.where(has_down, sgn * d1[rows, j], np.nan), "med_d2": np.where(has_down, sgn * d2[rows, j], np.nan),
        "n1_event": np.where(has_down, va.n1[rows, j], 0),
        "t_first": t_first, "t_last": t_last, "t_prev": t_prev, "t_next": t_next,
    })
