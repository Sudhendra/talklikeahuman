# Tightening the 871 pairs

[Why](train.md) · [Pairs](README.md) · [Script](../../scripts/native_tighten.py)

The owner approved tightening the pairs, then retraining for one pass. Rule written on December 30, 2026, after a 40-pair try-out and before the full run.

## Method

Astra compares each pair sentence by sentence, lists every shift in meaning, repairs the AI side, and checks again. That happens at most twice, then a last check. The human side never changes.

- **Kept:** the last check lists no clear shift and at most two slight ones, and four-word overlap is at most 0.20.
- **Why not zero shifts:** in the try-out, shifts per pair fell from 5.3 to 1.7, but only 9 of 40 pairs reached zero. Most of what was left was nitpicking, such as "until September 29" against "through September 29".
- **Known weakness:** Astra checks its own repairs, and 406 of the drafts are its own. Gemini would be the independent checker, but its weekly limit is nearly used up.

## Blind check before training

Claude reviewers judge 40 random kept pairs, each in its old and its tightened version, under neutral codes. They list every difference and grade it material or minor. Claude selects nothing that goes into training.

**Go ahead only if** the tightened versions have at most half as many differences as the old ones, no more material differences than the old ones, and at least 36 of 40 with no material difference. At least 400 pairs must remain. Otherwise stop and tell the owner.
