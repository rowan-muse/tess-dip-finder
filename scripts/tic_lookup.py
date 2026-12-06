"""Look up stellar parameters in the TESS Input Catalog (MAST, via astroquery)."""
import sys
from astroquery.mast import Catalogs
for tic in sys.argv[1:] or ["2761472", "2760710"]:
    r = Catalogs.query_object(f"TIC {tic}", catalog="TIC")
    r = r[r["ID"] == tic][0]
    print(f"TIC {tic}: Teff {r['Teff']} K, radius {r['rad']:.3f} Rsun, mass {r['mass']:.3f} Msun, Tmag {r['Tmag']:.2f}")
