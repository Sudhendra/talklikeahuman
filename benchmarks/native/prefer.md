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

# Adding hard drafts

The owner approved this on December 30, 2026, after the scan above. Rules written before any of these drafts existed. A hard draft is one where the AI supplies the ideas as well as the words, like the test drafts.

1. **Briefs:** Astra invents 200 one-line writing tasks, 20 in each of the ten test genres. Any that shares a topic with an earlier test brief is dropped. The next test gets new briefs that share no topic with these.
2. **Drafts:** Astra 6.3 High writes them under the same instruction as the test drafts. Claude writes none, since its text is for testing only, and the Gemini limit is used up until January 2. So all hard drafts sound like Astra, while half of each test is Claude's writing.
3. **Versions and meaning:** as above. Six per draft from the first-pass copy, and a good one passes Astra twice.
4. **Scan, at most 100 files and an estimated 320 credits:** 90 good versions, one per draft where possible, then second versions of the same drafts if there are too few. Plus 10 AI drafts from the first batch, unrevised, to see whether Pangram flags them at all.
5. **Stop if fewer than 25 of the 90 are labelled Human.** Otherwise freeze the training settings here and train on these together with the 174.

If 5 or more of the 10 unrevised drafts are labelled Human, the 174 labels show little and that is reported before training.

## Hard drafts collected, December 30, 2026, before any scan

**99 files are ready, about 299 credits.** They are 89 good versions and 10 unrevised AI drafts, mixed under neutral codes.

| | Hard drafts | First batch |
|---|---:|---:|
| Versions written | 1,200 from 200 drafts | 2,580 from 430 |
| Passed Astra twice | 103 (9%) | 428 (17%) |
| Drafts with a good version | 70 (35%) | 245 (57%) |
| Usable, after the copying limit and needing a bad version | 63 | 243 |

- **Keeping the meaning is about twice as hard on these drafts.** That fits the split seen in the scans.
- **Second and later versions were needed.** The 89 come from 63 drafts, one short of the 90 planned.
- **Uneven mix:** explainer 33, culture 10, email 9, advice 8, how-to 6, notice 6, work 6, opinion 4, personal 4, review 3. More than a third are explainers, so other kinds will be taught less.
- **Cost:** about 3% of the weekly Codex plan, no paid credits. The run was free.

## Hard scan result, December 30, 2026

**The floor is cleared: 46 of 89 faithful rewrites are labelled Human, 25 were needed.** All 99 files uploaded. Cost: 296 credits, 1,535 left.

| | Human | Mixed | AI |
|---|---:|---:|---:|
| Faithful rewrites of hard drafts | 46 | 11 | 32 |
| Unrevised AI drafts from the first batch | 7 | 3 | 0 |

**The second rule is triggered: 7 of the 10 unrevised drafts are labelled Human, and none AI.** An AI draft written from notes on a person's page often passes with no help. So the 174 labels do not show that the model made anything sound human. Those rewrites are still faithful and still labelled Human, so they can teach meaning. The same doubt covers the input side of all 871 pairs built this way.

- **The 46 come from 31 drafts.** Those drafts have 119 bad versions to compare with. Nine of them also have a faithful version that was not labelled Human.
- **Uneven by kind.** Human labels: explainer 27 of 33, culture 5 of 10, advice 5 of 8, work 3 of 6, how-to 2 of 6, notice 2 of 6, email 1 of 9, personal 1 of 4, opinion 0 of 4, review 0 of 3.
- **Copying costs human labels.** Median four-word overlap with the draft is 0.116 for Human and 0.163 for both Mixed and AI.
- **Not known:** whether the hard drafts themselves are flagged. The earlier Astra pilot drafts all were, but these were not scanned. Explainers pass so often that some of their drafts may pass unrevised too.
