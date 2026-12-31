# Can real checking save our own rewrites?

[The run that led here](patch.md#result) · [Earlier fix test](repair.md) · [Script](../../scripts/native_check.py)

**Status, December 31, 2026: rules set, not run yet.** Free, no training, no Pangram scan.

## Why

Our trained copy learned what a check looks like, not how to check. The untouched Inkling, given room to reason, saved 35 of 59 failed rewrites, but those were picked: most had only one to three clear errors. This test uses ordinary first tries, good and bad, from our best copy.

## Setup

1. **First try:** the 60 rewrites our best copy already wrote for the held-out drafts in round 1. They are not rewritten or picked. Astra's votes and EcoSlop's scores for them already exist: 5 faithful, 25 above the EcoSlop cut, 4 both.
2. **Check:** the untouched Inkling 2 Small gets the draft and the first try, and the same prompt as in the earlier fix test. No error list. One answer each, no retries.

| Version | Thinking | Room, tokens | Use |
|---|---|---:|---|
| **One check** | light | 6,000 | **decides** |
| Two checks | light, twice | 6,000 each | shows if a second look helps |
| Long check | medium | 16,000 | shows if more reasoning helps. At 6,000 tokens, 28 of 60 were cut off |

Astra judges as before, two votes to pass. An answer that is cut off is a miss.

## Rules, written before the run

One check has to meet all four. The first three are the ones the trained copy was held to.

1. At least 57 of 60 answers finish.
2. At least 24 are faithful. The trained copy had 18.
3. At least 20 are above the EcoSlop cut. The trained copy had 19.
4. At least 12 are both. The trained copy had 7 and the first tries have 4.

**All met:** train one model to do both steps in one request, with our best copy's first tries and Inkling's own reasoning as the examples. **Meaning missed:** checking alone cannot carry it, and the first try has to become more faithful. **Human sound missed:** the check rewrites too much. If only one of the other two versions meets the rules, that is a lead to confirm on new drafts, not a pass.

This uses two requests and two models, so it cannot be the final entry. It only shows how much a real check can give. The 60 drafts have been used for choosing before, so this is development only.
