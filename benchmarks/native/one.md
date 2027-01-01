# One model that writes, really checks and fixes

[Where the examples come from](examples.md) · [The run that only imitated a check](patch.md#result) · [Script](../../scripts/native_one.py) · [Settings](one.json)

**Status, January 1, 2027: rules and settings locked, not trained yet.** Free on Fireworks.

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
