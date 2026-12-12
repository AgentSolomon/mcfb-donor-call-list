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
```
python3 match_property.py DONOR_ADDRESSES.csv MCAD_FILE.csv capacity_bands.csv
```
Try it on the made-up sample:
```
python3 match_property.py sample/donor_addresses_FAKE.csv sample/mcad_property_FAKE.csv sample/capacity_bands.csv
```

## Before using real data
- **Get the MCAD file.** MCAD lists "Appraisal Data Exports" at https://mcad-tx.org/appraisal-data-exports. We couldn't open that page from our build machine, so check the format there. Many Texas appraisal districts ship a fixed-width "appraisal export" text file (for example [Travis CAD's layout](https://traviscad.org/wp-content/largefiles/Legacy8.0.25-Appraisal%20Export%20Layout-v2Revised.pdf)). If MCAD's file is fixed-width, save it as a CSV first, or add a small reader. Then set the column names at the top of the script.
- **Get approval.** The food bank's rules for donor data aren't settled yet. Someone in charge should approve this before it's used.
- **Know the limits.** Matching misses some donors (P.O. boxes, typos, renters, businesses). A grade is a hint, not a fact. A person decides who to contact.

## Sample files
Everything in `sample/` is invented: fake street names ("Practice Pine Dr"), fake values, attached to the contest's invented donor IDs. No real people or places.
