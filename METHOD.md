# Highest-value donors: who matters most, and who's slipping
Problem 2 exploration, MCFB Impact Lab, Dec 12 2026. Sample data only (invented donors). Donor IDs only: names are dropped on load and never used.
Data as of Dec 8 2026 (last gift in the export). Fiscal year runs July to June, so FY27 started Jul 1 2026.

## Method (step by step)
1. **Load the export, drop names.** `display_name` is removed the moment the file is read. Everything below is by `constituent_id`.
2. **Remove do-not-solicit (33).** One of them (C106473, about $28,900 since 2024) would otherwise be a top-10 donor. It stays off every list.
3. **Add up each donor's gifts** from `p2_gifts.csv` (not the summary columns): total since Jan 2024, largest single gift, giving by fiscal year (FY25, FY26, FY27 so far), what they had given by this date last year (Jul 1 to Dec 8 2025), and their gift last holiday season (Oct 15 to Dec 31 2025).
4. **Tier by dollars, a capacity signal from giving alone.**
   - Major: largest single gift of $5,000 or more, or $9,000+ since 2024 (top 2%). **21 donors.**
   - Mid-level: $2,000+ since 2024. **65 donors.**
   - These 86 donors (10% of givers) gave **76% of all dollars**.
   - Gifts of stock, DAF grants and foundation grants are shown as a capacity clue, which is how wealth-screening tools read them.
5. **RFM score 1-5** (recency, frequency, money; 5 = best quintile), the standard fundraising ranking.
6. **One status per donor**, in this order:
   - Monthly card failed
   - **Due now**: gave last holiday, nothing yet this fiscal year
   - **Lapsed**: gave FY26, nothing yet FY27
   - **Lapsed 18+ months**: last gift FY25 or earlier
   - **Behind pace**: FY27 so far under half of what they'd given by this date last year
   - Ended monthly gift
   - On track
7. **Who touched them.** Last call, meeting, tour or event conversation in the contact log. Thank-you cards don't count.

Checks against the brief: 369 lapsed (FY26 yes, FY27 no) matches the brief's 369; 9 card failures match.

## Result
**52 of the 86 high-value donors are not on track.** Together they gave **$273,550 in FY26**. $198,980 of that is from donors who gave in FY26 and nothing yet this year. **47 of the 86 have never had a call, meeting or tour logged**, and 33 of those have no staff owner either (mostly businesses).

### Call first: high-value donors at risk, by FY26 dollars at stake
| # | Donor ID | Type | FY26 | FY27 so far | Why now |
|---|---|---|---|---|---|
| 1 | C106492 | Individual | $36,410 | $0 | One $36,410 DAF grant in May 2026, nothing since. No personal contact ever logged. |
| 2 | C106459 | Household | $36,205 | $4,280 | Gave $36,205 on Dec 2 last year. This year: one $4,280 stock gift. |
| 3 | C107433 | Foundation | $26,370 | $2,615 | Grant fell from $26,370 to $2,615. Ask about their grant cycle. |
| 4 | C106479 | Individual | $25,990 | $0 | $9,220 in stock last holiday plus $16,770 in June. Nothing yet this season. |
| 5 | C106476 | Household | $22,945 | $0 | $18,450 DAF grant last Nov 24. Nothing yet. Never personally contacted. |
| 6 | C107451 | Foundation | $21,170 | $0 | $16,780 grant in June 2026. Nothing this fiscal year. |
| 7 | C107448 | Foundation | $17,590 | $0 | Two grants in FY26 totaling $17,590. Nothing this fiscal year. |
| 8 | C107456 | Foundation | $14,815 | $0 | Annual grant each fall (Oct 2024, Sep 2025). This fall's grant hasn't come. |
| 9 | C106489 | Individual | $9,980 | $0 | $9,980 DAF grant in FY26. Nothing yet. |
| 10 | C106485 | Individual | $7,700 | $0 | First and only gift: $7,700 last holiday. Second-year renewal is the risky one. |
| 11 | C107267 | Business | $5,505 | $0 | 4 gifts in FY26. No owner, never contacted. |
| 12 | C107245 | Business | $5,375 | $0 | $5,375 last holiday. No owner, never contacted. |
| 13 | C107392 | Business | $5,065 | $0 | No owner, never contacted. |
| 14 | C107388 | Business | $3,760 | $580 | Behind pace. No owner, never contacted. |
| 15 | C107365 | Business | $3,490 | $0 | No owner, never contacted. |

### Win back: big donors quiet for 18+ months
- C107461 (foundation): $59,055 since 2024, last grant $8,465 in Apr 2025.
- C106499 (individual): $40,635, mostly stock, last gift May 2025. Never contacted.
- C106486 (individual): $16,860 in stock, last gift FY25.
- C107437 (foundation): $15,945, one grant in FY25.
- C106466 (household): $9,265, one gift in FY25.

### Thank, don't ask: top donors who are on track
- C106501 is the #1 donor ($100,535 since 2024, $16,870 in stock this July). There's no personal contact on record.
- C107468 (foundation, $20,185 grant this August) and C107427 (foundation, steady ~$6,500/yr) are also on track.

Full ranking of all 864 givers (excluding do-not-solicit), with tier, RFM and status: `donors_ranked.csv`. Code: `rank_donors.py`.

## How the big organizations do it, and what fits here
Large nonprofits use **wealth screening** (DonorSearch, iWave, WealthEngine). They match donor names and addresses against outside data: real estate values, stock holdings, political and nonprofit giving, foundation board seats. From that they produce a "capacity" rating, then combine it with RFM and a giving-affinity score. Real estate from county appraisal districts is one of the main inputs.

**Why we didn't use the Montgomery County Appraisal District (MCAD) here:**
- The sample donors are invented, so there's nothing real to match.
- The brief says not to look up real people or bring in outside data about individuals.
- Donor names and addresses must stay out of Claude.

**How it could work later, safely:**
- Staff run a local script on the food bank's own computer. It matches donor addresses to MCAD's public property export (market value, homestead).
- The script outputs a capacity band per donor ID (e.g. A/B/C), with no names or addresses.
- This tool reads only ID plus band, and flags "high capacity, low giving" donors for a human to review.
- The food bank would need to approve this first. Their rules for donor data in AI aren't settled.

Until then, the capacity signal here comes from giving alone: largest single gift, and gifts of stock, DAF grants or foundation grants. People who give stock or DAF grants generally have capacity beyond what they've given.

**What's real vs. faked:** all donors and gifts are the Impact Lab's invented sample. The rules and thresholds ($5,000 / $9,000 / $2,000, the holiday window, half pace) are our choices for discussion with staff, not MCFB policy. A person approves every contact. Nothing writes back to Raiser's Edge.
