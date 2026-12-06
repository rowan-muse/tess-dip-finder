"""Periodogram + sanity checks for one TESS light curve (used on TIC 2760710 = TOI-227).

  python rotation_check.py data/tess-s2/<file for TIC 2760710>.fits --event 1364.10 --outdir ../plots

Does:
  1. Lomb-Scargle periodogram (0.1-15 d). Best period, half-width-at-half-max as a rough uncertainty.
  2. Period stability: separate periodograms of the first and second half of the sector
     (a spot signal can drift; an eclipsing binary should not).
  3. Phase-fold on P and on 2P, plotting alternate cycles separately (odd/even). If the true
     signal were a binary at 2P, the two halves of the 2P fold would differ in depth.
  4. Optional: zoom on a catalogued event time (--event, BTJD) and report the local dip depth
     after removing the spot wave with a short rolling median, plus what dipfinder.py flags there.
"""
import argparse, os, warnings; warnings.filterwarnings("ignore")
import numpy as np
import lightkurve as lk
from astropy.timeseries import LombScargle
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import pandas as pd
from dipfinder import flag_dips, runs

ap = argparse.ArgumentParser()
ap.add_argument("fits"); ap.add_argument("--event", type=float); ap.add_argument("--outdir", default=".")
a = ap.parse_args()
tic = str(int(os.path.basename(a.fits).split("-")[2]))
lc = lk.read(a.fits).remove_nans().normalize()
t, y = lc.time.value, lc.flux.value

def best(tt, yy):
    fr = np.linspace(1 / 15, 1 / 0.1, 200000)
    p = LombScargle(tt, yy).power(fr)
    i = int(np.argmax(p)); half = p[i] / 2
    j = i
    while j > 0 and p[j] > half: j -= 1
    k = i
    while k < len(p) - 1 and p[k] > half: k += 1
    return fr, p, 1 / fr[i], (1 / fr[j] - 1 / fr[k]) / 2, p[i]

fr, p, P, dP, pw = best(t, y)
print(f"TIC {tic}: best period {P:.4f} d, rough uncertainty (HWHM) +/- {dP:.3f} d, LS power {pw:.3f}")
mid = np.median(t)
for name, m in [("first half", t < mid), ("second half", t >= mid)]:
    _, _, Ph, dPh, _ = best(t[m], y[m])
    print(f"  {name}: {Ph:.4f} +/- {dPh:.3f} d")

plt.figure(figsize=(10, 5)); plt.plot(1 / fr, p, color="#2c6e4f")
plt.xscale("log"); plt.axvline(P, ls="--", color="#b5462f")
plt.xlabel("Period (days)", fontsize=13); plt.ylabel("Lomb-Scargle power", fontsize=13)
plt.title(f"TIC {tic}: periodogram, peak at {P:.3f} d", fontsize=14); plt.tight_layout()
plt.savefig(os.path.join(a.outdir, f"tic-{tic}-periodogram.png"), dpi=150); plt.close()

# phase folds: P, and 2P with odd/even cycles split
fig, ax = plt.subplots(1, 1, figsize=(10, 5))
ph2 = ((t - t[0]) / (2 * P)) % 1
b = np.linspace(0, 1, 101); c = (b[1:] + b[:-1]) / 2
binned = [np.nanmedian(y[(ph2 >= b[i]) & (ph2 < b[i + 1])]) for i in range(100)]
ax.plot(ph2, y, ".", ms=0.8, color="#9bbfae", alpha=0.5)
ax.plot(c, binned, "-", color="#2c6e4f", lw=2)
ax.set_xlabel(f"Phase at 2P = {2*P:.3f} d (cycle A: 0-0.5, cycle B: 0.5-1)", fontsize=13)
ax.set_ylabel("Normalised flux", fontsize=13)
ax.set_title(f"TIC {tic}: folded at twice the period (odd/even check)", fontsize=14)
plt.tight_layout(); plt.savefig(os.path.join(a.outdir, f"tic-{tic}-fold-2P.png"), dpi=150); plt.close()
bA, bB = np.array(binned[:50]), np.array(binned[50:])
print(f"  2P fold: cycle A min {bA.min():.4f} max {bA.max():.4f}; cycle B min {bB.min():.4f} max {bB.max():.4f}; "
      f"rms difference A-B {np.sqrt(np.mean((bA-bB)**2)):.4f}")

if a.event:
    w = (t > a.event - 0.6) & (t < a.event + 0.6)
    trend = pd.Series(y).rolling(181, center=True, min_periods=30).median().values  # ~6 h
    d = y / trend
    near = (t > a.event - 0.1) & (t < a.event + 0.1)
    dip, z, sig = flag_dips(y)
    print(f"  event {a.event}: raw min {y[near].min():.4f} at {t[near][np.argmin(y[near])]:.3f}; "
          f"min after 6-h detrend {d[near].min():.4f} (~{(1-np.nanmin(d[near]))*100:.1f}% dip); "
          f"global robust sigma {sig:.4f}; dipfinder runs touching window: "
          f"{sum(1 for r in runs(dip) if np.any(near[r]))}; min z there {np.nanmin(z[near]):.1f}")
    plt.figure(figsize=(10, 5)); plt.plot(t[w], y[w], ".", ms=2, color="#2c6e4f")
    plt.plot(t[w], trend[w], "-", color="#b5462f", lw=1.5, label="6-h rolling median")
    plt.axvline(a.event, ls=":", color="k"); plt.legend(fontsize=12)
    plt.xlabel("Time (BTJD days)", fontsize=13); plt.ylabel("Normalised flux", fontsize=13)
    plt.title(f"TIC {tic}: zoom on catalogued single-transit time {a.event}", fontsize=14)
    plt.tight_layout(); plt.savefig(os.path.join(a.outdir, f"tic-{tic}-event-zoom.png"), dpi=150); plt.close()
