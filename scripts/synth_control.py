"""Validation on synthetic ground truth: does the dip-finder catch known dips and
stay quiet on a clean curve? ~80 days at 30-min cadence, 0.5% 11-day wobble,
0.1% white noise, three 1% transits, two NaN gaps. Cases: A clean,
B + 20% ~2-day dip, C + 5% ~1-day dip. Uses the original no-floor method."""
import argparse, warnings; warnings.filterwarnings("ignore")
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from dipfinder import flag_dips, runs

ap = argparse.ArgumentParser(); ap.add_argument("--out", default="."); a = ap.parse_args()
rng = np.random.default_rng(20261202)
N = 3840; t = np.arange(N) * 0.020833

def base():
    f = 1.0 + 0.005 * np.sin(2 * np.pi * t / 11.0 + 0.7) + rng.normal(0, 0.001, N)
    for c in (900, 1900, 3100): f[c - 6:c + 6] *= 0.99
    f[1500:1530] = np.nan; f[2600:2610] = np.nan
    return f

def dip(center, width, depth):
    return 1.0 - depth * np.exp(-0.5 * ((np.arange(N) - center) / (width / 2.5)) ** 2)

cases = {"A clean": base(), "B 20% dip": base() * dip(2200, 96, 0.20), "C 5% dip": base() * dip(2200, 48, 0.05)}
fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
for ax, (name, fr) in zip(axes, cases.items()):
    ok = ~np.isnan(fr); f, tt = fr[ok], t[ok]
    d, z, s = flag_dips(f, floor=0)
    print(f"{name}: sigma={s:.5f} flagged={int(d.sum())}")
    for r in runs(d):
        print(f"   run {tt[r[0]]:.1f}-{tt[r[-1]]:.1f} d ({len(r)} pts) min flux {f[r].min():.4f}")
    ax.plot(tt, f, ".", ms=1.2, color="#2c6e4f"); ax.plot(tt[d], f[d], "o", ms=4, color="#c0392b")
    ax.set_title(name, fontsize=14); ax.set_ylabel("Normalised flux", fontsize=13); ax.set_ylim(0.75, 1.02)
axes[-1].set_xlabel("Time (days)", fontsize=13); plt.tight_layout()
plt.savefig(f"{a.out}/synth-control.png", dpi=150); print("saved synth-control.png")
