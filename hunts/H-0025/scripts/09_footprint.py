"""The sky the run covered: the pixel list's area and Galactic latitudes -> work/footprint.json.

    uv run --with astropy-healpix python hunts/H-0025/scripts/09_footprint.py
"""
import json
import os

import numpy as np
from astropy.coordinates import SkyCoord
from astropy_healpix import HEALPix

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    pix = np.array([int(x) for x in open(os.path.join(HERE, "..", "..", "..", "infra", "gcp", "pixels_sky1.txt")).read().split()])
    lon, lat = HEALPix(nside=32, order="nested").healpix_to_lonlat(pix)
    b = np.abs(SkyCoord(lon, lat).galactic.b.deg)
    out = {"pixels": int(len(pix)), "area_deg2": round(len(pix) * 41252.96 / 12288, 1),
           "sky_fraction": round(len(pix) / 12288, 4), "abs_b_centre_min": round(float(b.min()), 2),
           "pixels_centre_below_10": int((b < 10).sum()), "pixels_centre_below_5": int((b < 5).sum()),
           "abs_b_median": round(float(np.median(b)), 1)}
    with open(os.path.join(HERE, "..", "work", "footprint.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(out)


if __name__ == "__main__":
    main()
