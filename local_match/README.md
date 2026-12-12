# Home value grades (runs only on the food bank's computer)

Big charities guess how much a donor *could* give by looking at things like home value. This folder does a simple, safe version of that.

## The idea in plain words
1. The food bank downloads the property file from the Montgomery Central Appraisal District (MCAD). It's public, and it lists every property's address and market value.
2. They export donor **ID + street + ZIP** from Raiser's Edge. No names needed.
3. They run `match_property.py` **on their own computer**. It matches each donor's address to a property and turns the value into a grade:
   - A: $1M+ home
   - B: $500K+
   - C: $250K+
   - D: under $250K
4. The only file that comes out is **donor ID + grade**. No names, no addresses, no dollar amounts.
5. They load that file into the call list page. It adds a "Could give more" pile: donors with an A or B grade who have given less than $1,000.

The script uses only standard Python and never connects to the internet. Claude never sees names or addresses.

## Run it
Point it straight at the zip MCAD gives you. It doesn't need to be unzipped:
```
python3 match_property.py DONOR_ADDRESSES.csv "Certified Appraisal Roll 2026 - 11252026.zip" capacity_bands.csv
```
It also takes the `*_APPRAISAL_INFO.TXT` file from inside the zip, or a CSV.

**What it reads from the MCAD file.** It reads only these fields, using the 1-based positions in MCAD's Legacy 8.0.33 Appraisal Export Layout:
- house number (4460-4474)
- street (1040-1109)
- ZIP (1140-1149)
- market value (4214-4227)
- homestead flag (2609)

It never reads the owner's name or mailing address. If a new year's layout PDF lists different positions, change `FIXED` at the top of the script.
Try it on the made-up sample, which is in the same fixed-width zip format:
```
python3 match_property.py sample/donor_addresses_FAKE.csv sample/FAKE_Appraisal_Roll.zip sample/capacity_bands.csv
```

## Before using real data
- **Get the MCAD file.** Download the certified appraisal roll from https://mcad-tx.org/appraisal-data-exports. It's a zip of fixed-width text files (about 376 MB for 2026).
- **Get approval.** The food bank's rules for donor data aren't settled yet. Someone in charge should approve this before it's used.
- **Know the limits.** Matching misses some donors (P.O. boxes, typos, renters, businesses). A grade is a hint, not a fact. A person decides who to contact.

## Sample files
Everything in `sample/` is invented: fake street names ("Practice Pine Dr"), fake values, attached to the contest's invented donor IDs. No real people or places.

## Foundation size (optional, organizations only)
`foundation_size.py` grades the food bank's **foundation** donors from the IRS's free public list of nonprofits (Exempt Organizations Business Master File, `eo_tx.csv` from https://www.irs.gov/pub/irs-soi/eo_tx.csv). These are organizations, not people.

```
python3 -I foundation_size.py eo_tx.csv foundation_donors.csv foundation_bands.csv
```

- Input: the IRS file, plus a small export of foundation donors (`constituent_id`, and `ein` or `org_name`). Matching uses the EIN first, then the name.
- Output: `constituent_id, foundation_band, private_foundation`. Band A = assets $10M+, B = $1M+, C = $250K+, D = smaller or not found. No names and no dollar amounts.
- `private_foundation = yes` means a grant-making foundation (IRS code 04). These must file a public Form 990-PF that lists every grant they made.
- Try it on fake data: `python3 -I foundation_size.py sample/irs_eo_FAKE.csv sample/foundation_donors_FAKE.csv out.csv`
