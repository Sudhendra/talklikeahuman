# Do native-draft pairs help?

[Pairs](README.md) · [Stage 1](../hip/README.md) · [Frozen plan](train.json) · [Briefs](briefs.tsv) · [Trainer](../../scripts/native_train.py) · [Scorer](../../scripts/native_eval.py)

The owner approved training on the 871 pairs. More pairs get built only if this helps. Frozen on December 30, 2026, before any training, rewrite, meaning check or scan.

## Training

One free Fireworks run. It loads the stage 1 final model with a fresh optimizer and continues for three epochs on the 871 pairs, less every pair from 40 human pieces, held out for loss only. The peak learning rate is 1e-4, half of stage 1's, because the model is already trained. The last checkpoint is the one tested. Held-out loss is reported and does not choose anything: in stage 1 the checkpoint with the lower loss kept meaning far less often.

All pairs go in, including the one the blind audit failed. Removing it would let the auditor, Claude, select training text.

## Test

- **Drafts:** 40 fresh ones, four in each of ten genres. Astra 6.3 High wrote 20 and Claude wrote 20. Claude is a drafter the model has never trained on, and none of its text is used for training. Neon is left out because its weekly plan limit is nearly used up.
- **Two models, one try each:** the untouched stage 1 model ("before") and the new one ("after") rewrite the same 40 drafts with the same seeds at temperature 1.0. That makes 80 rewrites. None is replaced for quality.
- **Meaning first.** Blind AI reviewers get both rewrites of each draft under neutral codes. Any omission, addition or changed claim that a careful reader would notice fails. Verdicts are recorded before any scan is read.
- **Then Pangram.** The owner uploads all 80, about 240 credits. A pass is 100% Human Written. Mixed, AI and 99% or less are misses.

## Decision

A win needs both checks.

| Result | Reading | Next |
|---|---|---|
| "After" wins at least 18 of 40 and no more than two genres have no win | Gate 1 of the [proposal](../../reports/objective/README.md) passed | Finish the 2,000, then propose the next stage |
| Otherwise, "after" wins at least 6 more drafts than "before" | The data helps | Finish the 2,000 and retrain |
| Anything else | Not enough | Stop building pairs and rethink |

Six more wins is a judgment call. With 40 drafts, a smaller gain could easily be luck.

**Limits.** One training run and one rewrite per draft. The original drafts are not scanned, so any that Pangram would already call Human are not known. Earlier unrevised Astra pilot drafts were all flagged as AI. The new model has had more training steps as well as new data, so a gain cannot be credited to the data alone.

## Training result, December 30, 2026

The free run finished: 66 steps in about 80 minutes, on 807 training pairs. **Loss on 64 held-out pairs fell after one pass and then rose past its starting point, so the final model overfit.**

| Pass | Held-out loss |
|---|---:|
| Before | 1.207 |
| 1 | 0.978 |
| 2 | 1.126 |
| 3, the model tested | 1.246 |

All 80 rewrites completed. The new model stays much further from the draft's wording (median four-word overlap 0.069 against 0.182) and always keeps paragraphs, where stage 1 never did.

## Meaning verdicts, recorded before any scan

| | Before | After |
|---|---:|---:|
| Faithful, of 40 | 24 | 11 |
| Called close by the reviewer | 21 | 18 |
| Reads badly | 0 | 4 |

**The new model keeps meaning less often, so 18 wins is already out of reach.** It can win at most 11. "The data helps" is still possible only if it beats the old model by six. Typical failures are dropped details, a two o'clock ceremony becoming one o'clock, and garbled sentences. All four reviewers passed fewer of the new model's rewrites than the old model's.

Each reviewer judged ten drafts, and about half the verdicts were called close. The rewrites differ in paragraphing, so reviewers could tell two styles apart, but not which was new.

Faithful codes: r01, r02, r07, r08, r12, r16, r20, r23, r24, r25, r28, r29, r31, r36, r37, r39, r40, r45, r48, r53, r54, r56, r57, r59, r60, r63, r64, r70, r72, r73, r74, r76, r77, r78, r80.

## Pangram result, December 30, 2026

**By the frozen rule, this is not enough: stop building pairs and rethink.** The new model wins at most 6 of 40 drafts, the old one at most 3. The rule asked for 18, or 6 more than the old model.

| Of 40 | Before | After |
|---|---:|---:|
| Labeled Human | 3 | **20** |
| Mixed | 0 | 5 |
| AI | 37 | 15 |
| Meaning kept | **24** | 11 |
| Both, at most | 3 | 6 |

- **The pairs did the job they were built for.** Seventeen drafts moved to Human and none moved back. It happens on both drafters: 13 of 20 Astra drafts and 7 of 20 Claude drafts, though the model never trained on Claude's writing.
- **Meaning is now the blocker.** Of the 20 rewrites labeled Human, 14 changed the meaning. Reviewers called 6 of those 14 close.
- **Wins:** how-to 2, explainer 2, notice 1, work 1. The other six genres have none, and advice has no Human label at all.

**Limits.** Only labels were read, not percentages, so the win counts are upper bounds. A Human label below 100% would be a miss. The reading would change only if all three of the old model's wins fell short and none of the new model's did. The new model had more training as well as new data, and it keeps paragraphs where the old one does not, so the gain cannot be credited to wording alone. One training run, one try per draft. These 40 drafts are now development data.

The owner uploaded the 80 files for 266 credits. The labels were read from pictures of the results list the owner left open. Reading it needed scrolling; nothing was clicked.

**Confirmed.** The owner opened the report for r29, one of the old model's three wins, and it is 100% Human Written. The old model therefore has at least one win and the new one at most six, so the gain is at most five. The "not enough" reading is final whatever the other reports show.

## First-pass copy, frozen December 30, 2026 before its rewrites

The owner approved testing the checkpoint saved after the first of three passes, where held-out loss was lowest. No new training. The question is whether stopping early keeps the meaning while staying human.

- **Rewrites:** the same 40 drafts, one try each, same seeds and temperature, in a new free run that only loads the saved state. Its held-out loss must match the recorded value before it rewrites anything.
- **Meaning:** five new blind reviewers judge all three models' rewrites side by side under new codes, with the same instructions. Comparing within one review avoids mixing stricter and softer reviewers. The earlier verdicts stay as they are.
- **Scan only if it earns it:** the first-pass copy must keep the meaning on at least 6 more drafts than the final model in this new review. Otherwise no credits are spent and the next step is tightening the pairs.
- **If scanned (40 files, about 135 credits):** at least 9 of 40 wins, six more than the old model's three, means one pass is the recipe to build on. Anything less means tightening the pairs.
- **Not a clean result either way.** These drafts have been used once already and this is a second pick from the same run. A pass here would need confirming on new drafts.

### First-pass meaning result, recorded before any scan

**The first-pass copy earned its scan.** It kept the meaning on 15 drafts, 9 more than the final model in the same review. The rule asked for 6 more.

| Of 40, same reviewers | Before | First pass | Final |
|---|---:|---:|---:|
| Meaning kept | 21 | 15 | 6 |
| Differences listed | 71 | 86 | 93 |
| Reads badly | 0 | 1 | 3 |

- **Direct comparison:** 12 drafts kept their meaning only in the first-pass version, 3 only in the final one.
- **Stopping early recovers part of the loss, not all.** The old model still keeps meaning more often.
- **These reviewers were stricter.** They passed 6 of the final model's rewrites where the first review passed 11, and 21 of the old model's where it passed 24. No verdict moved the other way. One reviewer passed none of the first-pass copy's eight, so the result varies by reviewer or draft.
- **At most 15 wins are possible.** The bar is 9.

### First-pass Pangram labels, before the percentages were read

**Exactly at the bar: 9 wins if all nine Human labels are 100%.** One report below 100% means the bar is missed.

| Of 40, same meaning review | Before | First pass | Final |
|---|---:|---:|---:|
| Labeled Human | 3 | **26** | 20 |
| Meaning kept | 21 | 15 | 6 |
| Both, at most | 2 | **9** | 3 |

- **One pass beats three on both checks.** It has more Human labels as well as more faithful rewrites.
- **The nine:** k21, k29, k39, k43, k48, k59, k63, k71, k86. They cover six genres: email 3, explainer 2, and one each of advice, notice, how-to and culture. The owner needs to open them for the percentages.
- **Meaning still blocks most drafts.** 17 of the 26 Human rewrites changed it, 8 of them close calls. Six of the nine wins were close calls too.
- **By drafter:** 15 of 20 Astra drafts and 11 of 20 Claude drafts are labeled Human.

The owner uploaded the 40 files for 127 credits and asked for the labels to be read from screenshots. That needed scrolling; nothing was clicked.

### First-pass final result, December 30, 2026

**Eight wins, one short of the bar of nine.** The owner opened the nine reports. Eight are 100% Human Written. k59, the advice piece, is 99% and counts as a miss.

By the frozen rule the next step is tightening the pairs. The bar stays where it was set. One pass still did better than three (8 wins against at most 3 in the same review) and is the better starting point for the next run, but it is not confirmed on new drafts. The other 17 Human labels were not opened. Those rewrites had already failed on meaning, so they cannot change the count.
