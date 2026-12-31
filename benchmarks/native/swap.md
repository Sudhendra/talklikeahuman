# Can Inkling fix slips with small swaps only?

[Why](reason.md#scan-result) · [First checking test](check.md) · [Script](../../scripts/native_swap.py)

**Status, December 31, 2026: rules set, not run yet.** Free, no training.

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
