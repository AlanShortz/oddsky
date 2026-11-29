"""The institution's regression tests: each check is a class of mistake Oddsky has made more than once, turned into code
that reads the whole repository. `oddsky doctor` runs them all.

A check here must be about a class, not an instance: it is written from the failures that taught it and then run on
every file that existed before it did. What it finds there, in files nobody had suspected, is the measure of whether it
generalises (see docs/research/2026-11/VERIFICATION.md for the first run).

Checks never edit anything. Old tables are part of the record; the report says which are damaged and why.
"""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

ID_HINT = re.compile(r"(source_?id|sourceid|gaia|cntr|designation_id|dr[234]_id|^id$|_id$)", re.I)
FLOAT_TEXT = re.compile(r"^\d(\.\d+)?[eE]\+?1[5-9]$|^\d{16,19}\.0+$")
INT_TEXT = re.compile(r"^\d{17,19}$")


@dataclass
class Finding:
    check: str
    path: str
    detail: str
    severity: str = "fail"  # fail | warn


# ---- 19-digit ids that went through a float ---------------------------------------------------------------------------

def float_spacing(n: int) -> int:
    """The gap between neighbouring float64 values at n (1 below 2^53)."""
    return 1 if n < 2 ** 53 else 2 ** (n.bit_length() - 53)


REAL_ID_ZERO_BITS = 7  # Gaia source ids end in seven zero bits (the component number), so a real one is a multiple of
#                        128 always, of 256 half the time, of 1024 one time in eight. Measured on 87,000 ids of H-0021;
#                        the first version of this check assumed 1 in 1024 and called sound tables damaged.


def looks_float_rounded(values: Iterable[str]) -> dict:
    """Among the distinct big integers of a column: how many are exact multiples of the float64 spacing at their size,
    how many real ids would be by chance, and the binomial probability of seeing that many. A 19-digit id that has been
    through a float is always such a multiple. Ids below 2^60 cannot be judged this way (the spacing is at most 128 and
    every real Gaia id is a multiple of 128): for those only the text form (1.23e+17, or a trailing .0) gives it away."""
    from scipy import stats as sps

    seen, as_float, example_float = set(), 0, None
    for v in values:
        v = v.strip()
        if FLOAT_TEXT.match(v):
            as_float += 1
            example_float = example_float or v
        elif INT_TEXT.match(v):
            seen.add(int(v))
    n = rounded = 0
    expect = 0.0
    for i in seen:
        sp = float_spacing(i)
        if sp > 2 ** REAL_ID_ZERO_BITS:
            n += 1
            rounded += i % sp == 0
            expect += 2 ** REAL_ID_ZERO_BITS / sp
    p = float(sps.binom.sf(rounded - 1, n, expect / n)) if n else 1.0
    return {"n": n, "rounded": rounded, "expected": expect, "p": p, "as_float": as_float, "example": example_float}


def check_float_ids(root: Path, files: Iterable[Path]) -> list[Finding]:
    """Identifier precision: Gaia and WISE ids are 19 digits, float64 holds 15.95. Lost at least eight times (H-0002
    BUG-2026-10-28 merged neighbouring stars' visits; H-0004, H-0007, H-0008 twice, H-0011, H-0012; found each time
    by an outside check, never by the code that had the bug)."""
    out = []
    for f in files:
        if f.suffix.lower() not in (".csv", ".tsv"):
            continue
        try:
            with open(f, newline="", encoding="utf-8", errors="replace") as fh:
                sample = fh.read(4096)
                fh.seek(0)
                delim = "\t" if f.suffix.lower() == ".tsv" or sample.count("\t") > sample.count(",") else ","
                rows = csv.reader(fh, delimiter=delim)
                header = next(rows, None)
                if not header:
                    continue
                cols: list[list[str]] = [[] for _ in header]
                for k, row in enumerate(rows):
                    if k >= 20000:
                        break
                    for j, v in enumerate(row[: len(header)]):
                        cols[j].append(v)
        except (OSError, csv.Error):
            continue
        for name, vals in zip(header, cols, strict=True):
            if not (ID_HINT.search(name) or any(INT_TEXT.match(v.strip()) for v in vals[:50])):
                continue
            r = looks_float_rounded(vals)
            if r["as_float"] and ID_HINT.search(name):
                out.append(Finding("float_ids", str(f.relative_to(root)),
                                   f"column '{name}': {r['as_float']} ids written as floats (e.g. {r['example']})"))
            elif r["n"] >= 3 and r["p"] < 1e-6:
                out.append(Finding("float_ids", str(f.relative_to(root)),
                                   f"column '{name}': {r['rounded']} of {r['n']} distinct ids are exact multiples of the "
                                   f"float64 spacing; real ids: {r['expected']:.1f} expected (p = {r['p']:.1e})"))
    return out


# ---- claims that cite nothing -------------------------------------------------------------------------------------------

def check_claims(root: Path, files: Iterable[Path]) -> list[Finding]:
    """A claim tagged observed or computed that cites no ledger call is an anecdote with a badge (CONTRIBUTING rule 2).
    A case called `interpreted` whose hypotheses make no prediction is not interpreted by the ladder's own definition."""
    out = []
    for f in files:
        if f.name != "case.yaml" or f.parent.parent.name != "cases":
            continue
        c = yaml.safe_load(f.read_text()) or {}
        claims = c.get("claims") or []
        bare = [x["id"] for x in claims if x.get("tag") in ("observed", "computed") and not x.get("calls") and not x.get("retracted")]
        if bare:
            out.append(Finding("claims_without_calls", str(f.relative_to(root)),
                               f"{len(bare)} of {len(claims)} claims are tagged observed/computed and cite no call: {', '.join(bare[:12])}"
                               + (" ..." if len(bare) > 12 else ""), "warn"))
        if c.get("status") == "interpreted" and not c.get("predictions"):
            out.append(Finding("ladder", str(f.relative_to(root)),
                               "status is 'interpreted' but the case holds no prediction (the ladder: an interpreted "
                               "hypothesis 'survives its strongest objection and makes a prediction')", "warn"))
        if c.get("status") == "validated" and not any((p.get("resolution") or {}).get("outcome") == "true"
                                                      for p in c.get("predictions") or []) and not list((f.parent / "reviews").glob("*")):
            out.append(Finding("ladder", str(f.relative_to(root)), "status is 'validated' with no prediction that came true and no review"))
    return out


# ---- seals --------------------------------------------------------------------------------------------------------------

SEAL_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|[^|]*\|\s*`([0-9a-f]{7,40})`\s*\|[^|]*\|\s*`([0-9a-f]{64})`\s*\|", re.M)


def check_seals(root: Path, files: Iterable[Path]) -> list[Finding]:
    """A sealed forecast must be byte for byte what it was at its sealing commit, there and now: a seal nobody
    re-checks is a table of hashes. Reads docs/SEALS.md; needs git."""
    out = []
    table = root / "docs" / "SEALS.md"
    if not table.exists():
        return out
    for path, commit, sha in SEAL_ROW.findall(table.read_text()):
        try:
            blob = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            out.append(Finding("seals", path, f"cannot read {commit}:{path} from git ({type(e).__name__}): untested, not passed", "warn"))
            continue
        if hashlib.sha256(blob).hexdigest() != sha:
            out.append(Finding("seals", path, f"sha256 at {commit} is not the recorded {sha[:12]}..."))
        now = root / path
        if not now.exists():
            out.append(Finding("seals", path, "sealed file is no longer in the tree"))
        elif hashlib.sha256(now.read_bytes()).hexdigest() != sha:
            out.append(Finding("seals", path, "sealed file was edited after its seal (the working tree differs from the sealed bytes)"))
    return out


CHECKS: dict[str, Callable[[Path, Iterable[Path]], list[Finding]]] = {
    "float_ids": check_float_ids, "claims": check_claims, "seals": check_seals}


def tracked_files(root: Path) -> list[Path]:
    try:
        names = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True).stdout.split(b"\0")
        return [root / n.decode() for n in names if n]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts]


def run(root: Path, only: list[str] | None = None) -> list[Finding]:
    files = [f for f in tracked_files(root) if f.exists()]
    out: list[Finding] = []
    for name, fn in CHECKS.items():
        if only and name not in only:
            continue
        out.extend(fn(root, files))
    return out


def load_known(root: Path) -> set[tuple[str, str]]:
    """Findings already recorded as part of the history (docs/doctor_known.yaml): reported, not failed on. The file is
    the list of damage we know about and chose to keep as evidence instead of quietly regenerating."""
    f = root / "docs" / "doctor_known.yaml"
    if not f.exists():
        return set()
    return {(k["check"], k["path"]) for k in (yaml.safe_load(f.read_text()) or {}).get("known", [])}


def as_dicts(findings: list[Finding]) -> list[dict]:
    return [asdict(f) for f in findings]
