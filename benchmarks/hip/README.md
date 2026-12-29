# Stage 1: can Inkling learn human wording?

[Protocol](../../docs/original-idea.md) · [Frozen plan](plan.json) · [Runner](../../scripts/hip.py) · [Why human targets](../../reports/signal/README.md)

Frozen on December 28, 2026, before training. The question is narrow. After fine-tuning on AI paraphrase to human original, can Inkling 2 Small produce any faithful rewrite of an Astra draft that Pangram 4.2 labels 100% Human Written?

## Data

The [released pairs](https://huggingface.co/datasets/YixuanEvenXu/HIP-training-and-evaluation-data) come from [Base Models Look Human To AI Detectors](https://arxiv.org/abs/2605.19516). The dataset card lists its license as "other", so upstream terms apply. Text stays in ignored `data/`.

The filter drops pairs that would teach invention or copying: a human target with a number the AI input lacks, more than one missing name, a length ratio outside 0.8 to 1.35, a meaning score below 9, markup, or 4-gram overlap above 0.16. It also drops anything overlapping Original30 or the pilot drafts. The counts are in the frozen plan.

## Training and sampling

Fireworks free tier only. The steps, learning rate, checkpoints, temperatures and seeds are in the plan. All samples come from the active session. The four Astra pilot drafts are development data and were already scanned at 100% AI.

**Amendment, before any samples.** The first run used batches of 16 for 600 steps at a peak learning rate of 1e-4. Free-tier steps took about 170 seconds each whatever their size, which meant roughly 28 hours. It was stopped at about 21 steps with no checkpoint and no samples. The replacement uses batches of up to 64 (32,000 tokens at most) and a peak rate of 2e-4. The pairs, two epochs, samples and selection rule are unchanged.

## Choosing what to scan

This stage tests whether a passing rewrite exists, so choosing among samples is allowed. It is not a one-output result.

1. Take every completed `final-hot` sample from passes one to three. Drop lengths outside 0.8 to 1.3 of the draft.
2. Rank each draft's samples with the local multi-genre probe from [the signal study](../../scripts/signal/control.py), lowest AI score first.
3. A reviewer who sees no score, pass or condition checks meaning in batches of six in that order. Any addition, omission or changed claim fails.
4. Scan the first faithful sample per draft. If no sample is faithful, scan the best-ranked one and record that it cannot win.
5. Four scans, about 12 credits. Stop if the displayed balance would fall below 90.

**Gate.** At least one of four must be 100% Human Written with meaning intact. Otherwise stop.

## Results, December 29, 2026

**The gate passed, narrowly.** One of four rewrites is 100% Human Written on Pangram 4.2 with its meaning intact. The original draft had scanned at 100% AI. This shows a passing rewrite exists. It is not a pass rate: the sample was chosen from 22 reviewed rewrites of that draft.

| Step | Loss on 128 held-out pairs |
|---:|---:|
| 0 | 0.915 |
| 79 | 0.753 |
| 159 | 0.858 |

The loss rose after the first epoch, so the final model overfit. The rule names the final model, so its samples are still the ones scanned. The run finished on the free tier with no new Fireworks charge.

The local probe flagged 50% of final-model rewrites after one pass, 38% after two and 19% after three. At temperature 0.45 it flagged 59%. On 128 held-out pairs this probe caught only 16% of AI inputs, so these rates are for ranking and do not predict Pangram.

| Draft | Reviewed | Faithful | Sample scanned | Pangram label | Win |
|---|---:|---:|---|---|---|
| a01, fan photo | 22 | 3 | Faithful, pass 1, probe rank 11 | **100% Human Written** | **Yes** |
| a02, orchestra column | 24 | 0 | Unfaithful, pass 3, probe rank 1 | AI | No |
| a03, kiln notice | 24 | 3 | Faithful, pass 3, probe rank 15 | Mixed | No |
| a04, night train | 24 | 1 | Faithful, pass 1, probe rank 6 | AI | No |

The a01 report was read in full and shows version 4.2. For the other three only the label in the scan history was read, not the percentage or version.

The local probe did not predict Pangram on these four. The passing sample had the highest AI score of the four, and the sample with the lowest was labeled AI. It should not be used to choose samples again without better evidence.

**Second meaning check.** Because the gate rests on one sample, a second blind reviewer read it among six unlabeled a01 rewrites. It passed again, at about 70% confidence. The closest calls were "turned through part of a revolution" becoming "moved a little" and "several different speeds" becoming "different speeds". The two reviewers agreed on five of the six rewrites.

Seven of 94 reviewed rewrites kept the meaning: five from pass 1 (of 32) and one each from passes 2 and 3 (of 31 each). Two of the 96 samples fell outside the length limits and were not reviewed. Most failures were small: "many" became "most", "can" became "will", "weeks" became "hours". The orchestra column lost its opening argument in many samples.

Of the 128 final-model rewrites of the pilot drafts, only one had any paragraph breaks. Only 0.1% of the human training targets have more than one paragraph, so the model learned to write a single block.

**Departures from the plan.** Reviewers saw all of a draft's candidates in one sitting, still without scores, passes or conditions, instead of stopping at the first faithful batch. One AI reviewer covered each draft. The second check above was added after the a01 score was known, though its reviewer was not told the score. The choice of sample still followed the ranked order. The owner ran the four scans as file uploads from their own account. The balance before the scans was not recorded, so the exact cost is unknown. It stayed far above the 90-credit floor.
