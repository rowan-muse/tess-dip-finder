"""Plot one TESS light curve (for looking at a star by eye).
  python plot_star.py data/tess-s2/<file>.fits --out tic-NNN.png"""
import argparse, os, warnings; warnings.filterwarnings("ignore")
import lightkurve as lk
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ap = argparse.ArgumentParser(); ap.add_argument("fits"); ap.add_argument("--out"); a = ap.parse_args()
tic = str(int(os.path.basename(a.fits).split("-")[2]))
lc = lk.read(a.fits).remove_nans().normalize()
plt.figure(figsize=(10, 5)); plt.plot(lc.time.value, lc.flux.value, ".", ms=1.5, color="#2c6e4f")
plt.xlabel("Time (BTJD days)", fontsize=13); plt.ylabel("Normalised flux", fontsize=13)
plt.title(f"TIC {tic} - TESS Sector 2", fontsize=14); plt.tight_layout()
plt.savefig(a.out or f"tic-{tic}.png", dpi=150); print("saved", a.out or f"tic-{tic}.png")
