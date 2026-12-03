"""H-0028 step 0: the layout of Gaia DR4's bulk epoch photometry, from the two manifest files alone.

Reads no light curve. Inputs are ESA's own `_data_file_sizes.txt` and `_MD5SUM.txt` (fetched once, politely, from
https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/). Writes:

  work/layout.json        counts, bytes, the partition scheme, sha256 of both manifests
  work/regions.csv        one row per region: files, bytes, sectors, HEALPix level
  work/slice_regions.txt  the 1% slice: the two regions that hold the controls, then regions in the order of
                          sha256("H-0028 slice|" + region) until 1% of all bytes is reached

A region name is a HEALPix nested address: one hex digit for the base pixel (0-B), then one base-4 digit per level.
A Gaia source_id carries its level-12 nested pixel in its top bits (source_id >> 35), so the region of any source
follows from its id and nothing else.

    python hunts/H-0028/scripts/00_layout.py /path/to/manifests
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HUNT = Path(__file__).resolve().parents[1]
BASE_URL = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
SLICE_FRACTION = 0.01
CONTROLS = {"OS-0014": 6733428488637673984, "Josh's star": 420785642573832576}
PAT = re.compile(r"region=(\w+)/sector_(\d+)/EpochPhotometry_\w+_(\d+)_(\d+)\.parquet$")


def region_address(source_id: int) -> str:
    """The full level-12 address of a source: base pixel as a hex digit, then 12 base-4 digits."""
    h = source_id >> 35
    base, rem = divmod(h, 4**12)
    return f"{base:X}" + "".join(str((rem >> (2 * (11 - i))) & 3) for i in range(12))


def region_of(source_id: int, regions: set[str]) -> str:
    addr = region_address(source_id)
    hits = [addr[:n] for n in range(2, 14) if addr[:n] in regions]
    if len(hits) != 1:
        raise ValueError(f"{source_id}: {len(hits)} regions match {addr}")
    return hits[0]


def main(manifest_dir: str) -> None:
    d = Path(manifest_dir)
    sizes_txt, md5_txt = d / "_data_file_sizes.txt", d / "_MD5SUM.txt"
    regions: dict[str, dict] = defaultdict(lambda: {"files": 0, "bytes": 0, "sectors": set()})
    n_files = total = 0
    for line in sizes_txt.read_text().splitlines():
        path, size = line.split("\t")
        m = PAT.search(path)
        if not m:
            raise ValueError(f"unexpected manifest line: {line!r}")
        r = regions[m.group(1)]
        r["files"] += 1
        r["bytes"] += int(size)
        r["sectors"].add(m.group(2))
        n_files += 1
        total += int(size)
    n_md5 = sum(1 for _ in md5_txt.open())
    area = sum(4.0 ** -(len(k) - 1) for k in regions) / 12

    names = set(regions)
    control_regions = {name: region_of(sid, names) for name, sid in CONTROLS.items()}
    chosen = list(dict.fromkeys(control_regions.values()))
    got = sum(regions[r]["bytes"] for r in chosen)
    order = sorted(names - set(chosen), key=lambda r: hashlib.sha256(f"H-0028 slice|{r}".encode()).hexdigest())
    for r in order:
        if got >= SLICE_FRACTION * total:
            break
        chosen.append(r)
        got += regions[r]["bytes"]

    work = HUNT / "work"
    work.mkdir(exist_ok=True)
    with (work / "regions.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["region", "healpix_level", "files", "bytes", "sectors", "in_slice"])
        for k in sorted(regions):
            v = regions[k]
            w.writerow([k, len(k) - 1, v["files"], v["bytes"], len(v["sectors"]), int(k in chosen)])
    (work / "slice_regions.txt").write_text("\n".join(chosen) + "\n")
    layout = {
        "source": BASE_URL,
        "manifests": {p.name: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                      for p in (sizes_txt, md5_txt)},
        "data_files": n_files,
        "md5_lines": n_md5,
        "bytes": total,
        "regions": len(regions),
        "regions_by_healpix_level": {str(n - 1): sum(1 for k in regions if len(k) == n)
                                     for n in sorted({len(k) for k in regions})},
        "sky_fraction_covered_by_regions": area,
        "control_regions": control_regions,
        "slice": {"fraction_target": SLICE_FRACTION, "regions": len(chosen), "files": sum(regions[r]["files"] for r in chosen),
                  "bytes": got, "fraction_of_bytes": got / total},
    }
    (work / "layout.json").write_text(json.dumps(layout, indent=1) + "\n")
    print(json.dumps(layout, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
