"""
Neighborhood giving by ZIP code, from the IRS's free ZIP code file.

Download (no sign-in, no names in it, just totals per ZIP):
  https://www.irs.gov/pub/irs-soi/23zpallagi.csv
  (page: https://www.irs.gov/statistics/soi-tax-stats-individual-income-tax-statistics-2023-zip-code-data-soi)

  python3 zip_giving.py 23zpallagi.csv TX zip_giving.csv

For every ZIP in the state it writes:
  zip, tax_returns, avg_income, pct_who_give, avg_gift, giving_grade
  - pct_who_give: share of tax returns that list charity gifts
  - avg_gift: average charity gift among those returns
  - giving_grade: High / Mid / Low compared with every other ZIP in the state
This is about whole ZIP codes, never one person. Standard Python only; no internet.
"""
import csv, sys

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0

def main(irs_file, state, out_file):
    z = {}
    with open(irs_file, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            row = {k.strip().upper(): v for k, v in row.items()}
            if row.get("STATE", "").strip().upper() != state.upper():
                continue
            code = row["ZIPCODE"].strip().zfill(5)
            if code in ("00000", "99999"):          # state total / "other"
                continue
            t = z.setdefault(code, [0.0, 0.0, 0.0, 0.0])   # returns, income $K, givers, gifts $K
            t[0] += num(row["N1"]); t[1] += num(row["A00100"])
            t[2] += num(row["N19700"]); t[3] += num(row["A19700"])
    rows = []
    for code, (n, inc, ng, gifts) in z.items():
        if n < 100:                                   # too few returns to say anything
            continue
        rows.append([code, int(n), round(inc * 1000 / n), round(ng / n, 3),
                     round(gifts * 1000 / ng) if ng else 0])
    gifts = sorted(r[4] for r in rows)
    hi, lo = gifts[int(len(gifts) * 0.8)], gifts[int(len(gifts) * 0.4)]
    with open(out_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["zip", "tax_returns", "avg_income", "pct_who_give", "avg_gift", "giving_grade"])
        for r in sorted(rows):
            w.writerow(r + ["High" if r[4] >= hi else "Mid" if r[4] >= lo else "Low"])
    print(f"Wrote {len(rows):,} {state} ZIP codes to {out_file}. High = avg gift ${hi:,}+, Low = under ${lo:,}.")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
