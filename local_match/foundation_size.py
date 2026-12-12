"""Grade foundation donors by size, from the IRS's free public list of nonprofits.

Runs only on the food bank's computer. Nothing is sent anywhere, and no AI is used.

Inputs:
  1. eo_tx.csv, the IRS Exempt Organizations Business Master File for Texas
     (free: https://www.irs.gov/pub/irs-soi/eo_tx.csv). Add other states' files if needed.
  2. A small CSV of the food bank's FOUNDATION donors only, exported from Raiser's Edge:
     constituent_id, plus ein (best) or org_name.
     These are organizations, not people.

Output: constituent_id, foundation_band, private_foundation (no names, no dollar amounts).
  Band A = assets $10M+, B = $1M+, C = $250K+, D = smaller or unknown.
  private_foundation = yes when the IRS foundation code is 04
  (a grant-making foundation that must file a public 990-PF listing every grant).

Usage: python3 -I foundation_size.py eo_tx.csv foundation_donors.csv out.csv
"""
import csv, re, sys

def norm(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    s = re.sub(r"\b(the|inc|incorporated|corp|corporation|co|llc|trust|fdn|fund)\b", " ", s)
    return " ".join(s.replace("foundation", " ").split())

def band(assets):
    return "A" if assets >= 10_000_000 else "B" if assets >= 1_000_000 else "C" if assets >= 250_000 else "D"

def main(eo_files, donors_path, out_path):
    by_ein, by_name = {}, {}
    n = 0
    for path in eo_files:
        with open(path, newline="", encoding="latin-1") as f:
            for r in csv.DictReader(f):
                n += 1
                try: assets = int(r.get("ASSET_AMT") or 0)
                except ValueError: assets = 0
                rec = (assets, (r.get("FOUNDATION") or "").strip() == "04")
                ein = re.sub(r"\D", "", r.get("EIN") or "")
                if ein: by_ein[ein] = rec
                k = norm(r.get("NAME"))
                if k and (k not in by_name or assets > by_name[k][0]): by_name[k] = rec
    print(f"Read {n:,} IRS nonprofit records.")
    hits = 0
    with open(donors_path, newline="", encoding="utf-8-sig") as f, open(out_path, "w", newline="") as o:
        w = csv.writer(o); w.writerow(["constituent_id", "foundation_band", "private_foundation"])
        for d in csv.DictReader(f):
            ein = re.sub(r"\D", "", d.get("ein") or "")
            rec = by_ein.get(ein) if ein else None
            if rec is None: rec = by_name.get(norm(d.get("org_name")))
            if rec: hits += 1
            assets, pf = rec if rec else (0, False)
            w.writerow([d["constituent_id"], band(assets) if rec else "D", "yes" if pf else "no"])
    print(f"Matched {hits} foundation donors. Wrote {out_path} (IDs and grades only).")

if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    main(sys.argv[1:-2], sys.argv[-2], sys.argv[-1])
