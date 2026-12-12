# Donor call list

**Team:** Grants Project
**Problem:** Donors to call
**Built at:** Houston Claude Code Impact Lab, December 12, 2026

## In one line
A weekly list of donor IDs for the part-time Donor Relations Coordinator: about 23 calls split into Tuesday, Wednesday and Thursday, plus a short hand-off list for the Development Director. Each ID has a one-line reason in plain words.

## How the county home-value check works (offline, no Claude)
- **Where the data comes from:** the Montgomery Central Appraisal District (MCAD) posts its certified appraisal roll as a free public download (https://mcad-tx.org/appraisal-data-exports). Anyone can get it.
- **Where it runs:** `local_match/match_property.py` runs on the food bank's own computer. It is plain Python with no internet calls and no AI. It never calls Claude.
- **What stays private:** donor names and addresses stay on that computer. They never go to Claude, to this page, or to anyone else. The script does not read the owner-name columns in the MCAD file at all.
- **What comes out:** only a donor ID and a home-value grade (A = $1M+, B = $500K+, C = $250K+, D = under). That small file is the only thing the page loads.
- **In this demo:** the contest donors are made up, so they have no real addresses. The grades you see are marked "sample" and come from fake addresses and a fake property file in `local_match/sample/`. We did run the script on the real 2026 MCAD roll on a local Mac to prove it reads the real format (300,986 addresses in about 4 seconds), using only fake donor addresses.

## Who it's for
**Staff owner: the Donor Relations Coordinator** (part-time, Tuesday to Thursday). Right now they pull lists from Raiser's Edge by hand. With this, they open one page and get this week's calls, biggest dollars at risk first. The Development Director gets their own short list of the big donors they handle.

## What it does
It reads a Raiser's Edge export (donors, gifts, contact log). It finds the top givers: one gift of $5,000+, or $2,000+ in total. Those are 86 of 897 givers, and they bring in about 3 out of every 4 dollars. Then it flags the ones who haven't given like they usually do this year. On the sample data, 52 top givers are slipping. Last year they gave $273,550.

The week is split into the coordinator's three days:
- **Tuesday:** the 8 biggest asks (top givers who are behind this year, sorted by how much less they've given than last year)
- **Wednesday:** 4 more asks, plus 3 monthly donors whose card failed
- **Thursday:** easy, friendly calls. Big givers quiet for over a year, thank-yous (top givers who have never had a call), new-donor welcomes and "could give more" donors.
- **For the Director:** up to 10 big givers the Development Director handles. These are handed over, not called by the coordinator.

Each row says **how to reach them** (call, email, card), using what's on file and past notes: for example "Best way: email. They asked not to be called." Each row shows the **last conversation and how it went**, and a **"More about this donor"** section (giving since, giving by year, last gifts and contacts). Anyone talked to in the last 2 weeks is skipped. Food-drive donations count as support, not as silence. Each row also has:
- a **done checkbox**
- a **"What happened?"** picker (will give, voicemail, email sent, letter mailed, prefers email, asked not to be contacted...)
- an **"Ideas for what to say"** button, where Claude writes three talking points

**Calls that don't get made roll over.** "Done for today" moves anyone not reached to the top of the next work day. "No answer" brings them back 2 work days later, and after 3 tries the row says to send a card or email instead. **"Asked not to be contacted" sticks** and is never undone by clearing checkmarks.

**Save call notes for Raiser's Edge** downloads a spreadsheet of every result (date, donor ID, contact type, result, note) for staff to enter into the donor database. **Write this week's update** has Claude draft the coordinator's weekly note to the Director from totals and IDs only. That takes on part of the Director's ~10 reports a month.

## How to try it
1. Open the page: https://claude.ai/artifact/5FMoFz4Ti8Uj8VPyioegRN (or open `index.html` from this repo in a browser).
2. It loads the sample data on its own and shows this week's list.
3. Pick today's tab, look up each donor ID in Raiser's Edge, reach out, then pick what happened.
4. To use a real export, click **Load this week's files** and pick the donors, gifts and contact-log CSVs together. The files stay in your browser. Any name or address columns are dropped.
5. Click **Copy this week's list** and paste it into an email or spreadsheet. A person decides who actually gets called.

## What's real and what's faked
**Works today:**
- The ranking and the list, on the sample export. The numbers match the brief (369 lapsed, 9 failed cards, 33 do-not-solicit removed).
- Loading your own CSVs in the browser. Nothing is uploaded anywhere.
- `rank_donors.py` writes the full ranking of every donor to a CSV.
- `local_match/zip_giving.py` turns the IRS's free ZIP code file (2023 tax year) into a neighborhood giving grade per Texas ZIP. It ran on the real IRS file: 1,624 Texas ZIPs (`data/zip_giving.csv`). That's only ZIP totals, with no people in it. Example: 77380 averages $41,871 in charity gifts per giving household, and 77301 averages $10,053.
- The page shows how many separate signs agree that a donor could give more: home value (MCAD), neighborhood giving (IRS), gifts of stock or through a donor-advised fund, and one gift of $1,000+. MCAD's homestead flag is shown only as a clue, not as proof the donor owns the home.
- `local_match/match_property.py` matches donor addresses to an appraisal-district property file **on the food bank's own computer**. It outputs only donor ID + home value grade (A to D). The page uses those grades to add a "Could give more" pile and shows "home worth $1M+" on the row for top-grade homes.
- `local_match/foundation_size.py` grades foundation donors by size from the IRS's free list of nonprofits (organizations only, tested on fake data).

**Faked or stubbed for the demo:**
- The data is the Impact Lab's invented sample. No real donors.
- The thresholds ($5,000 gift, $2,000 total, half of last year's pace) are our guesses. Staff should set them.
- The talking points and weekly update need Claude inside claude.ai. Opened as a plain file, the update falls back to a plain list of facts.
- The home-value grades on the page (marked "sample") come from made-up addresses and a made-up property file (`local_match/sample/`). The matching script is real and has been run on the real 2026 MCAD certified roll on a local Mac: it read 300,986 property addresses in about 4 seconds. Only invented donor addresses were used, so nobody real was matched.

**Data:** `data/` holds the organizers' sample files: `donors.csv` (names removed), `gifts.csv`, `contacts.csv`.

## How it works
Math in code, words from Claude. Every flag and number on the list is plain math in the browser, so it can be checked. Claude only writes the optional talking points, and it gets just the donor type and the numbers on that row (no ID, name or address). Claude also helped design the rules and build the tool. Names are never loaded. The home-value match runs offline on the food bank's computer, so addresses never leave the building. Staff look up IDs in Raiser's Edge. Do-not-solicit donors are removed first. The full method, step by step, is in `METHOD.md`.

## What the food bank would need to use this
- A weekly Raiser's Edge export of three files (donors, gifts, contact log) with these column names, or a saved query that produces them.
- The Donor Relations Coordinator runs it Tuesday morning.
- The development director agrees on the thresholds.

## What we'd build next
- **Foundation donors: read their public 990-PF grant lists.** `local_match/foundation_size.py` already grades foundation donors by size from the IRS's free nonprofit list (tested on fake data). Next, read each grant-making foundation's 990-PF (free from the IRS or ProPublica's Nonprofit Explorer) to see how much it gives each year and whether it already funds other food banks. These are organizations, not people, and it runs on the food bank's own computer.
- **Connect to Raiser's Edge through its official API (Blackbaud SKY API).** Today staff export three files each week and load them by hand. Next, the tool would pull those lists itself each Monday, read-only. Call notes would still come out as a file that a person checks and imports. Nothing would write into Raiser's Edge on its own, so a human still approves every change.
- Test the MCAD match rate on real donor addresses, only if the food bank decides it's OK. (It already reads MCAD's real export format.)

## Team
- Grant, built the donor call list
