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
