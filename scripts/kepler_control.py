"""Real-data control: KIC 8462852 (Boyajian's star), Kepler PDCSAP flux.
Q17 holds the D1500 dip complex; Q8 and Q16 are quiet quarters.
  python kepler_control.py --data data/kepler --floor 0      # original method
  python kepler_control.py --data data/kepler --floor 0.01   # with 1% floor"""
import argparse, glob, os, warnings; warnings.filterwarnings("ignore")
import numpy as np, lightkurve as lk
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from dipfinder import flag_dips, runs

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/kepler"); ap.add_argument("--floor", type=float, default=0.01)
ap.add_argument("--out", default="."); a = ap.parse_args()
for path in sorted(glob.glob(os.path.join(a.data, "kplr008462852-*_llc.fits"))):
    lc = lk.read(path).remove_nans().normalize(); t, f = lc.time.value, lc.flux.value
    d, z, s = flag_dips(f, floor=a.floor)
    print(f"{os.path.basename(path)}: BKJD {t.min():.1f}-{t.max():.1f} n={len(f)} sigma={s:.5f} "
          f"flagged={int(d.sum())} min flux {f.min():.4f} at {t[np.argmin(f)]:.1f}")
    for r in runs(d):
        print(f"   run BKJD {t[r[0]]:.1f}-{t[r[-1]]:.1f} ({len(r)} pts) {(1 - f[r].min()) * 100:.1f}% dip")
    if "2013098041711" in path:
        plt.figure(figsize=(10, 5))
        plt.plot(t, f, ".", ms=1.5, color="#2c6e4f", label="PDCSAP flux (normalised)")
        plt.plot(t[d], f[d], "o", ms=4, color="#c0392b", label="flagged dip")
        plt.xlabel("Time (BKJD days)", fontsize=13); plt.ylabel("Normalised flux", fontsize=13)
        plt.title("KIC 8462852 (Boyajian's star) - Kepler Q17, D1500 dips", fontsize=14)
        plt.legend(fontsize=12); plt.tight_layout(); plt.savefig(f"{a.out}/kepler-q17-d1500.png", dpi=150)
