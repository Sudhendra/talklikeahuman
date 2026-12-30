# Training on meaning and Pangram together

[Why](judge.md) · [Script](../../scripts/native_prefer.py)

The owner approved this on December 30, 2026. These rules were written before any version existed.

## Collecting the choices

1. **Drafts:** the AI sides of the 430 tightened training pairs. The held-out pieces, every test draft and Original30 stay out.
2. **Versions:** the first-pass copy writes six of each, free, in one run, at temperature 1.0.
3. **Meaning:** Astra reads every version once. Those it passes are read again, and a good version must pass both times. A bad version is one where the first reading found a clear change.
4. **Which to scan:** only drafts with both a good and a bad version. One good version per draft, the one sharing the least wording with the draft, never above 0.25 overlap. At most 200 files and an estimated 640 credits.
5. **Pangram:** the owner uploads them. A version is used as a good example only if its label is Human. For training the label is enough. For test wins the report must still say 100%.

Claude's verdicts are not used anywhere in this. Astra and Pangram decide what the model learns from.

## Before training

- **Stop if fewer than 60 of the 200 come back Human.** That is too few to teach from, and the owner decides what to do next.
- Otherwise the training settings are frozen here before the run: preference training (DPO) from the first-pass copy, each good version over bad versions of the same draft.
- The test is the usual one: 40 new drafts, one rewrite each, blind meaning check, then Pangram. **18 wins are needed.** The first-pass copy has 8 of 40.

**Known weak spot:** the bad versions are not scanned, so the model is taught that good versions are better without knowing whether the bad ones sounded human.
