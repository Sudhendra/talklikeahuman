# Training examples from our strongest first tries

[Why](swap.md#scan-result) · [Script](../../scripts/native_reason.py)

**Status, December 31, 2026: rules set, being built.** Approved by the owner. No training yet.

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
