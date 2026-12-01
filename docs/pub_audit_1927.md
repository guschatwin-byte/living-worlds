# Audit of the 1927 pub list for WC2

Done 1 December 2026. The bar was: two independent readings agree on every WC2
pub, and the letter D and letter P pages are complete. **The bar is met.**

## What was compared

| Reading | How it was made | Result |
|---|---|---|
| First, 30 November | An AI page reader went through the transcription page by page | 105 pubs. Could not reach the continuation pages for D and P. |
| Second, 1 December | A plain parser (`tools/audit_pubs.py`) over all 40 saved pages, following every continuation link | 113 pubs |
| Cross-check, 1 December | The AI page reader was pointed at the six pages holding the eight new finds | Agrees with the parser on all eight |

The source is pubwiki.co.uk's transcription of the public-house section of the
Post Office London Directory for 1927. The parser saw 3,235 entries with a
postal district across the whole of London, of which 113 fall in WC2.

## What the audit found

- **99 pubs agree exactly** between the two readings.
- **2 more agree** but list several addresses in one entry, so the parser needed
  a second rule to see them: the Falcon (Lisle Street, and a second house in W1)
  and Henekeys (a firm with several houses; only 354 Strand is in WC2).
- **4 differ only in spelling.** The first reading had quietly tidied slips in
  the transcription. The pack keeps the corrected form and now also records
  what the transcription says:

  | Pack | Transcription |
  |---|---|
  | Cranbourne | Cranbourne (The) |
  | George IV, Portugal street | Porlugal street |
  | Lamb & Flag, 33 Rose street | Rose sttreet |
  | Market House, 9 Russell street | Russel street |

- **5 pubs were on the page tails the first reading could not reach:**
  Duncannon (3 Duncannon street), Porcupine (48 Charing Cross road), Prince of
  Wales (154 Drury Lane), Princes Head (2 Buckingham street), Princess of Wales
  (24 Villiers street).
- **3 pubs had lost their district number in the transcription** ("WC" with no
  figure), so a search for "WC2" could never find them: Enterprise (96 Long
  Acre), Lemon Tree (4 Bedfordbury), Irish House (395 Strand). All three streets
  lie in WC2. **The "2" is supplied by us, not by the source**, and each record
  says so.

Total: 105 + 5 + 3 = 113.

## What this does and does not show

- **Shown:** the pack matches the transcription, pub for pub.
- **Not shown:** that the transcription matches the printed directory. It has
  at least seven slips in WC2 alone (four spellings, three missing district
  numbers), so there may be others, including omissions, that no reading of the
  transcription can catch.
- **Not found under these names:** the Coal Hole (Strand), the Devereux
  (Devereux Court), the Ship & Shovell (Craven Passage), the Round House
  (Garrick Street). From general knowledge, unverified, these houses stood in
  1927. They may be listed under another name or another trade, or be missing
  from the transcription. Two other apparent absences are probably present
  under period names, going by today's addresses (again general knowledge):
  the White Hart in Drury Lane as "Ye Olde Whyte Harte", and 354 Strand, today
  the Lyceum Tavern, as Henekeys.
- **Positions are still estimates.** Each new pub is pinned to the nearest of
  the 53 hand-placed junctions, like the other 105.

## Run it again

    python tools/audit_pubs.py /path/to/saved/pages --fetch

The saved pages are kept outside the repo. Licensee names are dropped while
parsing and appear nowhere in the repo or its reports.
