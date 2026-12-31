# Training to write, check and patch

[Why](../../reports/review2/README.md) · [Fix test and scan](repair.md) · [Final benchmark](../final/README.md)

**Status, December 31, 2026: training set and settings frozen, free run starting.** The scan of fixed rewrites met both of its rules, and 378 of 400 fixes passed.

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
