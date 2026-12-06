"""Fetch the public light curves used here from the AWS Open Data mirror of MAST
(bucket `stpubdata`, plain HTTPS, no account or key). Data are NASA public data.

  python fetch_data.py kepler            # Kepler KIC 8462852, Q8/Q16/Q17
  python fetch_data.py tess --n 40       # first N TESS Sector 2 SPOC 2-min LCs
"""
import argparse, os, re, urllib.request, xml.etree.ElementTree as ET

BASE = "https://stpubdata.s3.amazonaws.com/"
KEPLER = ["kplr008462852-2010355172524_llc.fits",   # Q8 (quiet)
          "kplr008462852-2013011073258_llc.fits",   # Q16 (quiet)
          "kplr008462852-2013098041711_llc.fits"]   # Q17 (D1500 dips)


def get(key, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, os.path.basename(key))
    if not os.path.exists(dest):
        for attempt in range(3):
            try:
                urllib.request.urlretrieve(BASE + key, dest); break
            except Exception as e:
                print("retry", key, e)
    return dest


def list_tess(n, prefix="tess/public/tid/00/000/000/"):
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    url = BASE + "?list-type=2&prefix=" + prefix
    root = ET.fromstring(urllib.request.urlopen(url).read())
    keys = [k.text for k in root.findall(".//s3:Key", ns)]
    return [k for k in keys if re.search(r"-s0002-\d{16}-\d{4}-s_lc\.fits$", k)][:n]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["kepler", "tess"])
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    if a.which == "kepler":
        for fn in KEPLER:
            print(get("kepler/public/lightcurves/0084/008462852/" + fn, os.path.join(a.out, "kepler")))
    else:
        for k in list_tess(a.n):
            print(get(k, os.path.join(a.out, "tess-s2")))
