# Training examples from real checks

[Why](check.md#result) · Script: `native_reason.py` as of commit 0d4123d, since changed for [the next build](examples.md)

**Status, December 31, 2026: the scan missed its rule by one, 7 of 13 Human against 8 needed.** Nothing is trained on these examples. The first round of checks finished for free, 657 of 659, and Astra has not judged it. [Scan result](#scan-result).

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

## Scan result

Pangram's labels for the 13, 39 credits, December 31, 2026:

| Human | Mixed | AI | Needed |
|---:|---:|---:|---:|
| **7** | 3 | 3 | 8 Human |

**Missed by one.** The rule stands, so these examples are not used for training. With 13 files the true rate could be anywhere from about 25% to 80%, so this does not prove the method bad either.

- **Inkling rewrites more than it fixes.** Four of the five first tries that were already right still had 14 to 18% of their words changed. That is as much as in the ones that needed fixing, 16%. Astra's fixes changed about 5% and 19 of 21 known-Human texts kept their label.
- **At least one good text was spoiled this way.** Of the 13, two had scanned 100% Human before the check. One stayed Human. The other came out AI, though it had no error to fix.
- **EcoSlop could not see it.** All 13 were above its cut, and the six that failed scored slightly higher than the seven that passed.

**Approved next, [the swap test](swap.md):** let Inkling reason the same way but answer only with a list of exact swaps, or with nothing if the text is right. A script applies the swaps, so no other word can change. Test it for free on the same 60 drafts, then scan the ones that are faithful and above the cut.
