# Training to write, check and patch

[Why](../../reports/review2/README.md) · [Fix test and scan](repair.md) · [Final benchmark](../final/README.md)

**Status, December 31, 2026: trained and judged, two of three rules missed.** Nothing goes to Pangram from this run. [Result](#result).

## Training set

- **Fixed near misses:** up to 400, one per draft, from round 1 rewrites with one to three clear errors. Astra patches them in up to two rounds, and only those it passes twice are used. No kind of writing is above 15%.
- **Clean rewrites:** one row in five is a round 1 rewrite Astra already passed twice, with an empty slip list, so the model learns to leave good text alone.
- **At least 300 fixed rows** are needed to start. **There are 378,** with 1,495 places to compare a wrong and a right wording, plus 94 clean rows.
- **Left out:** the 60 held-out drafts, both 40-draft tests, Original30 and the 38 near misses already scanned.
- **Not scanned row by row.** In the sample, 26 of 38 were Human, so expect some rows that Pangram would flag.

## Training

One light free pass from our best copy of Inkling 2 Small, with the loss in [patch.py](../../src/talklikeahuman/train/patch.py). The exact settings and a fingerprint of the rows are in [patch.json](patch.json): 472 rows, 30 updates.

**A free trial of the loss, three updates on one batch, December 31, 2026.** The loss fell from 7,368 to 4,635 on that batch, and the contrast part from 0.69 to 0.17. That shows it runs, not that it helps. All ten trial answers finished with a first try in hidden thinking, but none wrote a slip list. So the words that start the check now weigh five times as much. Every eight updates the run also writes ten answers, only to see whether the check appears. If none of the ten has one after 16 updates, the run stops.

## Test

The trained copy rewrites the same 60 held-out drafts twice: once in one shot and once with write, check, patch. One answer each, no retries. A cut-off answer is a miss. Astra judges as before, with two votes to pass. For comparison, our best copy before this training had 5 faithful and 25 above the EcoSlop cut.

**Scan the faithful ones on Pangram only if all three hold for write, check, patch:**

1. At least 57 of 60 answers finish.
2. At least 24 of 60 are faithful.
3. At least 20 of 60 are above the EcoSlop cut.

If the first fails, fix the length and rerun. If the second fails, train another round on the new model's own slips before any scan. If the third fails, the patches are eating the human voice, and the weights in the loss change first.

These 60 drafts have been used for choosing before, so they are for development only. The claim comes from the final benchmark.

## Result

60 held-out drafts, one answer each, all finished. Astra judged meaning with two votes to pass.

| | Faithful | Above the EcoSlop cut | Both | Wording copied |
|---|---:|---:|---:|---:|
| Best copy before this training, one shot | 5 | 25 | 4 | 15% |
| New copy, one shot | 9 | 13 | 1 | 23% |
| New copy, hidden first try | 14 | 18 | 4 | 21% |
| **New copy, write, check, patch** | **18** | **19** | **7** | 25% |

| Rule | Needed | Got | |
|---|---:|---:|---|
| Answers finish | 57 | 60 | met |
| Faithful | 24 | 18 | **missed** |
| Above the EcoSlop cut | 20 | 19 | **missed** |

**What went wrong:**

- **It learned what a check looks like, not how to check.** Its slip lists are about 72 words long and often name slips that are not there. It listed slips for 12 of the 14 first tries that were fine, and said "No slips" for 8 of the 46 that were not.
- **So the patch does little.** It saved 8 of 46 failed first tries and broke 4 of 14 good ones. That difference could be luck (p = 0.39).
- **The first try sounds less human than before.** The patching itself did not lower the EcoSlop score, so the training did. More copied wording is a likely reason.

**What this points to.** The untouched Inkling, given room to reason, saved 35 of 59 failed rewrites in the [earlier test](repair.md). Those were other texts, so the numbers do not compare exactly, but the gap is large. We trained on short lists of finished answers and never showed the model the comparing that leads to them. The next version should keep our best copy's voice for the first try and use Inkling's own reasoning for the check.
