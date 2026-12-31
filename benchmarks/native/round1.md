# Learning from passes, round 1

[Plan](../../reports/review/README.md) · [Script](../../scripts/native_round.py)

**Status, December 30, 2026: rules frozen before any draft or rewrite of this round existed.** The owner approved step 3 of the plan: about 1,000 new hard drafts, then one light training pass on the rewrites that pass. The work stops there. Nothing in this round is scanned by Pangram without asking first.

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
