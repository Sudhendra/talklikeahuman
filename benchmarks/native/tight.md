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

## Retraining test, frozen before the tightened pairs were seen

- **Training:** the stage 1 final model again, one pass over the tightened pairs, on the same learning-rate schedule as the first pass of the [earlier run](train.md). The same 40 human pieces stay held out. Dropped pairs mean fewer steps.
- **Drafts:** 40 [new ones](briefs2.tsv), four in each of ten genres, 20 from Astra 6.3 High and 20 from Claude. Nothing has been trained, chosen or tested on them.
- **Compared models:** the first-pass copy trained on the original pairs ("first") and the new model ("tight"). One try each, same seeds, temperature 1.0. Testing both on new drafts also shows whether the first-pass copy's 8 of 40 holds up.
- **Meaning:** five blind reviewers, both rewrites of a draft side by side, same instructions as before, recorded before any scan.
- **Scan:** if "tight" keeps the meaning on fewer drafts than "first", stop without spending credits. Otherwise the owner uploads all 80, about 260 credits.
- **Human** means a report of 100%. Every Human label that decides a win must have its percentage read.

| "Tight" result | Next |
|---|---|
| 18 or more wins, no more than two genres without one | Gate 1 passed. Build more pairs this way, then propose the next stage |
| Otherwise, at least 6 more wins than "first" | Tightening works. Build more pairs this way and retrain |
| Anything else | Cleaner pairs alone are not enough. Stop and propose training directly on meaning |

## Tightening result, December 30, 2026

**Passed: 465 of 871 pairs remain, and they are far closer in meaning.**

| By Astra's own count, all 871 | Shifts per pair | Clear shifts per pair |
|---|---:|---:|
| Before | 7.2 | 1.1 |
| After one repair | 3.4 | 0.5 |
| After two | 2.1 | 0.3 |

| Blind check, 40 kept pairs | Old version | Tightened | Needed |
|---|---:|---:|---|
| Differences listed | 150 | 22 | At most 75 |
| Of them material | 6 | 1 | At most 6 |
| Pairs with no material difference | 34 | 39 | At least 36 |

- **Kept by drafter:** Gemini 242, Astra 185, Qwen 38. By kind: personal 104, advice 103, opinion 79, review 66, explainer 52, notice 43, how-to 13, letter 5.
- **Thirteen pairs** kept the meaning but went over the 0.20 overlap cap. Median overlap among kept pairs rose from 0.075 to 0.091.
- **Cost:** about 10% of the weekly Codex plan, no paid credits.
- **What it changes besides meaning:** the training set is about half the size, so one pass has about half the steps. A weaker result could come from that.

## Retraining result: meaning, recorded before any scan

**Tightening the pairs did not make the model keep meaning more often: 15 of 40 for both models.**

| Of 40 new drafts, same reviewers | First pass, original pairs | One pass, tightened pairs |
|---|---:|---:|
| Meaning kept | 15 | 15 |
| Differences listed | 116 | 99 |
| Failures called close | 11 of 25 | 8 of 25 |
| Reads badly | 2 | 2 |

- **It is a tie, not the same drafts.** Each model kept 11 drafts the other lost, and both kept 4. That much disagreement suggests a lot of chance in a single try.
- **The first-pass copy's meaning rate held up** on new drafts: 15 of 40 again.
- **Failures look the same as before:** invented details ("next Wednesday" became a date), dropped lines, dollars becoming pounds, "I" becoming "we".
- **Training:** 430 pairs, 11 steps, free tier. Held-out loss fell from 1.114 to 0.877. That number is on tightened text and cannot be compared with the earlier run's.
- **What this does not show.** The new model had about half the pairs and half the steps, so cleaner pairs may have made up for less training. This test cannot separate the two.

**Where the frozen rule stands.** A tie allows the scan. Eighteen wins are out of reach, since at most 15 are possible. "Tightening works" would need the new model to win at least 6 more drafts than the other despite the tie on meaning, which is unlikely. The 80 files are ready and unscanned.

Faithful codes: r06 r09 r12 r17 r19 r20 r21 r22 r26 r34 r41 r44 r48 r49 r53 r54 r55 r56 r58 r59 r61 r62 r70 r71 r73 r74 r75 r77 r78 r80.
