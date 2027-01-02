# One model that writes, really checks and fixes

[Where the examples come from](examples.md) · [The run that only imitated a check](patch.md#result) · [Script](../../scripts/native_one.py) · [Settings](one.json)

**Status, January 1, 2027: trained, two of four rules missed.** One model now really checks and fixes its own work, but it sounds less human than our best copy. It does not go on to the 40 new drafts. [Result](#result). Free on Fireworks.

## Why

With two models, our best copy writes and the untouched Inkling checks twice with its own reasoning. On the 60 held-out drafts that gave [38 faithful, 22 above the EcoSlop cut and 15 both](swap.md#result). The final entry has to be one model with one answer per draft. This run teaches our best copy to do all of it in one request.

## Training rows

- **253 examples with real checks.** One answer holds the first try, Inkling's reasoning, its swaps, the corrected text, a second look with its swaps, and the final text. Everything but the final text is hidden thinking. Left out: 8 that failed on Pangram and 31 that are longer than 8,192 tokens.
- **253 human-written openings.** In the [last run](patch.md#result) the first try lost its human sound. Our best copy learned its voice from human texts as plain answers, but now it has to write first in hidden thinking. So a human-written text stands in the place of the first try, and nothing after it is taught. These come from the pairs our best copy was trained on.
- **What counts how much:** the first try counts fully, except for the words that turned out wrong, which are not taught. The reasoning counts a fifth, because it is long and is already how Inkling thinks. Corrected words count three times, copied words a third, and the headings that start each part five times.
- One light pass from our best copy, 59 updates. No contrast loss this time.

## Test, rules written before the run

The 60 held-out drafts, one answer each, no retries. Astra judges with two votes to pass. All four have to hold:

| | Needed | Last trained copy | Two models |
|---|---:|---:|---:|
| Answers finish | 57 | 60 | 58 |
| Faithful | 30 | 18 | 38 |
| Above the EcoSlop cut | 20 | 19 | 22 |
| Both | 12 | 7 | 15 |

**All met:** one model does most of what two did, and it goes on to the planned test on 40 new drafts. **Faithful missed:** look at whether the check is real before training again. **Human sound missed:** the first try needs more voice, not more checking.

Every 16 updates the run saves a copy and writes ten answers, only to see whether the check appears. If none of the ten has a swap after 32 updates, it stops. These answers are not judged and choose nothing.

**What to expect.** About six in ten of the examples are Human on Pangram, so meeting these rules would still leave us well short of 18 wins of 40. It would give us one model to improve instead of two. The 60 drafts have been used for choosing many times, so this is development only.

## Result

**Correction, January 2, 2027:** the 25 first tries above the cut that this result is compared with were a lucky draw. About 21 is normal for our best copy, so the weaker voice described below is not shown. [Why](voice.md#the-explanation-was-wrong).

59 updates, January 1, 2027, free. The 60 held-out drafts, one answer each. Astra judged meaning with two votes to pass.

| Rule | Needed | Got | |
|---|---:|---:|---|
| Answers finish | 57 | 58 | met |
| Faithful | 30 | 34 | met |
| Above the EcoSlop cut | 20 | 13 | **missed** |
| Both | 12 | 6 | **missed** |

| | Finished | Faithful | Above the cut | Both | Wording copied |
|---|---:|---:|---:|---:|---:|
| Our best copy's first tries | 60 | 5 | 25 | 4 | 15% |
| This model's hidden first tries | 57 | 8 | 19 | 1 | 19% |
| **This model's final texts** | **58** | **34** | **13** | **6** | **28%** |
| Two models, two checks | 58 | 38 | 22 | 15 | |

**What worked: the check is real.** The model's own fixes made 25 unfaithful first tries faithful and broke none, with about 6.5% of the words changed. The last trained copy only imitated a check. This comes close to the untouched Inkling's 38.

**What failed: the voice.**

- **The first tries got weaker:** 19 above the cut, against 25 for the copy we started from. On these 60 drafts alone that could be luck: 10 drafts only the old copy got above the cut, 5 only the new one (p = 0.30). But all three runs that trained our best copy further ended with fewer texts above the cut and more copied wording.
- **The fixes cost more:** 6 texts fell below the cut and none rose above it. Copied wording went from 19% to 28%, so the model often fixes a slip by putting the draft's own words back.

The training texts themselves do not explain the copying: the first tries we taught share 13% of their wording with the draft and the human-written ones 9%. Corrected words counted three times in training, and those are mostly the draft's words. That is a likely cause, not a tested one.

EcoSlop is not Pangram, and nothing here was scanned.

**What this points to,** by the rule written before the run: more voice, not more checking. Our best copy has already written 1,027 unused rewrites of 420 training drafts that score 9 or more and copy at most 15%. They could protect the voice in the next run, with less weight on the corrected words.
