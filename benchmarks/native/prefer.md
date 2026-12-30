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

## Collected, December 30, 2026, before any scan

**200 files are ready, about 630 credits.**

| | Count |
|---|---:|
| Versions written, all complete | 2,580 from 430 drafts |
| Passed Astra's first reading | 566 |
| Passed both, so good | 428 |
| Clearly changed the meaning, so bad | 2,014 |
| Drafts with a good and a bad version | 243 |
| Chosen for scanning, one per draft | 200 |

- **By drafter:** Gemini 111, Astra 72, Qwen 17. **By kind:** advice 54, personal 49, opinion 28, review 27, explainer 23, notice 14, how-to 3, letter 2. How-to and letter are thin.
- **Material per draft:** all but 8 of the 200 drafts have at least two bad versions to compare with.
- **How strict this is:** only 17% of versions passed twice. The first-pass copy keeps the meaning on 15 of 40 test drafts by the blind reviewers' count, which is softer.
- **Two runs instead of one:** the first was stopped after 240 versions and resumed with more requests open at once. Same model, prompts and seeds. Both free.
- **Cost:** about 7% of the weekly Codex plan, no paid credits.

## Scan result, December 30, 2026

**All 174 files that uploaded are labelled Human. The other 26 failed to upload.** The floor of 60 is cleared. Cost: 530 credits, 1,831 left.

- **Missing:** w001 to w024, w028 and w029. They are not needed to clear the floor.
- **Only labels were read,** not percentages. That is enough for training by the rule above.
- **The scan told us less than hoped.** These drafts were written from notes on human pages, so a human supplied the ideas. The stage 1 check found the same thing: 24 of 24 on human content. On test drafts, where an AI supplied the ideas, the same model gets 26 of 40, and only 4 of the 10 that Astra says kept the meaning.
- **So the good examples come from the easy kind of draft.** They can teach meaning. They cannot teach how to keep the meaning and sound human on the hard kind, which is what the test measures. This should have been seen before the files were chosen.
- **Still missing:** the AI drafts themselves were not scanned. If Pangram already calls some of them Human, these labels say even less.
