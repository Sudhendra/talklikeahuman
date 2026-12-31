# Training examples from real checks

[Why](check.md#result) · [Script](../../scripts/native_reason.py)

**Status, December 31, 2026: rules set. Examples are being built and the 13 are waiting for a scan.** No training yet.

## Do Inkling's fixes show on Pangram?

The 13 rewrites from the [real checking test](check.md#result) that are faithful and above the EcoSlop cut go to Pangram under neutral codes, about 40 credits.

- **At least 8 of 13 labelled Human:** the examples may be used for training.
- **Fewer:** the fixes show too often. Nothing is trained on them, and the next step needs a new plan.

A label is enough for this rule. Files at 100% are also counted, but they are not wins for a model, since two models made them. The 13 come from held-out drafts and never become training rows.

## Building the examples

1. **First tries:** round 1 rewrites by our best copy that are above the EcoSlop cut. There are 2,451, from 659 training drafts. None come from the 60 held-out drafts, the 40-draft tests or Original30.
2. **Check:** the untouched Inkling checks and fixes each one, with the prompt and light thinking of the test. Its reasoning is saved.
3. **Keep** a fixed rewrite only if it is still above the EcoSlop cut and Astra calls it faithful twice out of two readings.
4. **One example per draft.** Each draft starts with its most human-sounding first try. A draft without a kept example gets its next one, for up to three rounds.
5. **No kind of writing above 15%.**

**At least 300 examples** are needed to train. The Astra plan stops at 85%.

Filtering on the result matters: when Inkling fixes a slip it often borrows the draft's words, and those rewrites lose their human sound. Keeping only the ones that stay human shows the model fixes made in its own words.
