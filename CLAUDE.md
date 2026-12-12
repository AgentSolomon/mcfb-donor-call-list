# Context for Claude
Donor call list for Montgomery County Food Bank (Impact Lab Problem 2).
- Work on donor IDs only. Never load, print or send `display_name`, addresses or other personal data.
- Remove do-not-solicit donors before anything else.
- The list's numbers come from code (`index.html` script and `rank_donors.py`). Keep the two in step when a rule changes.
- Nothing writes back to Raiser's Edge and nothing is sent automatically. A person approves every contact.
- Thresholds live at the top of the script (MAJOR_GIFT, TOP_TOTAL).
