"""Cone-search VSX (via VizieR B/vsx/vsx) and SIMBAD around a position.

  python catalogue_check.py 356.5277 -16.6912

Uses the Harvard CfA mirrors of VizieR and SIMBAD over plain HTTPS (the main CDS hosts
were unavailable from where this was written). Radius: 60" for VSX, 30" for SIMBAD.
Check proper motion before trusting a match: fast-moving M dwarfs drift arcseconds per decade.
"""
import sys, urllib.parse, urllib.request

ra, dec = sys.argv[1], sys.argv[2]
vsx = ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?" +
       urllib.parse.urlencode({"-source": "B/vsx/vsx", "-c": f"{ra} {dec}", "-c.rs": "60"}))
sim = ("https://simbad.harvard.edu/simbad/sim-coo?" +
       urllib.parse.urlencode({"Coord": f"{ra} {dec}", "Radius": "0.5", "Radius.unit": "arcmin",
                               "output.format": "ASCII"}))
for name, url in [("VSX", vsx), ("SIMBAD", sim)]:
    print(f"===== {name}")
    txt = urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace")
    print("\n".join(l for l in txt.splitlines() if l and not l.startswith("#")))
