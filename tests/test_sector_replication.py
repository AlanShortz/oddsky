"""sector_replication: a periodic signal must reappear in independent TESS sectors."""
import numpy as np
import pandas as pd

from oddsky.case.model import Case, Target
from oddsky.case.store import CaseStore
from oddsky.tools import Toolbox


def _tess_case(tmp_path, monkeypatch, amp, rng, name="OS-0002"):
    monkeypatch.setenv("ODDSKY_HOME", str(tmp_path))
    (tmp_path / "cases").mkdir(exist_ok=True)
    store = CaseStore(tmp_path / "cases" / name)
    store.save(Case(id=name, title="synthetic TESS star", target=Target(name="Synth-T", ra=270.0, dec=66.5)))
    parts = []
    for k in range(8):
        t = 59000 + 30 * k + np.arange(0, 25, 2 / 60 / 24 * 10)  # 20-min cadence, 25-day sectors
        y = amp * np.sin(2 * np.pi * t / 3.7) + rng.normal(0, 0.001, t.size)
        parts.append(pd.DataFrame(dict(t_mjd=t, mag=y, err=0.001, band="TESS", survey="TESS", flag="",
                                       camera=f"S{k + 1}", quality=0, n=1)))
    store.write_series("tess", pd.concat(parts))
    return store


def test_real_rotation_is_reproduced(tmp_path, monkeypatch, rng):
    _tess_case(tmp_path, monkeypatch, 0.004, rng)
    r = Toolbox(author="test").sector_replication("OS-0002")
    assert r["verdict"] == "reproduced" and abs(r["period"] / 3.7 - 1) < 0.05


def test_pure_noise_is_not_reproduced(tmp_path, monkeypatch, rng):
    _tess_case(tmp_path, monkeypatch, 0.0, rng)
    r = Toolbox(author="test").sector_replication("OS-0002")
    assert r["verdict"] in ("no candidate", "not reproduced")
