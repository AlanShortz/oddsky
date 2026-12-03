"""Add the Gaia DR4 binary-orbit lookup (ctx["gaia_dr4_orbits"]) to existing cases without refetching anything else.

The Skeptic's binary_orbits check reads it; cases opened before it existed report "skip". Only cases with a Gaia target
are touched, and a failed query never overwrites an earlier answer.
    uv run python scripts/backfill_dr4_orbits.py [OS-0001 ...]
"""
import sys

from oddsky.case.store import CaseStore
from oddsky.data import gaia
from oddsky.paths import cases_dir


def main(ids: list[str]) -> None:
    dirs = [cases_dir() / i for i in ids] if ids else sorted(cases_dir().glob("OS-*"))
    for d in dirs:
        s = CaseStore(d)
        ctx = s.context()
        t = s.load().target
        if t is None or t.ra is None or not t.gaia_source_id:
            print(d.name, "no Gaia target: skipped")
            continue
        orb = gaia.dr4_orbits(float(t.ra), float(t.dec))
        orb["target_source_id"] = int(t.gaia_source_id)
        if orb["status"] == "ok" or (ctx.get("gaia_dr4_orbits") or {}).get("status") != "ok":
            ctx["gaia_dr4_orbits"] = orb
            s.write_context(ctx)
        print(d.name, orb["status"], len(orb["orbits"]), "orbits")


if __name__ == "__main__":
    main(sys.argv[1:])
