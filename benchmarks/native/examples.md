# Training examples from our strongest first tries

[Why](swap.md#scan-result) · [Script](../../scripts/native_reason.py)

**Status, December 31, 2026: 225 examples, 25 short of the 250 needed.** The owner approved topping up from first tries that score 9 or more. Nothing is scanned or trained yet. [Result](#result-of-the-build).

## Building

1. **First tries:** round 1 rewrites by our best copy that score 9.5 or more on EcoSlop. There are 1,128, from 410 training drafts. None come from the 60 held-out drafts, the 40-draft tests or Original30.
2. **Fix:** two swap checks by the untouched Inkling, exactly as in the [swap test](swap.md). Its reasoning is saved.
3. **Keep** a fixed text only if it is still above the usual EcoSlop cut of 8.3 and Astra calls it faithful twice out of two readings.
4. **One example per draft,** starting from its strongest first try. A draft without a kept example gets its next one, for up to three rounds.
5. **No kind of writing above 15%.**

**At least 250 examples** are needed to train. The earlier plan asked for 300, but it could draw on 659 drafts. The Astra plan stops at 85%.

## Scan, rule written before any example exists

A random 20 of the kept examples go to Pangram, about 60 credits.

- **At least 12 of 20 labelled Human,** the same 60% bar as in the last two scans: the examples may be used for training.
- **Fewer:** nothing is trained on them.

The scanned texts are training rows, so the scan says nothing about how a trained model does. It only checks what we would teach.

## What the training has to fix

The model should learn two things in one request: a more human first try, and a check that really compares. The test after training stays the same: the 60 held-out drafts, one answer each, against the numbers of our best copy.

## Result of the build

Three free rounds, December 31, 2026:

| Round | First tries checked | Read by Astra | Faithful twice |
|---|---:|---:|---:|
| 1 | 410 | 365 | 155 |
| 2 | 162 | 145 | 55 |
| 3 | 71 | 63 | 30 |
| **Total** | **643** | **573** | **240** |

After the limit of 15% for each kind of writing, **225 examples** are left. **That is 25 short.** The typical example has about 10% of its words changed, as in the swap test. Work texts and emails are thin, with 8 and 7.

- **Fewer passed than expected.** 42% of the texts Astra read passed twice. In the swap test 38 of 58 passed, but there two votes out of three were enough. A more human first try may also stray further from the draft.
- **Nothing more to gain at 9.5.** Only 30 drafts without an example still have an untried first try that strong.
- **At 9 or more there are 208 drafts,** with 347 untried first tries. In the [older scans](swap.md#scan-result) the split was at 9, and 9.5 was a margin for safety.

**Approved by the owner, December 31, 2026:** top up from first tries that score 9 or more. Everything else stays: two swap checks, the EcoSlop cut, two Astra readings, three tries per draft in all, one example per draft, 15% per kind. The 20 for the scan are then drawn from the full set, and at least 12 have to be Human.
