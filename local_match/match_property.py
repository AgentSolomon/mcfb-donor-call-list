"""
Local-only property match for the donor call list.

Runs on the food bank's own computer. It reads:
  1. donor addresses exported from Raiser's Edge (ID, street, ZIP)
  2. the property file downloaded from the appraisal district (MCAD)
and writes ONE file: donor ID + a capacity band (A/B/C/D).
No names, no addresses and no dollar values go into the output.

It uses only Python's standard library and never touches the internet.

  python3 match_property.py DONOR_ADDRESSES.csv MCAD_FILE.csv capacity_bands.csv
"""
import csv, re, sys

# ---- Column names. Change these to match the real files. ----
DONOR_ID, DONOR_STREET, DONOR_ZIP = "constituent_id", "street", "zip"
MCAD_STREET, MCAD_ZIP, MCAD_VALUE = "situs_address", "situs_zip", "market_value"

# ---- Bands by home market value (staff can change these). ----
BANDS = [(1_000_000, "A"), (500_000, "B"), (250_000, "C"), (0, "D")]

WORDS = {"STREET": "ST", "DRIVE": "DR", "LANE": "LN", "ROAD": "RD", "AVENUE": "AVE",
         "BOULEVARD": "BLVD", "COURT": "CT", "CIRCLE": "CIR", "PLACE": "PL",
         "TRAIL": "TRL", "PARKWAY": "PKWY", "HIGHWAY": "HWY", "NORTH": "N",
         "SOUTH": "S", "EAST": "E", "WEST": "W"}

def clean(street, zipcode):
    """Turn '123 N. Oak Drive, Apt 4' + '77380-1234' into '123 N OAK DR|77380'."""
    s = street.upper()
    s = re.split(r"\b(APT|UNIT|STE|SUITE|#)\b", s)[0]     # drop apartment / unit
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = " ".join(WORDS.get(w, w) for w in s.split())
    return f"{s}|{zipcode.strip()[:5]}"

def band(value):
    for floor, letter in BANDS:
        if value >= floor:
            return letter

def main(donor_file, mcad_file, out_file):
    homes = {}
    with open(mcad_file, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                value = float(row[MCAD_VALUE].replace(",", "").replace("$", ""))
            except ValueError:
                continue
            key = clean(row[MCAD_STREET], row[MCAD_ZIP])
            homes[key] = max(value, homes.get(key, 0))

    counts = {}
    with open(donor_file, newline="", encoding="utf-8-sig") as f, \
         open(out_file, "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["constituent_id", "capacity_band"])
        for row in csv.DictReader(f):
            value = homes.get(clean(row[DONOR_STREET], row[DONOR_ZIP]))
            b = band(value) if value is not None else "no match"
            counts[b] = counts.get(b, 0) + 1
            w.writerow([row[DONOR_ID], b])          # ID and band only

    print(f"Read {len(homes):,} properties. Wrote {out_file}.")
    for b in ["A", "B", "C", "D", "no match"]:
        print(f"  {b:>8}: {counts.get(b, 0)} donors")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
