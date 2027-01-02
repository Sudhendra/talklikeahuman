# One model, second try: hold the voice

[First try and its result](one.md#result) · [Script](../../scripts/native_one.py) · [Settings](voice.json)

**Status, January 1, 2027: rules and settings locked, not trained yet.** Free on Fireworks. The owner approved this run.

## Why

The [first try](one.md#result) learned to really check and fix its own work: 34 of 60 held-out rewrites kept the meaning. But only 13 were above the EcoSlop cut, and 20 were needed. Its first tries sounded less human than those of the copy it started from, and its fixes often put the draft's own words back.

## What changes

The run starts again from our best copy, not from the first try. Two things change, and everything else stays the same:

1. **1,027 of our best copy's own rewrites are added** in the place of the first try, with nothing after them taught. All score 9 or more on EcoSlop and share at most 15% of their wording with the draft. None is in the checking examples, and none belongs to a held-out draft. They are not filtered for meaning: they teach how the first try sounds, and the check is there to repair the facts.
2. **Corrected words count once instead of three times.** They are mostly the draft's words, and that weight may have taught the copying.

The 253 checking examples and the 253 human-written openings are the same as before. One light pass, 81 updates, with up to 32 rows each instead of 16.

Both changes go in together, so this run cannot tell which of them helped.

## Test, rules written before the run

The same 60 held-out drafts and the same four rules, one answer each, no retries. Astra judges with two votes to pass.

| | Needed | First try | Two models |
|---|---:|---:|---:|
| Answers finish | 57 | 58 | 58 |
| Faithful | 30 | 34 | 38 |
| Above the EcoSlop cut | 20 | 13 | 22 |
| Both | 12 | 6 | 15 |

**All met:** this model goes on to the planned test on 40 new drafts. **Any missed:** it does not, and the two-model setup is the one to test there. Either way the owner decides on that scan.

Every 24 updates the run saves a copy and writes ten answers, only to see whether the check appears. If none of the ten has a swap after 48 updates, it stops. These answers are not judged and choose nothing.

**Limits.** The 60 drafts have been used for choosing many times, and EcoSlop chose the added rows and also scores the test, which can flatter this model. Only Pangram on new drafts settles it.
