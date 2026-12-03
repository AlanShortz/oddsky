"""Stars that went dark in Gaia's per-transit photometry (hunt H-0028).

The rules are those of `hunts/H-0028/PREREGISTRATION.md`, sections 2 to 6; every number in `Params` is written there
and is not to be changed here without a dated amendment in that file. This module has no I/O and depends on numpy
only, so the cloud task (`infra/gcp/gaia_dark_job.py`), the injection and the tests all run the same code.

Arrays describe transits ordered by star, then time. A transit's `state` is one of INVALID, QUIET, OTHER, DOWN, DEEP.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np

INVALID, QUIET, OTHER, DOWN, DEEP = 0, 1, 2, 3, 4
T_FIRST, T_LAST = 1666.5, 3671.5   # the DR4 window (25 July 2014 to 20 January 2020) in days since BJD(TCB) 2455197.5
ZP_G = 25.6874                      # Gaia G Vega zero point (DR3 value; the task re-measures it per file from g_mag)
CELL_SHIFT = {12: 35, 11: 37, 10: 39, 9: 41, 8: 43}   # source_id >> shift is the HEALPix nested cell of that level


@dataclass(frozen=True)
class Params:
    # section 2
    min_valid: int = 20
    min_visits: int = 10
    min_quiet: int = 12
    visit_gap: float = 1.0
    quiet_lo: float = 0.75
    quiet_hi: float = 1.33
    quiet_nsig: float = 4.0
    down: float = 0.50
    deep: float = 0.25
    scatter_from: float = 0.7
    scatter_floor: float = 0.01
    # section 3
    m_min_deep: int = 2
    m_min_visits: int = 2
    m_min_span: float = 7.0
    x_min_count: int = 4
    x_min_visits: int = 3
    x_min_span: float = 14.0
    x_min_down: int = 2
    x_max_loss: float = 0.08
    out_min_quiet: int = 10
    out_min_quiet_visits: int = 5
    side_min_quiet: int = 3
    min_quiet_fraction: float = 0.85
    min_quiet_of_all: float = 0.60
    max_scatter: float = 0.15
    max_blocks: int = 3
    dark: float = 0.10
    # absences
    comp_radius_cells: float = 7.0     # level-12 cells (51.5 arcsec each): 6 arcmin
    comp_min: int = 12
    comp_max: int = 30
    comp_brighter: float = 3.0
    comp_fainter: float = 0.5
    comp_faint_limit: float = 19.5
    scan_gap: float = 0.02
    scan_min_fraction: float = 0.90
    row_tol: float = 0.005
    # checks K1, K2, K3, K4
    k1_comp_r: float = 0.8
    k2_factor: float = 20.0
    k2_min_bin: int = 200
    k2_floor: float = 0.005
    k3_xp_ratio: float = 0.7
    k4_share: float = 0.5
    # controls and completeness
    plant_one_in: int = 50_000
    sample_one_in: int = 400
    plant_limit_mag: float = 20.7
    n_shuffle: int = 100
    min_event_visits: int = 4          # amendment A4
    shuffle_max: float = 0.02          # amendment A3: at most this share of shuffles as tight as the real event
    # amendment A3: the hole tier, the significance in K4, the split check
    h_min_absent: int = 6
    h_min_visits: int = 3
    h_min_span: float = 14.0
    h_max_gmag: float = 19.5
    h_limit_mag: float = 20.6          # where the detection curve falls to one half
    k4_nsig: float = 5.0
    split_in: float = 0.5
    split_out: float = 0.2


P = Params()


# ---------------------------------------------------------------- per-transit states, for many stars at once

def _group_median(x: np.ndarray, g: np.ndarray, n: int) -> np.ndarray:
    """Median of x within each group g (0..n-1); NaN for an empty group. Same value as np.median on each group."""
    out = np.full(n, np.nan)
    if len(x) == 0:
        return out
    order = np.lexsort((x, g))
    xs = x[order]
    cnt = np.bincount(g, minlength=n)
    st = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    ok = cnt > 0
    a = (st + (cnt - 1) // 2)[ok]
    b = (st + cnt // 2)[ok]
    out[ok] = 0.5 * (xs[a] + xs[b])
    return out


def star_table(star: np.ndarray, t: np.ndarray, f: np.ndarray, e: np.ndarray, n_stars: int, p: Params = P) -> dict:
    """Bright level, scatter, states and visits. `star` is 0..n_stars-1, non-decreasing; within a star t ascends."""
    star = np.asarray(star, np.int64)
    t, f, e = np.asarray(t, float), np.asarray(f, float), np.asarray(e, float)
    valid = np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0) & np.isfinite(t)
    n_valid = np.bincount(star[valid], minlength=n_stars)

    # bright level: the median of the valid transits at or above half the median of the brighter half
    sv, fv = star[valid], f[valid]
    order = np.lexsort((fv, sv))
    fs = fv[order]
    end = np.cumsum(n_valid)
    h = (n_valid + 1) // 2
    lo = end - h
    has = n_valid > 0
    upper = np.full(n_stars, np.nan)
    upper[has] = 0.5 * (fs[(lo + (h - 1) // 2)[has]] + fs[(lo + h // 2)[has]])
    in_bright = fv >= 0.5 * upper[sv]
    bright = _group_median(fv[in_bright], sv[in_bright], n_stars)

    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(valid, f / bright[star], np.nan)
        rel = np.where(valid, e / bright[star], np.nan)   # the error in units of the bright level
    use = valid & (r >= p.scatter_from)
    x = np.log(r[use])
    med = _group_median(x, star[use], n_stars)
    mad = _group_median(np.abs(x - med[star[use]]), star[use], n_stars)
    scatter = np.maximum(np.nan_to_num(1.4826 * mad, nan=p.scatter_floor), p.scatter_floor)

    sig = np.sqrt(scatter[star] ** 2 + rel**2)
    with np.errstate(invalid="ignore"):
        quiet = valid & (((r >= p.quiet_lo) & (r <= p.quiet_hi)) | (np.abs(r - 1) <= p.quiet_nsig * sig))
        down = valid & ~quiet & (r <= p.down)
        deep = down & (r <= p.deep)
    state = np.zeros(len(t), np.int8)
    state[valid] = OTHER
    state[quiet] = QUIET
    state[down] = DOWN
    state[deep] = DEEP

    # visits: valid transits of a star with no gap longer than visit_gap
    visit = np.full(len(t), -1, np.int64)
    iv = np.flatnonzero(valid)
    n_visits = np.zeros(n_stars, np.int64)
    if len(iv):
        new = np.ones(len(iv), bool)
        new[1:] = (sv[1:] != sv[:-1]) | (np.diff(t[iv]) > p.visit_gap)
        vid = np.cumsum(new) - 1
        first_row = np.r_[True, sv[1:] != sv[:-1]]
        first = np.zeros(n_stars, np.int64)
        first[sv[first_row]] = vid[first_row]
        visit[iv] = vid - first[sv]
        n_visits = np.bincount(sv[new], minlength=n_stars)
    n_quiet = np.bincount(star[quiet], minlength=n_stars)
    n_deep = np.bincount(star[deep], minlength=n_stars)
    searched = (n_valid >= p.min_valid) & (n_visits >= p.min_visits) & (n_quiet >= p.min_quiet)
    return dict(valid=valid, r=r, state=state, visit=visit, bright=bright, scatter=scatter, n_valid=n_valid,
                n_visits=n_visits, n_quiet=n_quiet, n_deep=n_deep, searched=searched)


def mag(flux, zp: float = ZP_G):
    with np.errstate(divide="ignore", invalid="ignore"):
        return zp - 2.5 * np.log10(flux)


# ---------------------------------------------------------------- one star: absences and blocks

def absences(scans: np.ndarray | None, row_t: np.ndarray, p: Params = P) -> np.ndarray:
    """Times (scan midpoints) of expected scans in which the star has no row. `scans` is (k, 2): first and last time."""
    if scans is None or len(scans) == 0:
        return np.empty(0)
    rt = np.asarray(row_t, float)
    rt = np.sort(rt[np.isfinite(rt)])
    lo = np.searchsorted(rt, scans[:, 0] - p.row_tol, "left")
    hi = np.searchsorted(rt, scans[:, 1] + p.row_tol, "right")
    return scans[hi == lo].mean(axis=1)


def _n_visits(times: np.ndarray, gap: float) -> int:
    return 0 if len(times) == 0 else int(1 + (np.diff(np.sort(times)) > gap).sum())


def blocks(t: np.ndarray, state: np.ndarray, r: np.ndarray, visit: np.ndarray, scans: np.ndarray | None = None,
           row_t: np.ndarray | None = None, scatter: float = 0.0, p: Params = P) -> list[dict]:
    """The blocks of one star (section 3), each with its features, tier and whether it is a candidate event."""
    v = np.flatnonzero(state > INVALID)
    tv, sv, rv, vv = t[v], state[v], r[v], visit[v]
    nonq = sv != QUIET
    if not (sv == DEEP).any():
        return []
    edges = np.flatnonzero(np.diff(np.r_[0, nonq.astype(np.int8), 0]))
    every = [(int(a), int(b) - 1) for a, b in zip(edges[::2], edges[1::2], strict=True)]
    has_deep = [bool((sv[a:b + 1] == DEEP).any()) for a, b in every]
    runs, bridged = [], []          # one quiet transit between two runs that both hold a deep transit does not end a block
    for (a, b), deep in zip(every, has_deep, strict=True):
        if not deep:
            continue
        if runs and a - runs[-1][1] == 2:
            runs[-1] = (runs[-1][0], b)
            bridged[-1] += 1
        else:
            runs.append((a, b))
            bridged.append(0)
    member = np.zeros(len(v), bool)
    for a, b in runs:
        member[a:b + 1] = True
    quiet_i = np.flatnonzero(~nonq & ~member)
    n_quiet = len(quiet_i)
    n_quiet_visits = len(np.unique(vv[quiet_i]))
    quiet_fraction = n_quiet / max(len(v) - int(member.sum()), 1)
    quiet_of_all = n_quiet / len(v)

    brackets = []
    for a, b in runs:
        qb, qa = quiet_i[quiet_i < a], quiet_i[quiet_i > b]
        brackets.append((tv[qb[-1]] if len(qb) else -np.inf, tv[qa[0]] if len(qa) else np.inf, len(qb), len(qa)))

    ab = absences(scans, row_t if row_t is not None else t, p)
    n_expected = 0 if scans is None else len(scans)
    loss = np.nan
    if n_expected:
        mid = scans.mean(axis=1)
        inside = np.zeros(len(mid), bool)
        ab_in = np.zeros(len(ab), bool)
        for t0, t1, _, _ in brackets:
            inside |= (mid > t0) & (mid < t1)
            ab_in |= (ab > t0) & (ab < t1)
        n_out = int((~inside).sum())
        loss = float((~ab_in).sum() / n_out) if n_out else np.nan
    loss_ok = bool(np.isfinite(loss) and loss <= p.x_max_loss)

    out = []
    for (a, b), (t0, t1, nqb, nqa), nbr in zip(runs, brackets, bridged, strict=True):
        s, tt, rr = sv[a:b + 1], tv[a:b + 1], rv[a:b + 1]
        deep = s == DEEP
        down = s >= DOWN
        td, tdown = tt[deep], tt[down]
        rd = np.sort(rr[down])
        depth_median = float(rd[0] if len(rd) == 1 else rd[1] if len(rd) == 2 else np.median(rd))
        # amendment A3: the depth is the floor of the event, the median of the fainter half of its down transits
        depth = float(rd[0] if len(rd) == 1 else rd[1] if len(rd) <= 3 else np.median(rd[:(len(rd) + 1) // 2]))
        ta = ab[(ab > t0) & (ab < t1)]
        both = np.sort(np.r_[td, ta])
        n_deep_visits = len(np.unique(vv[a:b + 1][deep]))
        tier_m = len(td) >= p.m_min_deep and n_deep_visits >= p.m_min_visits and td[-1] - td[0] >= p.m_min_span
        tier_x = (loss_ok and len(td) >= 1 and int(down.sum()) >= p.x_min_down and len(both) >= p.x_min_count
                  and _n_visits(both, p.visit_gap) >= p.x_min_visits and both[-1] - both[0] >= p.x_min_span)
        closed = nqb >= p.side_min_quiet and nqa >= p.side_min_quiet
        star_ok = (n_quiet >= p.out_min_quiet and n_quiet_visits >= p.out_min_quiet_visits
                   and (nqb >= p.side_min_quiet or nqa >= p.side_min_quiet)
                   and quiet_fraction >= p.min_quiet_fraction and quiet_of_all >= p.min_quiet_of_all
                   and len(runs) <= p.max_blocks)
        tier = "M" if tier_m else "X" if tier_x else "S" if (len(td) >= 2 and n_deep_visits == 1 and closed) else ""
        out.append(dict(
            t_first=float(tt[0]), t_last=float(tt[-1]), t_first_deep=float(td[0]), t_last_deep=float(td[-1]),
            t_first_down=float(tdown[0]), t_last_down=float(tdown[-1]), t_quiet_before=float(t0), t_quiet_after=float(t1),
            n_block=int(len(s)), n_down=int(down.sum()), n_deep=int(deep.sum()), n_deep_visits=int(n_deep_visits),
            n_bridged=int(nbr), n_bright=int((rr > p.quiet_hi).sum() - (s == QUIET)[rr > p.quiet_hi].sum()),
            span_deep=float(td[-1] - td[0]), n_absent=int(len(ta)), n_both=int(len(both)),
            n_both_visits=_n_visits(both, p.visit_gap), n_event_visits=_n_visits(np.r_[tt[s != QUIET], ta], p.visit_gap),
            span_both=float(both[-1] - both[0]), r_min=float(rd[0]),
            depth=depth, depth_median=depth_median, depth_single=bool(len(rd) == 1), n_quiet_before=int(nqb), n_quiet_after=int(nqa),
            n_quiet=int(n_quiet), n_quiet_visits=int(n_quiet_visits), quiet_fraction=float(quiet_fraction),
            quiet_of_all=float(quiet_of_all), n_blocks=int(len(runs)), n_expected=int(n_expected), loss=loss,
            loss_ok=loss_ok, tier=tier, closed=bool(closed), star_ok=bool(star_ok),
            candidate=bool(star_ok and tier in ("M", "X")), variable_baseline=bool(scatter > p.max_scatter),
            depth_class="dark" if depth <= p.dark else "deep" if depth <= p.deep else "shallow"))
    return out


def holes(t: np.ndarray, state: np.ndarray, visit: np.ndarray, scans: np.ndarray | None, row_t: np.ndarray,
          bright_mag: float, n_deep_blocks: int = 0, scatter: float = 0.0, p: Params = P, taken: tuple = ()) -> list[dict]:
    """Tier H (amendment A3): between two consecutive quiet transits of a star that Gaia otherwise detects, expected
    scans with no row (any measured transit in between is not quiet, by construction). `taken` holds the
    (t_quiet_before, t_quiet_after) of the star's tier M and X candidates, which are not listed twice. Same keys as
    `blocks`; the depth is the limit set by the star's brightness."""
    if scans is None or len(scans) < p.h_min_absent or not bright_mag <= p.h_max_gmag:
        return []
    ab = absences(scans, row_t, p)
    if len(ab) < p.h_min_absent:
        return []
    v = np.flatnonzero(state > INVALID)
    tv, sv, vv = t[v], state[v], visit[v]
    quiet = sv == QUIET
    tq = tv[quiet]
    gap = np.searchsorted(tq, ab)                 # absences with the same index lie between the same two quiet transits
    found = []
    for g in np.unique(gap):
        ta = ab[gap == g]
        if (0 < g < len(tq) and len(ta) >= p.h_min_absent and _n_visits(ta, p.visit_gap) >= p.h_min_visits
                and ta[-1] - ta[0] >= p.h_min_span and not any(lo <= tq[g] and hi >= tq[g - 1] for lo, hi in taken)):
            found.append((int(g), ta))
    if not found:
        return []
    n_quiet, n_quiet_visits = int(quiet.sum()), len(np.unique(vv[quiet]))
    mid = scans.mean(axis=1)
    inside = np.zeros(len(mid), bool)
    ab_in = np.zeros(len(ab), bool)
    tr_in = np.zeros(len(tv), bool)
    for g, _ in found:
        inside |= (mid > tq[g - 1]) & (mid < tq[g])
        ab_in |= (ab > tq[g - 1]) & (ab < tq[g])
        tr_in |= (tv > tq[g - 1]) & (tv < tq[g])
    n_out = int((~inside).sum())
    loss = float((~ab_in).sum() / n_out) if n_out else np.nan
    quiet_fraction = n_quiet / max(len(v) - int(tr_in.sum()), 1)
    rt = np.asarray(row_t, float)
    r_limit = float(10 ** (-0.4 * (p.h_limit_mag - bright_mag)))
    out = []
    for g, ta in found:
        nqb, nqa = g, len(tq) - g
        t0, t1 = float(tq[g - 1]), float(tq[g])
        closed = nqb >= p.side_min_quiet and nqa >= p.side_min_quiet
        star_ok = (closed and n_quiet >= p.out_min_quiet and n_quiet_visits >= p.out_min_quiet_visits
                   and quiet_fraction >= p.min_quiet_fraction and n_quiet / len(v) >= p.min_quiet_of_all
                   and np.isfinite(loss) and loss <= p.x_max_loss and len(found) + n_deep_blocks <= p.max_blocks)
        mine = (tv > t0) & (tv < t1)
        nan = float("nan")
        out.append(dict(
            t_first=float(ta[0]), t_last=float(ta[-1]), t_first_deep=float(ta[0]), t_last_deep=float(ta[-1]),
            t_first_down=float(ta[0]), t_last_down=float(ta[-1]), t_quiet_before=t0, t_quiet_after=t1,
            n_block=int(mine.sum()), n_down=int((sv[mine] >= DOWN).sum()), n_deep=int((sv[mine] == DEEP).sum()),
            n_deep_visits=0, n_bridged=0, n_bright=0, span_deep=float(ta[-1] - ta[0]),
            n_absent=int(len(ta)), n_both=int(len(ta)), n_both_visits=_n_visits(ta, p.visit_gap),
            n_event_visits=_n_visits(np.r_[tv[mine], ta], p.visit_gap), span_both=float(ta[-1] - ta[0]), r_min=nan, depth=r_limit, depth_median=nan, depth_single=False,
            n_quiet_before=int(nqb), n_quiet_after=int(nqa), n_quiet=n_quiet, n_quiet_visits=int(n_quiet_visits),
            quiet_fraction=float(quiet_fraction), quiet_of_all=float(n_quiet / len(v)),
            n_blocks=int(len(found) + n_deep_blocks), n_expected=int(len(scans)), loss=loss,
            loss_ok=bool(np.isfinite(loss) and loss <= p.x_max_loss), tier="H", closed=bool(closed), star_ok=bool(star_ok),
            candidate=bool(star_ok), variable_baseline=bool(scatter > p.max_scatter),
            n_unmeasured=int(((rt > t0) & (rt < t1)).sum() - mine.sum()),
            depth_class="dark" if r_limit <= p.dark else "deep" if r_limit <= p.deep else "shallow"))
    return out


def evaluate(t, f, e, scans: np.ndarray | None = None, row_t: np.ndarray | None = None, p: Params = P,
             zp: float = ZP_G) -> tuple[dict, list[dict]]:
    """One star from its transits: (summary, blocks and holes). The same path as the many-star table."""
    t, f, e = np.asarray(t, float), np.asarray(f, float), np.asarray(e, float)
    order = np.argsort(t, kind="stable")
    t, f, e = t[order], f[order], e[order]
    tab = star_table(np.zeros(len(t), np.int64), t, f, e, 1, p)
    summary = dict(bright=float(tab["bright"][0]), scatter=float(tab["scatter"][0]), n_valid=int(tab["n_valid"][0]),
                   n_visits=int(tab["n_visits"][0]), n_quiet=int(tab["n_quiet"][0]), n_deep=int(tab["n_deep"][0]),
                   searched=bool(tab["searched"][0]))
    if not summary["searched"]:
        return summary, []
    return summary, find(t, tab["state"], tab["r"], tab["visit"], scans, row_t if row_t is not None else t,
                         summary["scatter"], float(mag(summary["bright"], zp)), p)


def find(t, state, r, visit, scans, row_t, scatter: float, bright_mag: float, p: Params = P) -> list[dict]:
    """Blocks (tiers M, X, S) and holes (tier H) of one star."""
    bl = blocks(t, state, r, visit, scans, row_t, scatter, p) if (state == DEEP).any() else []
    for b in bl:
        b.setdefault("n_unmeasured", 0)
    taken = tuple((b["t_quiet_before"], b["t_quiet_after"]) for b in bl if b["candidate"])
    out = bl + holes(t, state, visit, scans, row_t, bright_mag, len(bl), scatter, p, taken)
    n_deep = int((state == DEEP).sum())
    for b in out:        # amendment A4: deep transits of the star that are not part of this event
        b["n_deep_outside"] = n_deep - b["n_deep"]
        b["significant"] = False
    return out


def significant(b: dict, shuffle_p: float, p: Params = P) -> bool:
    """Amendment A4: significant in Gaia alone. An isolated event (no deep transit of the star outside it) of at least
    min_event_visits visits that beats its shuffles."""
    return bool(b["candidate"] and b["n_deep_outside"] == 0 and b["n_event_visits"] >= p.min_event_visits
                and shuffle_p <= p.shuffle_max)


def best(bl: list[dict], t0: float = -np.inf, t1: float = np.inf) -> dict | None:
    """The candidate an efficiency trial is scored on: one that overlaps [t0, t1]; M, then X, then H; then the deepest."""
    c = [b for b in bl if b["candidate"] and b["t_quiet_before"] <= t1 and b["t_quiet_after"] >= t0
         and (b["tier"] == "H" or (b["t_first"] <= t1 and b["t_last"] >= t0))]
    return min(c, key=lambda b: ("MXH".index(b["tier"]), b["depth"])) if c else None


# ---------------------------------------------------------------- comparison stars and scans (many stars in memory)

def _compact(v: np.ndarray) -> np.ndarray:
    """Every second bit of v, packed (the x of a nested HEALPix index; y is _compact(v >> 1))."""
    v = v & 0x5555555555555555
    v = (v | (v >> 1)) & 0x3333333333333333
    v = (v | (v >> 2)) & 0x0F0F0F0F0F0F0F0F
    v = (v | (v >> 4)) & 0x00FF00FF00FF00FF
    v = (v | (v >> 8)) & 0x0000FFFF0000FFFF
    return (v | (v >> 16)) & 0x00000000FFFFFFFF


def _spread(v: int) -> int:
    v &= 0xFFFFFFFF
    v = (v | (v << 16)) & 0x0000FFFF0000FFFF
    v = (v | (v << 8)) & 0x00FF00FF00FF00FF
    v = (v | (v << 4)) & 0x0F0F0F0F0F0F0F0F
    v = (v | (v << 2)) & 0x3333333333333333
    return (v | (v << 1)) & 0x5555555555555555


class Field:
    """The stars of one stretch of sky in memory, for comparison stars (absences, K1) and neighbours (K4). A star's
    position is the centre of its level-12 HEALPix cell (51.5 arcsec), read from its source_id; `sid` is ascending."""

    def __init__(self, sid: np.ndarray, start: np.ndarray, count: np.ndarray, t: np.ndarray, f: np.ndarray, tab: dict,
                 zp: float = ZP_G, p: Params = P, row_t: np.ndarray | None = None):
        self.sid, self.start, self.count, self.t, self.f, self.tab, self.zp, self.p = sid, start, count, t, f, tab, zp, p
        self.row_t = t if row_t is None else row_t
        self.gmag = mag(tab["bright"], zp)
        h12 = sid >> CELL_SHIFT[12]
        self.face = h12 >> 24
        self.x, self.y = _compact(h12 & 0xFFFFFF), _compact((h12 & 0xFFFFFF) >> 1)
        self.key9, self.key11 = sid >> CELL_SHIFT[9], sid >> CELL_SHIFT[11]

    def comparison(self, i: int) -> tuple[np.ndarray, float]:
        """Up to comp_max searched stars nearest star i on the sky, within comp_radius_cells and the magnitude window."""
        p, g = self.p, self.gmag
        bx, by, face = int(self.x[i]) >> 3, int(self.y[i]) >> 3, int(self.face[i])
        parts = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= bx + dx < 512 and 0 <= by + dy < 512:      # a level-9 cell is 8 x 8 level-12 cells
                    key = (face << 18) | _spread(bx + dx) | (_spread(by + dy) << 1)
                    parts.append(np.arange(np.searchsorted(self.key9, key, "left"), np.searchsorted(self.key9, key, "right")))
        idx = np.concatenate(parts)
        d2 = (self.x[idx] - self.x[i]) ** 2 + (self.y[idx] - self.y[i]) ** 2
        m = (self.tab["searched"][idx] & (idx != i) & (d2 <= p.comp_radius_cells**2) & (g[idx] >= g[i] - p.comp_brighter)
             & (g[idx] <= min(g[i] + p.comp_fainter, p.comp_faint_limit)))
        if m.sum() < p.comp_min:
            return np.empty(0, np.int64), 0.0
        c, d2 = idx[m], d2[m]
        o = np.lexsort((np.abs(g[c] - g[i]), d2))[:p.comp_max]
        return c[o], float(np.sqrt(d2[o].max()))

    def _cell11(self, i: int) -> np.ndarray:
        k = self.key11
        return np.arange(np.searchsorted(k, k[i], "left"), np.searchsorted(k, k[i], "right"))

    def _transits(self, stars: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Valid transits of the given stars: (time, star index, r), ordered by time."""
        if len(stars) == 0:
            return np.empty(0), np.empty(0, np.int64), np.empty(0)
        rows = np.concatenate([np.arange(self.start[j], self.start[j] + self.count[j]) for j in stars])
        who = np.repeat(stars, self.count[stars])
        ok = self.tab["valid"][rows]
        rows, who = rows[ok], who[ok]
        o = np.argsort(self.t[rows], kind="stable")
        return self.t[rows][o], who[o], self.tab["r"][rows][o]

    def scans(self, i: int) -> dict:
        """Expected scans of star i from its comparison stars, and those stars' transits for K1."""
        comp, radius = self.comparison(i)
        tc, who, rc = self._transits(comp)
        if len(comp) == 0 or len(tc) == 0:
            return dict(scans=np.empty((0, 2)), n_comp=0, radius=0.0, comp_t=tc, comp_r=rc)
        cut = np.flatnonzero(np.diff(tc) >= self.p.scan_gap) + 1
        a, b = np.r_[0, cut], np.r_[cut, len(tc)]
        n_seen = np.array([len(np.unique(who[x:y])) for x, y in zip(a, b, strict=True)])
        ok = n_seen >= self.p.scan_min_fraction * len(comp)
        return dict(scans=np.c_[tc[a], tc[b - 1]][ok], n_comp=int(len(comp)), radius=radius, comp_t=tc, comp_r=rc)

    def k1(self, sc: dict, t_deep: np.ndarray) -> tuple[float, str]:
        """Share of the deep transits at which the comparison stars' median r is below k1_comp_r; and the verdict."""
        tc, rc = sc["comp_t"], sc["comp_r"]
        if len(tc) == 0 or len(t_deep) == 0:
            return np.nan, "untestable"
        lo = np.searchsorted(tc, t_deep - self.p.row_tol, "left")
        hi = np.searchsorted(tc, t_deep + self.p.row_tol, "right")
        med = np.array([np.median(rc[x:y]) if y > x else np.nan for x, y in zip(lo, hi, strict=True)])
        if not np.isfinite(med).any():
            return np.nan, "untestable"
        share = float(np.nanmean(med < self.p.k1_comp_r))
        return share, "fail" if share >= 0.5 else "pass"

    def k4(self, i: int, t_deep: np.ndarray, f_deep: np.ndarray) -> tuple[float, str, int]:
        """Share of the deep transits at which a neighbour in the level-11 cell gained at least half the lost flux."""
        nb = self._cell11(i)
        nb = nb[nb != i]
        if len(t_deep) == 0:
            return np.nan, "untestable", 0
        if len(nb) == 0:
            return 0.0, "pass", 0
        tn, who, rn = self._transits(nb)
        gain = (rn - 1) * self.tab["bright"][who]
        sig = self.p.k4_nsig * self.tab["scatter"][who] * self.tab["bright"][who]     # amendment A3: a significant gain
        lost = self.tab["bright"][i] - f_deep
        lo = np.searchsorted(tn, t_deep - self.p.row_tol, "left")
        hi = np.searchsorted(tn, t_deep + self.p.row_tol, "right")
        hit = np.array([bool(((gain[x:y] >= self.p.k4_share * z) & (gain[x:y] >= sig[x:y])).any())
                        for x, y, z in zip(lo, hi, lost, strict=True)])
        return float(hit.mean()), "fail" if hit.mean() >= 0.5 else "pass", int(len(nb))

    def hole_checks(self, i: int, t_absent: np.ndarray, t_present: np.ndarray) -> dict:
        """For a hole (amendment A3). K4h: at the absent scans a neighbour in the level-11 cell is up by at least half
        the star's bright flux, significantly, in at least half of them. K10 split: some source in that cell (searched
        or not) has a row in at least `split_in` of the absent scans and in under `split_out` of the star's own scans:
        the star's transits went to another identifier."""
        nb = self._cell11(i)
        nb = nb[nb != i]
        if len(nb) == 0 or len(t_absent) == 0:
            return dict(k4_share=0.0, k4="pass", n_cell11=int(len(nb)), split_share=0.0, k10="pass")
        tn, who, rn = self._transits(nb)
        gain = (rn - 1) * self.tab["bright"][who]
        need = np.maximum(self.p.k4_share * self.tab["bright"][i], self.p.k4_nsig * self.tab["scatter"][who] * self.tab["bright"][who])
        lo = np.searchsorted(tn, t_absent - self.p.scan_gap / 2, "left")
        hi = np.searchsorted(tn, t_absent + self.p.scan_gap / 2, "right")
        hit = np.array([bool((gain[x:y] >= need[x:y]).any()) for x, y in zip(lo, hi, strict=True)])
        ta, tp = np.sort(t_absent), np.sort(t_present)
        worst = 0.0
        for j in nb:
            rt = self.row_t[self.start[j]:self.start[j] + self.count[j]]
            rt = np.sort(rt[np.isfinite(rt)])
            if len(rt) == 0:
                continue
            def share(times, rt=rt):
                k = np.searchsorted(rt, times)
                near = np.minimum(np.abs(rt[np.clip(k, 0, len(rt) - 1)] - times), np.abs(rt[np.clip(k - 1, 0, len(rt) - 1)] - times))
                return float((near <= self.p.scan_gap / 2).mean()) if len(times) else 0.0
            s_in = share(ta)
            if s_in >= self.p.split_in and share(tp) < self.p.split_out:
                worst = max(worst, s_in)
        return dict(k4_share=float(hit.mean()), k4="fail" if hit.mean() >= 0.5 else "pass", n_cell11=int(len(nb)),
                    split_share=worst, k10="fail" if worst > 0 else "pass")

    def hole_prefilter(self, min_run: int = 5) -> np.ndarray:
        """Stars worth the full hole search: searched, bright enough, and with at least `min_run` consecutive scans of
        their level-9 cell (scans that saw at least half of the cell's such stars) in which they have no valid transit."""
        out = np.zeros(len(self.sid), bool)
        ok = self.tab["searched"] & (self.gmag <= self.p.h_max_gmag)
        idx = np.flatnonzero(ok)
        if len(idx) == 0:
            return out
        key = self.key9[idx]
        cut = np.flatnonzero(np.diff(key)) + 1
        for a, b in zip(np.r_[0, cut], np.r_[cut, len(idx)], strict=True):
            stars = idx[a:b]
            if len(stars) < self.p.comp_min:
                continue
            tt, who, _ = self._transits(stars)
            scan = np.cumsum(np.r_[0, np.diff(tt) >= self.p.scan_gap])
            local = np.searchsorted(stars, who)
            seen = np.zeros((len(stars), scan[-1] + 1), bool)
            seen[local, scan] = True
            seen = seen[:, seen.mean(axis=0) >= 0.5]
            if seen.shape[1] < min_run:
                continue
            c = np.cumsum(~seen, axis=1)
            run = c - np.maximum.accumulate(np.where(seen, c, 0), axis=1)
            out[stars[run.max(axis=1) >= min_run]] = True
        return out


class BadTimes:
    """K2: per scan_gap-wide time bin, how many stars have a valid transit and how many a deep one."""

    def __init__(self, t: np.ndarray, state: np.ndarray, p: Params = P):
        self.p = p
        ok = state > INVALID
        b = np.floor(t[ok] / p.scan_gap).astype(np.int64)
        self.bins, inv = np.unique(b, return_inverse=True)
        self.n = np.bincount(inv, minlength=len(self.bins))
        self.n_deep = np.bincount(inv, weights=(state[ok] == DEEP), minlength=len(self.bins))
        self.pooled = float(self.n_deep.sum() / max(self.n.sum(), 1))

    def check(self, t_deep: np.ndarray) -> tuple[float, str]:
        """Share of the star's deep transits in bad bins (its own transit excluded from the bin's count)."""
        if len(t_deep) == 0 or len(self.bins) == 0:
            return np.nan, "untestable"
        k = np.searchsorted(self.bins, np.floor(t_deep / self.p.scan_gap).astype(np.int64))
        k = np.clip(k, 0, len(self.bins) - 1)
        testable = self.n[k] >= self.p.k2_min_bin
        if not testable.any():
            return np.nan, "untestable"
        share = (self.n_deep[k] - 1) / np.maximum(self.n[k], 1)
        bad = testable & (share > max(self.p.k2_factor * self.pooled, self.p.k2_floor))
        return float(bad.mean()), "fail" if bad.mean() >= 0.5 else "pass"


def k3(state: np.ndarray, bp: np.ndarray, rp: np.ndarray, in_block: np.ndarray, p: Params = P) -> tuple[float, str]:
    """Median (BP + RP)/(their bright level) at the block's deep transits that have both; and the verdict."""
    xp = bp + rp
    ok = np.isfinite(xp) & (state > INVALID)
    if ok.sum() < 5:
        return np.nan, "untestable"
    lvl = np.median(np.sort(xp[ok])[len(xp[ok]) // 2:])
    use = ok & in_block & (state == DEEP)
    if not use.any() or not lvl > 0:
        return np.nan, "untestable"
    ratio = float(np.median(xp[use]) / lvl)
    return ratio, "fail" if ratio >= p.k3_xp_ratio else "pass"


# ---------------------------------------------------------------- synthetic events: plants and injection

def hash_unit(tag: str, source_id: int, n: int = 4) -> np.ndarray:
    """n numbers in [0, 1) from sha256(tag + source_id): 8 hex digits each. The first decides membership."""
    h = hashlib.sha256(f"{tag}{int(source_id)}".encode()).hexdigest()
    return np.array([int(h[8 * k:8 * k + 8], 16) for k in range(n)]) / 2.0**32


def in_sample(source_id: int, p: Params = P) -> bool:
    return bool(hash_unit("H-0028 sample", source_id, 1)[0] < 1.0 / p.sample_one_in)


def plant_event(salt: str, source_id: int, p: Params = P) -> dict | None:
    """The planted event of a star, or None (section 5.3)."""
    u = hash_unit(salt, source_id, 4)
    if u[0] >= 1.0 / p.plant_one_in:
        return None
    return dict(t_mid=float(T_FIRST + u[1] * (T_LAST - T_FIRST)), duration=float(10 ** (1 + 2 * u[2])),
                residual=float(10 ** (-3 + u[3] * (np.log10(0.20) + 3))))


def trapezoid(t: np.ndarray, t_mid: float, duration: float, residual: float, edge: float = 0.1) -> np.ndarray:
    """Flux factor: 1 outside, `residual` in the flat part, linear in flux over ingress and egress (10% each)."""
    x = np.abs(np.asarray(t, float) - t_mid) / duration
    shape = np.clip((0.5 - x) / edge, 0, 1)
    return 1 - (1 - residual) * shape


class ErrorModel:
    """Gaia's own flux error against flux, from the valid transits at hand: the median in 0.25 mag bins."""

    def __init__(self, f: np.ndarray, e: np.ndarray):
        ok = np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0)
        lf, le = np.log10(f[ok]), np.log10(e[ok])
        b = np.floor(lf / 0.1).astype(np.int64)
        ub, inv = np.unique(b, return_inverse=True)
        med = _group_median(le, inv, len(ub))
        n = np.bincount(inv)
        keep = n >= 20
        self.x, self.y = (ub[keep] + 0.5) * 0.1, med[keep]

    def __call__(self, flux: np.ndarray) -> np.ndarray:
        if len(self.x) == 0:
            return np.full(np.shape(flux), np.nan)
        return 10 ** np.interp(np.log10(np.maximum(flux, 1e-30)), self.x, self.y)


def dim(t, f, e, t_mid: float, duration: float, residual: float, errors: ErrorModel, rng: np.random.Generator,
        zp: float = ZP_G, limit_mag: float | None = P.plant_limit_mag, pdet=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Write an event into a light curve. Returns (flux, error, keep). A dimmed transit takes the error of its new
    brightness and the matching extra noise; it is dropped if fainter than `limit_mag`, or, when `pdet` (a function of
    magnitude) is given, with probability 1 - pdet(new)/pdet(old). Rows with no valid flux are returned unchanged."""
    t, f, e = np.asarray(t, float), np.array(f, float), np.array(e, float)
    k = trapezoid(t, t_mid, duration, residual)
    ok = np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0) & (k < 1)
    keep = np.ones(len(t), bool)
    if not ok.any():
        return f, e, keep
    f0, e0 = f[ok], e[ok]
    f1 = f0 * k[ok]
    e1 = np.maximum(np.nan_to_num(errors(f1), nan=0.0), e0 * k[ok])
    noisy = f1 + rng.standard_normal(len(f1)) * np.sqrt(np.maximum(e1**2 - (e0 * k[ok]) ** 2, 0))
    gone = noisy <= 0
    if limit_mag is not None:
        gone |= mag(f1, zp) > limit_mag
    if pdet is not None:
        ratio = np.clip(pdet(mag(f1, zp)) / np.maximum(pdet(mag(f0, zp)), 1e-9), 0, 1)
        gone |= rng.random(len(f1)) > ratio
    f[ok], e[ok] = noisy, e1
    keep[np.flatnonzero(ok)[gone]] = False
    return f, e, keep


GRID_RESIDUAL = (0.30, 0.20, 0.08, 0.03, 0.003)
GRID_DURATION = (10.0, 20.0, 50.0, 100.0, 200.0, 400.0, 800.0)


def trial_event(source_id: int, draw: int) -> dict:
    """The injected event of one draw for one sample star (section 6): one grid point, midpoint uniform over the
    window widened by half a duration at each end."""
    u = hash_unit(f"H-0028 inject {draw}|", source_id, 3)
    residual = GRID_RESIDUAL[int(u[0] * len(GRID_RESIDUAL))]
    duration = GRID_DURATION[int(u[1] * len(GRID_DURATION))]
    return dict(residual=residual, duration=duration,
                t_mid=float(T_FIRST - duration / 2 + u[2] * (T_LAST - T_FIRST + duration)))


class DetectionCurve:
    """p(G): the share of expected scans in which a source of median magnitude G has a row. Zero beyond the last bin."""

    def __init__(self, mags, p):
        self.m, self.p = np.asarray(mags, float), np.asarray(p, float)

    def __call__(self, m):
        return np.interp(m, self.m, self.p, left=self.p[0], right=0.0)


def shuffle_rate(t, f, e, source_id: int, scans: np.ndarray | None = None, p: Params = P, zp: float = ZP_G,
                 levels: tuple = (), stop_at_first: bool = False) -> dict:
    """Shuffle control: whole visits (the star's transits and its expected scans, absences included) are permuted
    among the visit dates, order inside a visit kept. Returns the shares of n_shuffle permutations that give a
    candidate of tier M, X, H, and of any tier; and, for each number in `levels` (the n_event_visits of one of the
    star's real events: its visits with a transit that is not quiet, or an absence), "p": the share that give a
    candidate with at least that many. A real event is thus compared with arrangements as tight as itself. With
    `stop_at_first` it returns as soon as every level has been reached more often than shuffle_max allows."""
    rng = np.random.default_rng(int(source_id) % 2**63)
    t, f, e = np.asarray(t, float), np.asarray(f, float), np.asarray(e, float)
    timed = np.isfinite(t)
    t, f, e = t[timed], f[timed], e[timed]
    sc = np.empty((0, 2)) if scans is None else np.asarray(scans, float)
    times = np.r_[t, sc.mean(axis=1)] if len(sc) else t
    order = np.argsort(times, kind="stable")
    slot = np.empty(len(times), np.int64)
    slot[order] = np.cumsum(np.r_[0, np.diff(times[order]) > p.visit_gap])
    first = np.full(slot.max() + 1, np.inf)
    np.minimum.at(first, slot, times)
    hits = dict(M=0, X=0, H=0, any=0)
    reached = np.zeros(len(levels), int)
    for _ in range(p.n_shuffle):
        shift = first[rng.permutation(len(first))] - first
        t2 = t + shift[slot[:len(t)]]
        sc2 = sc + shift[slot[len(t):], None] if len(sc) else None
        if sc2 is not None:
            sc2 = sc2[np.argsort(sc2[:, 0], kind="stable")]
        _, bl = evaluate(t2, f, e, sc2, t2, p, zp)
        tiers = {b["tier"] for b in bl if b["candidate"]}
        for k in tiers:
            hits[k] += 1
        hits["any"] += bool(tiers)
        top = max((b["n_event_visits"] for b in bl if b["candidate"]), default=0)
        reached += np.array([top >= lv for lv in levels], int)
        if stop_at_first and len(levels) and (reached > p.shuffle_max * p.n_shuffle).all():
            break
    return {**{k: v / p.n_shuffle for k, v in hits.items()}, "p": [float(x) / p.n_shuffle for x in reached]}


def null_pass(t, f, e, source_id: int, scans: np.ndarray | None = None, p: Params = P, zp: float = ZP_G) -> dict:
    """One null realisation of a star (amendment A3): its visits permuted once, then judged exactly as a real star is,
    shuffle test included. Returns how many candidates of each tier come out significant, and every null candidate as a
    row. Summed over stars this is the number of chance events expected in the list."""
    rng = np.random.default_rng([int(source_id) % 2**63, 28])
    t, f, e = np.asarray(t, float), np.asarray(f, float), np.asarray(e, float)
    timed = np.isfinite(t)
    t, f, e = t[timed], f[timed], e[timed]
    sc = np.empty((0, 2)) if scans is None else np.asarray(scans, float)
    times = np.r_[t, sc.mean(axis=1)] if len(sc) else t
    order = np.argsort(times, kind="stable")
    slot = np.empty(len(times), np.int64)
    slot[order] = np.cumsum(np.r_[0, np.diff(times[order]) > p.visit_gap])
    first = np.full(slot.max() + 1, np.inf)
    np.minimum.at(first, slot, times)
    shift = first[rng.permutation(len(first))] - first
    t2 = t + shift[slot[:len(t)]]
    sc2 = None
    if len(sc):
        sc2 = sc + shift[slot[len(t):], None]
        sc2 = sc2[np.argsort(sc2[:, 0], kind="stable")]
    o = np.argsort(t2, kind="stable")
    t2, f2, e2 = t2[o], f[o], e[o]
    _, bl = evaluate(t2, f2, e2, sc2, t2, p, zp)
    cand = [b for b in bl if b["candidate"]]
    out = dict(M=0, X=0, H=0, rows=[])
    if cand:
        pv = shuffle_rate(t2, f2, e2, int(source_id) + 1, sc2, p, zp, levels=tuple(b["n_event_visits"] for b in cand),
                          stop_at_first=True)["p"]
        for b, x in zip(cand, pv, strict=True):
            out[b["tier"]] += int(significant(b, x, p))
            out["rows"].append({**b, "shuffle_p": x, "significant": significant(b, x, p)})
    return out


# ---------------------------------------------------------------- where a source is, from its id

_JRLL = np.array([2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4])
_JPLL = np.array([1, 3, 5, 7, 0, 2, 4, 6, 1, 3, 5, 7])


def cell_radec(source_id) -> tuple[np.ndarray, np.ndarray]:
    """ICRS right ascension and declination (degrees) of the centre of a source's level-12 HEALPix cell (nested)."""
    h = np.atleast_1d(np.asarray(source_id, np.int64)) >> CELL_SHIFT[12]
    nside = 1 << 12
    face = h >> 24
    ix, iy = _compact(h & 0xFFFFFF).astype(np.int64), _compact((h & 0xFFFFFF) >> 1).astype(np.int64)
    jr = _JRLL[face] * nside - ix - iy - 1
    north, south = jr < nside, jr > 3 * nside
    nr = np.where(north, jr, np.where(south, 4 * nside - jr, nside))
    z = np.where(north, 1 - nr**2 / (3.0 * nside**2), np.where(south, nr**2 / (3.0 * nside**2) - 1, (2 * nside - jr) * 2 / (3.0 * nside)))
    kshift = np.where(north | south, 0, (jr - nside) & 1)
    jp = (_JPLL[face] * nr + ix - iy + 1 + kshift) // 2
    jp = np.where(jp > 4 * nside, jp - 4 * nside, np.where(jp < 1, jp + 4 * nside, jp))
    phi = (jp - (kshift + 1) * 0.5) * (np.pi / 2) / nr
    return np.degrees(phi) % 360, np.degrees(np.arcsin(z))
