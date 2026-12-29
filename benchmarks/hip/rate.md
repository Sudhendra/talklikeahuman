# How often does one pass work?

[Stage 1](README.md) · [Builder](../../scripts/hip_rate.py)

Frozen on December 29, 2026, before any of these scans or meaning checks. Stage 1 found one passing rewrite by choosing among many. This measures how often a single, unselected rewrite passes, and whether the halfway or final checkpoint is better. No training.

## Samples

All 64 one-pass rewrites that already exist at temperature 1.0: eight seeds for each of the four Astra pilot drafts, from the halfway checkpoint (`early-hot`) and the final one (`final-hot`, pass 1). None is dropped for length or quality. Two final-checkpoint texts were scanned in stage 1. Their results are reused, so 62 are uploaded.

## Checks

1. **Meaning first.** One blind AI reviewer per draft judges all 16 rewrites, mixed across checkpoints and under neutral codes. They see no score, checkpoint or earlier verdict. Any omission, addition or changed claim that a careful reader would notice as different fails. Verdicts are recorded before any scan result is read. These verdicts are used for both checkpoints, even where they differ from the stage 1 review.
2. **Pangram 4.2.** The owner uploads each file once. A pass is a Human label with a report of 100% Human Written. Mixed and AI are misses. A missing scan is unresolved, not a miss.

## Reporting

For each checkpoint, out of 32: Pangram passes, faithful rewrites, and both together. Also by draft. The better checkpoint is the one with more rewrites passing both, then more Pangram passes, then lower held-out loss.

Eight samples of one draft are not independent, and there are only four drafts. The rate describes these drafts. Only a large gap between checkpoints would mean anything. The two reused scans were chosen in stage 1 partly by meaning, but every sample in both sets is included, so that does not bias the rate.

## Meaning verdicts, recorded before reading any scan

| Draft | Halfway checkpoint | Final checkpoint |
|---|---:|---:|
| Fan photo | 0 of 8 | 4 of 8 |
| Orchestra column | 0 of 8 | 0 of 8 |
| Kiln notice | 2 of 8 | 7 of 8 |
| Night train | 0 of 8 | 3 of 8 |
| **All** | **2 of 32** | **14 of 32** |

Faithful codes: s01, s02, s03, s04, s08, s15, s22, s23, s25, s28, s33, s40, s42, s43, s47, s58.

These reviewers were asked to fail only changes a careful reader would notice. Stage 1 failed any change. On the 32 final-checkpoint rewrites judged both times, the two reviews agreed on 23. 9 went from fail to faithful and 0 from faithful to fail. About a third of these verdicts were called close by the reviewers, so small differences in the counts are noise.
