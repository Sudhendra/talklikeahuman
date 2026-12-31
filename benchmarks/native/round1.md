# Learning from passes, round 1

[Plan](../../reports/review/README.md) · [Script](../../scripts/native_round.py)

**Status, December 31, 2026: finished. No more wins than before: 3 of 60 for each copy.** The new copy keeps the meaning far more often, but most of those rewrites are flagged. The rules below were frozen before any draft or rewrite of this round existed. The owner scanned the 23 faithful held-out rewrites at the end.

## Result

Each copy wrote one rewrite of the same 60 held-out drafts.

### Wins

| | Before | After round 1 |
|---|---:|---:|
| Faithful, by Astra | 5 | 18 |
| Pangram: Human, all at 100% | 3 | 3 |
| Pangram: Mixed | 1 | 2 |
| Pangram: AI | 1 | 13 |
| **Wins of 60** | **3** | **3** |

- **Inconclusive by rule 16, with no sign of a gain.** Each copy won three drafts the other did not.
- **EcoSlop was too generous to the new copy.** It put 5 of the 18 above its cut. Pangram called 2 of those 5 Human, plus one far below the cut.
- **A lead, not a finding:** the new copy's 15 flagged rewrites share 21% of their wording with the draft on average, its 3 wins 10%. It may be keeping the meaning partly by staying closer to the draft's words.
- **Cost:** 70 credits, 1,258 left.

### Free check, before the scan

| | Before | After round 1 |
|---|---:|---:|
| Faithful, by Astra | 5 | **18** |
| Above the EcoSlop cut | 25 | 22 |
| Both | 4 | 5 |
| Average share of wording copied | 14.6% | 17.4% |

- **Meaning improved.** 17 drafts became faithful and 4 stopped being faithful (two-sided sign test, p = 0.007). Astra also chose the training rows, so a different reader should confirm it.
- **Human signal did not.** EcoSlop's median score fell from 7.79 to 7.13. Only 5 of the 18 faithful rewrites clear the cut.
- **By rule 13 this counts as better,** but 4 to 5 is one draft. The two sets of wins share no drafts, so it is within chance.
- **The ceiling is low.** Even if Pangram passed all 18 faithful rewrites, that is 18 of 60. The mark for the next model is 18 of 40, on different drafts. The scan above then found 3.

## How the rows were found

| Step | Left |
|---|---:|
| Drafts for training, of 998 written | 938 |
| Rewrites | 7,504 |
| At most 25% copied | 6,985 |
| Above the EcoSlop cut | 2,451 |
| Faithful on two readings | 181 |
| After balance | 103 |

That was under 150, so the EcoSlop cut dropped once, as rule 7 allows: 3,141 above it, 244 faithful twice, **155 after balance**. Of those, 127 clear the first cut too. The trained judge failed its test and was skipped. Training used 301 rows: 155 passes, 46 labelled rewrites and 100 human-written targets, in 19 steps. Emails (6) and work texts (5) are thin.

# Rules

The owner approved step 3 of the plan: about 1,000 new hard drafts, then one light training pass on the rewrites that pass. The work stops there. Nothing in this round is scanned by Pangram without asking first.

## Drafts

1. **Ideas:** Astra invents the writing tasks, 100 in each of the ten kinds. A task is dropped if it shares a topic with a test brief, an earlier hard brief or an earlier pick.
2. **Writing:** Astra 6.3 High, under the same instruction as the test drafts. A draft sharing more than three five-word runs with any test draft or Original30 is dropped. Claude writes none, since its text is for testing only.
3. **Held out:** 60 drafts, six of each kind, never used for training. They give the before and after check.

## Rewrites

4. Our best copy writes eight versions of each remaining draft, in a free Fireworks run.

## What passes

A rewrite must clear every step.

5. **Meaning, first filter:** only if the [trained judge](meaning.md) passed its own test. It drops the rewrites below the score that keeps 90% of the good ones on its development drafts. If it failed, this step is skipped.
6. **Fresh wording:** at most 25% of four-word runs shared with the draft.
7. **Human signal:** [EcoSlop-9B](signal.md) by [EcoGPT](https://ecogpt.com) must score it at least as high as the lowest of its top 29 on the 89 labelled texts. There, 22 of those 29 were Human. If fewer than 150 rewrites pass everything, the cut drops once, to the top 45 of the 89.
8. **Meaning, final word:** Astra reads it twice and finds it faithful both times.
9. **Balance:** at most two rewrites per draft, the ones EcoSlop ranks highest. No kind may exceed 15% of the total.

No rewrite is ever used as a bad example. If fewer than 100 pass after the lower cut, there is no training and the round is reported as failed.

## Training

10. **Rows:** the passes, the 46 faithful hard rewrites Pangram already labelled Human, and human-written targets from the tightened pairs, one for every two rewrites.
11. **One pass** from our best copy, batches of 16, learning rate 5e-5 falling to 5e-6, rank 64.

## Check

12. The old and new copy each write one rewrite of the 60 held-out drafts, same seeds. Astra reads each three times under neutral codes, two votes to pass. EcoSlop scores them.
13. **Better means** more held-out rewrites that are both faithful and above the EcoSlop cut in rule 7, with no fewer faithful ones. EcoSlop also chose the training rows, so this check can flatter the new copy. Only the Pangram test in step 5 of the plan settles it.

## Pangram scan

Added December 31, 2026, after the check above and before any scan. The owner approved scanning the 23 faithful held-out rewrites, 5 from the old copy and 18 from the new one.

14. The files are mixed under neutral codes. The other 97 rewrites are not scanned, since they changed the meaning and cannot win.
15. **A win** is 100% Human Written on Pangram 4.2 and faithful by the check above. 99% is a miss. Wins are counted out of 60 for each copy.
16. The new copy is called better only if a two-sided sign test on the drafts won by just one copy gives p below 0.05. Otherwise the counts are reported as inconclusive.
17. The untouched drafts are not scanned, so a win could come from a draft that would have passed anyway. All 40 first-test drafts were labelled AI, which makes that unlikely but not ruled out.
18. These texts and labels are for checking only. They never become training rows.
