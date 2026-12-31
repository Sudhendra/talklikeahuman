# Can a small fix save a rewrite?

[Why](../../reports/review2/README.md) · [Script](../../scripts/probe.py)

**Status, December 31, 2026: both scan rules met.** 19 of 21 known-Human rewrites kept the label after the fix, and 26 of 38 near misses are Human. The training set is built this way. The scan rules below were written before any scan. No training is part of this.

## What was fixed

60 rewrites that sound human but changed the meaning.

- **Known Human, 22:** from our best copy on the first test. Pangram labelled every one Human and Astra said the meaning changed. These drafts are test drafts, so they never become training rows.
- **Near misses, 38:** drawn at random from 1,754 round 1 rewrites that clear the EcoSlop cut and have one to three clear errors in one Astra reading. These are training drafts.

Astra got the draft, the rewrite and the list of errors, and changed as few words as it could. Rewrites that still failed got one more fix.

## Result before any scan

| Faithful, two Astra votes | Before | After one fix | After two |
|---|---:|---:|---:|
| Known Human | 0 of 22 | 16 | **21** |
| Near misses | 0 of 38, one reading | 16 | **38** |

- **The fixes are small.** Half of the texts had about 5% of their words touched or less. The largest was 21%.
- **A complete error list matters.** The first group's list came from three readings and 73% were right after one fix. The second group's came from one reading, and 42% were.
- **An outside reader agrees.** Astra judged its own fixes, so two blind Claude reviewers read 40 of them mixed with the 40 originals. They passed 40 of 40 fixed and 23 of 40 originals. Claude's verdicts select nothing.
- **EcoSlop barely moves:** average score 4.69 to 4.43 for the first group and 9.64 to 9.48 for the second.

## Can Inkling do it alone?

The untouched Inkling got the draft and the rewrite, but no error list. One try each.

| | Finished | Faithful | Above the EcoSlop cut and faithful, near misses |
|---|---:|---:|---:|
| Light thinking | 59 of 60 | 35 | 22 of 38 |
| Long thinking | 32 of 60 | 27 | 10 of 16 |

It rewrites more than it needs to: 13% of words with light thinking and 18% with long, against 5% for Astra. The long run was cut off at 6,000 tokens for 28 texts, so its rate covers only the ones that finished.

## Scan

59 files under neutral codes, about 184 credits.

1. **Does a fix keep the Human label?** At least 15 of the 21 known-Human rewrites must still be labelled Human. Fewer means Astra's hand shows, and the fixes must be written by our own model instead.
2. **Are fixed near misses good training rows?** At least 19 of the 38 must be labelled Human. Fewer means too many credits per usable row.
3. **Both met:** build the training set this way. **Only the first:** draw near misses with a better human signal first. **Neither:** drop the method.
4. Labels are enough here. No win is claimed from these texts, since the fix is a second step that a one-pass model does not get.

## Scan result, December 31, 2026

Pangram's labels for all 59, 182 credits:

| Group | Human | Mixed | AI | Needed |
|---|---:|---:|---:|---:|
| Known Human before the fix, 21 | **19** | 0 | 2 | 15 |
| Near misses, 38 | **26** | 4 | 8 | 19 |

- **Both rules are met.** Astra's small fixes mostly do not show.
- **Bigger repairs fail more.** The typical fix touched 5% of the words in near misses that came out Human, and 7 to 9% in the others. The failures also started with more errors.
- **EcoSlop helps to choose.** Of the 26 near misses with the best scores, 21 are Human. Of the other 12, 5 are. The 400 picked for training all score higher than those 12.
- **The kind of text may matter.** Explainers, how-tos and opinions: 19 of 20. The other kinds: 7 of 18. The groups are small.
- **What this does not show.** Labels only, no percentages, so none of these is counted as a win. The near misses were never scanned before the fix, so we cannot say how many the fix itself cost.
