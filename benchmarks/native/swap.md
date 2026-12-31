# Can Inkling fix slips with small swaps only?

[Why](reason.md#scan-result) · [First checking test](check.md) · [Script](../../scripts/native_swap.py)

**Status, December 31, 2026: missed one of five rules.** One check gave 10 rewrites that are both faithful and above the EcoSlop cut, and 12 were needed. A second check, which was only to be reported, gave 15. Free, no training, [Result](#result). Pangram then called 8 of those 15 Human and 9 were needed, so nothing is trained on them. [Scan result](#scan-result).

## Why

With room to reason, the untouched Inkling finds and fixes real slips. But it rewrites about 16% of the words even when nothing is wrong, and Pangram called only 7 of 13 checked rewrites Human. Astra's fixes changed about 5% of the words and mostly did not show.

## Setup

- The same 60 first tries by our best copy as in the [first checking test](check.md): 5 faithful, 25 above the EcoSlop cut, 4 both.
- The untouched Inkling reasons as before, with light thinking. Its answer may only be a list of swaps: the exact words to find, and what to put there. If nothing is wrong it says so.
- A script makes the swaps. The words to find must be in the rewrite exactly once. A swap that cannot be placed, or that overlaps an earlier one, is skipped and counted. No other word can change.
- An answer that is cut off or is not a list of swaps is a miss. One answer each, no retries.
- **One check decides.** A second check on top of the first is only reported.
- Before the 60, twelve rewrites from training drafts show whether the format works. If fewer than nine can be read, the run stops and the format is fixed.

## Rules, written before the run

One check has to meet all five. The first four are the same as last time.

1. At least 57 of 60 answers finish.
2. At least 24 are faithful.
3. At least 20 are above the EcoSlop cut.
4. At least 12 are both.
5. The typical answer changes at most 8% of the words, half of last time.

**All met:** the owner scans the ones that are both. **At least 60% have to be labelled Human** before examples made this way are used for training, the same bar as 8 of 13. **Meaning missed:** swaps are too small to repair our first tries, and they have to be combined with choosing better first tries. **Words missed:** Inkling over-edits in any format, and the fixes have to come from somewhere else.

These 60 drafts have been used for choosing before, so this is development only.

## Result

The same 60 held-out drafts. Astra judged meaning, EcoSlop the human signal.

| | Finished | Faithful | Above the EcoSlop cut | Both | Words changed |
|---|---:|---:|---:|---:|---:|
| First tries, our best copy | 60 | 5 | 25 | 4 | |
| Full rewrite, one check, [earlier test](check.md#result) | 59 | 39 | 20 | 13 | 16% |
| **Swaps, one check** | 59 | 26 | 22 | 10 | 7.6% |
| Swaps, two checks | 58 | 38 | 22 | 15 | 9.7% |

| Rule for one check | Needed | Got | |
|---|---:|---:|---|
| Answers finish | 57 | 59 | met |
| Faithful | 24 | 26 | met |
| Above the EcoSlop cut | 20 | 22 | met |
| Both | 12 | 10 | **missed** |
| Words changed, at most | 8% | 7.6% | met |

- **The format works.** 448 of 449 swaps on these drafts could be placed.
- **One look leaves one slip behind.** Of the 33 that were not faithful after one check, 21 had a single clear error left in the kindest reading.
- **A second look catches many of them.** It saved 13 more and broke one that the first check had fixed. It also said "No slips" for 12 texts, which the first check never did.
- **Two swap checks repair as much as a full rewrite and disturb less:** 38 against 39 faithful, with 10% of the words changed instead of 16%.

**What this does and does not allow.** The rules said one check decides, and it missed. Two checks were only to be reported, and they would also have missed the limit on words, 9.7% against 8%. So the result does not clear a scan by itself. It is a lead, and following it needs the owner's approval.

## Scan of the 15, rule written before the scan

The owner approved it on December 31, 2026. The 15 from two checks go to Pangram under neutral codes, about 46 credits.

- **At least 9 of 15 labelled Human:** examples made with two swap checks may be used for training.
- **Fewer:** nothing is trained on them, and the next step needs a new plan.
- **Also reported, but it decides nothing:** eleven come from drafts whose full-rewrite version was already scanned, and 6 of those 11 were Human. That shows whether smaller fixes help on the same drafts.

The 15 come from held-out drafts and never become training rows. They are not wins for a model, since two models made them.

## Scan result

Pangram's labels for the 15, 44 credits, December 31, 2026:

| Human | Mixed | AI | Needed |
|---:|---:|---:|---:|
| **8** | 3 | 4 | 9 Human |

**Missed by one, so nothing is trained on these.** The rate is the same as for the full rewrites, 7 of 13. Smaller fixes did not lift it.

**The first try seems to decide the label, more than the fix does.**

- **Two different fixes, nearly the same labels.** Eleven drafts have now been scanned with a full rewrite and with swaps. Human or not came out the same for 10 of 11 (p = 0.015). The six that were Human stayed Human. The one that changed is the text the full rewrite had spoiled, and with swaps it is Human again.
- **Fixes can still do harm.** Three of these first tries had scanned Human before any fix. With swaps, two stayed Human and one became Mixed.
- **The strength of the first try matters.** Adding the 38 near misses that Astra fixed, 52 single-draft texts have a label and an EcoSlop score for the first try, leaving out one whose first try was below the cut:

| EcoSlop score of the first try | Human after the fix |
|---|---:|
| 9 or more | 28 of 37 |
| 8.3 to 9 | 6 of 15 |

The split at 9 was chosen after seeing the labels, so it needs a fresh test. It does hold in both groups: 21 of 26 and 7 of 11 at 9 or more, 5 of 12 and 1 of 3 below.

**Approved next, [building the examples](examples.md):** build the training examples only from first tries that score 9.5 or more, a little above the split for safety, then fix them with two swap checks. Scan a random 20 of the real examples, with the same 60% bar: at least 12 Human. This tests the very texts we would train on, and it teaches the model a more human first try, which is now the weak spot.
