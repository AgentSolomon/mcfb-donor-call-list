"""
Local-only property match for the donor call list.

Runs on the food bank's own computer. It reads:
  1. donor addresses exported from Raiser's Edge (ID, street, ZIP)
  2. the property file downloaded from the appraisal district (MCAD)
and writes ONE file: donor ID + a capacity band (A/B/C/D) + whether the
property is the owner's homestead (a sign the address on file is still good).
No names, no addresses and no dollar values go into the output.

It uses only Python's standard library and never touches the internet.

The MCAD file can be:
  - the zip MCAD gives you (e.g. "Certified Appraisal Roll 2026 - 11252026.zip"),
    read straight from the zip, no unzipping needed
  - the *_APPRAISAL_INFO.TXT file from inside it (fixed-width text)
  - a CSV with the column names below

  python3 match_property.py DONOR_ADDRESSES.csv "Certified Appraisal Roll 2026 - 11252026.zip" capacity_bands.csv
"""
import csv, io, re, sys, zipfile

# ---- Column names. Change these to match the real files. ----
DONOR_ID, DONOR_STREET, DONOR_ZIP = "constituent_id", "street", "zip"
MCAD_STREET, MCAD_ZIP, MCAD_VALUE = "situs_address", "situs_zip", "market_value"

# ---- MCAD fixed-width layout (Legacy 8.0.33 Appraisal Export Layout).
# Positions are 1-based and inclusive, from the layout PDF. Check them against
# the PDF that comes with each year's file. Only these fields are read:
# the owner's name and mailing address are never touched.
FIXED = {
    "house_number": (4460, 4474),
    "street":       (1040, 1109),   # prefix + street name + suffix
    "zip":          (1140, 1149),
    "market_value": (4214, 4227),
    "homestead":    (2609, 2609),   # 'T' = homestead (owner lives there)
}
# Owner name (609-678, 4492-4561) and mailing address are never read.
# A property can appear once per owner; matching keeps one value per address.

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

def field(line, name):
    a, b = FIXED[name]
    return line[a - 1:b].strip()

def read_fixed(lines):
    """Yield (street, zip, value, homestead) from fixed-width lines."""
    for line in lines:
        if len(line) < 1150:
            continue
        line = line.rstrip("\r\n").ljust(4479)
        try:
            value = float(field(line, "market_value") or 0)
        except ValueError:
            continue
        street = f'{field(line, "house_number")} {field(line, "street")}'
        yield street, field(line, "zip"), value, field(line, "homestead") == "T"

def read_csv(f):
    for row in csv.DictReader(f):
        try:
            value = float(row[MCAD_VALUE].replace(",", "").replace("$", ""))
        except ValueError:
            continue
        yield row[MCAD_STREET], row[MCAD_ZIP], value, False

def properties(path):
    if path.lower().endswith(".zip"):
        z = zipfile.ZipFile(path)
        names = [n for n in z.namelist() if n.upper().endswith("APPRAISAL_INFO.TXT")]
        if not names:
            sys.exit("No *_APPRAISAL_INFO.TXT file inside the zip.")
        with z.open(names[0]) as raw:
            yield from read_fixed(io.TextIOWrapper(raw, encoding="latin-1"))
    elif path.lower().endswith(".txt"):
        with open(path, encoding="latin-1") as f:
            yield from read_fixed(f)
    else:
        with open(path, newline="", encoding="utf-8-sig") as f:
            yield from read_csv(f)

def main(donor_file, mcad_file, out_file):
    homes = {}      # address -> (is homestead, value); a homestead beats a rental at the same address
    for street, zipcode, value, hs in properties(mcad_file):
        if not street.strip() or value <= 0:
            continue
        key = clean(street, zipcode)
        homes[key] = max((hs, value), homes.get(key, (False, 0)))

    counts = {}
    with open(donor_file, newline="", encoding="utf-8-sig") as f, \
         open(out_file, "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["constituent_id", "capacity_band", "homestead"])
        for row in csv.DictReader(f):
            hit = homes.get(clean(row[DONOR_STREET], row[DONOR_ZIP]))
            b = band(hit[1]) if hit else "no match"
            hs = ("yes" if hit[0] else "no") if hit else ""
            counts[b] = counts.get(b, 0) + 1
            w.writerow([row[DONOR_ID], b, hs])      # ID, band, homestead only

    print(f"Read {len(homes):,} property addresses. Wrote {out_file}.")
    for b in ["A", "B", "C", "D", "no match"]:
        print(f"  {b:>8}: {counts.get(b, 0)} donors")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
