"""TESS Sector 2 pass: run the dip-finder (1% floor) over a folder of SPOC 2-min
light curves and write one CSV row per star.
  python tess_sector_pass.py --data data/tess-s2 --csv sector2-pass.csv"""
import argparse, glob, os, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, lightkurve as lk
from dipfinder import flag_dips, runs

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/tess-s2"); ap.add_argument("--csv", default="sector2-pass.csv")
ap.add_argument("--floor", type=float, default=0.01); a = ap.parse_args()
rows = []
for path in sorted(glob.glob(os.path.join(a.data, "*-s0002-*-s_lc.fits"))):
    tic = str(int(os.path.basename(path).split("-")[2]))
    lc = lk.read(path).remove_nans().normalize(); f = lc.flux.value
    d, z, s = flag_dips(f, floor=a.floor); rr = runs(d)
    rows.append(dict(tic=tic, n=len(f), sigma=round(float(s), 5), nflag=int(d.sum()),
                     nruns=len(rr), deepest_pct=round(float((1 - f.min()) * 100), 2)))
    if rr: print(f"TIC {tic}: {len(rr)} flagged run(s)")
df = pd.DataFrame(rows); df.to_csv(a.csv, index=False)
print(f"{len(df)} stars scanned, {int((df.nruns > 0).sum())} with flagged dip runs; "
      f"median sigma {df.sigma.median():.4f}; median deepest {df.deepest_pct.median():.2f}%")
print(df.sort_values("deepest_pct", ascending=False).head(6).to_string(index=False))
