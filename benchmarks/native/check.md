# Can real checking save our own rewrites?

[The run that led here](patch.md#result) · [Earlier fix test](repair.md) · [Script](../../scripts/native_check.py)

**Status, December 31, 2026: all four rules met.** Real checking works on our own first tries. Free, no training, nothing scanned on Pangram yet. [Result](#result).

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

## Result

The same 60 held-out drafts, one answer each. Astra judged meaning, EcoSlop the human signal.

| | Finished | Faithful | Above the EcoSlop cut | Both | Wording copied |
|---|---:|---:|---:|---:|---:|
| First tries, our best copy | 60 | 5 | 25 | 4 | 15% |
| Trained write, check, patch copy | 60 | 18 | 19 | 7 | 25% |
| **One check** | 59 | **39** | 20 | **13** | 25% |
| Two checks | 58 | 43 | 19 | 13 | 29% |
| Long check | 60 | 44 | 14 | 12 | 28% |

| Rule for one check | Needed | Got | |
|---|---:|---:|---|
| Answers finish | 57 | 59 | met |
| Faithful | 24 | 39 | met |
| Above the EcoSlop cut | 20 | 20 | met, with nothing to spare |
| Both | 12 | 13 | met, by one |

- **It checks for real.** It saved 34 failed first tries and broke none of the 5 good ones. The trained copy saved 8 and broke 4. The hidden reasoning goes through the draft claim by claim.
- **More checking does not help.** A second check or a longer one adds 4 or 5 faithful texts, but no more that are both. They change more words and copy more of the draft.
- **Human sound is now the limit.** 25 first tries were above the cut. The check pushed 7 of them below it and lifted 2 others over it. Those 7 had more words changed (typically 18% against 12%) and ended up copying more of the draft (27% against 21%).
- **13 of 60 is about one in five.** Our mark is 18 wins of 40, close to one in two. These are also not wins yet: in round 1, EcoSlop cleared 5 faithful rewrites and Pangram called only 2 of them Human.

**What follows:** train one model to do both steps in one request, as the rule says. The examples should come only from checks that keep the human sound, so the model learns to fix a slip in its own words and not in the draft's. We already hold 2,451 first tries above the EcoSlop cut, from 659 training drafts. Before training, a small Pangram scan of the 13 should show whether Inkling's fixes are visible. Astra's were mostly not, but they changed 5% of the words, and these change about 16%.
