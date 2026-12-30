# Native-draft pairs: 200-pair trial

[Why](../../reports/objective/README.md) · [Builder](../../scripts/native_pairs.py)

Frozen on December 29, 2026, before any draft was generated. This tests whether we can build pairs of **an AI's own draft** and **a human piece making the same points**. No training.

## Recipe

1. **Human side.** English web pages from FineWeb crawls dated 2014 to 2021, 130 to 420 words, at least three paragraphs, one page per site. A model labels the kind of writing and rejects boilerplate, spam, news, encyclopedia text and fragments. The human text is never reworded.
2. **Points.** One model lists every claim, amount, condition and degree of certainty, in shuffled order.
3. **Drafts.** Each human piece is drafted twice, by two different model families, from the list alone. Drafting models never see the original. The request style varies.
4. **Two-way check.** A model from a different family than the drafter compares draft and original. Anything missing, added or changed is listed. One repair is allowed, using corrected points only.
5. **Keep** a pair only if the check is clean after that.

**Drafting models:** Gemini 4 Neon High, GPT-6.3 Astra, and Qwen3 4B running locally. GLM and Inkling wait for a training session, because running them outside one is billed. Claude is not used to select, label or write any training text. It may audit the finished trial.

**Before the trial batch:** a dry run on six pieces checked the prompts. It showed the note-taker swapping plain words for odd synonyms that leaked into drafts, so the note and draft prompts were tightened. A second batch of pages was labeled to fill thin kinds, picked by a simple word signal for advice, how-to, explainer and review writing. The dry-run drafts are not in the trial. Repairs to Qwen drafts are made by Astra, and repairs to other drafts by their own model.

## Good enough to scale

- At least 60% of attempted pairs are kept.
- In a blind audit of 40 kept pairs, at least 36 really make the same points.
- At least six kinds of writing have 10 or more kept pairs.
- A median four-word overlap between draft and human text of at most 0.10, so the drafts are not copies.

The audit mixes in 10 planted drafts that failed their first check, to show whether the auditors catch real differences.

Source texts, points and drafts stay in ignored `data/`. FineWeb is released under ODC-By, but each page keeps its author's rights, so no text is republished here.

## Result, December 29, 2026

**The method works, but one of the four targets was missed, so it is not cleared to scale yet.** 196 of 260 attempts were kept, from 120 human pieces. No paid calls and no Pangram credits.

| Target | Result | |
|---|---|---|
| At least 60% kept | 75% (196 of 260) | Met |
| At least 36 of 40 pass a blind audit | 40 of 40 | Met, see below |
| Six kinds with 10 or more pairs | Opinion 31, advice 37, notice 35, review 33, personal 31, explainer 24 | Met |
| Median four-word overlap at most 0.10 | 0.120, highest 0.408 | **Missed** |

| Drafter | Kept |
|---|---:|
| GPT-6.3 Astra | 92 of 104 |
| Gemini 4 Neon High | 83 of 104 |
| Qwen3 4B, local | 21 of 52 |

- **Why the overlap is high.** The notes sometimes copied the human wording. In pairs with overlap above 0.2, the notes had a median overlap of 0.128 with the human text, against 0.030 in pairs below 0.1. The fix is to check notes in code and redo any that copy, then measure again.
- **The audit is lenient.** Reviewers, who are Claude models, caught 5 of the 10 planted drafts. The five misses were mostly small, such as "deserves" becoming "has a right to", though one included several changes. So 40 of 40 rules out obvious errors, not subtle ones.
- **First drafts drift.** Only 76 of 260 were clean before the repair step.
- **Structure now differs.** Draft and human text have sentence counts within one of each other in 38% of kept pairs, against 75% in the earlier paraphrase data.
- **Not shown.** Nothing was trained, and neither side was scanned by Pangram. The human side is assumed human from its 2014 to 2021 crawl date.

## Retest, frozen December 29, 2026 before any new draft

**One change:** code finds phrases the notes copied from the human text and sends those notes back for plainer wording, up to two rounds. Names, amounts and quotations are exempt. Everything else is unchanged.

- **Pieces:** 60 from the trial, ten each of opinion, advice, notice, review, personal and explainer, drawn at random. Each gets two fresh drafts.
- **Before, same 60 pieces:** 93 of 120 attempts kept, median overlap 0.122 in kept pairs. 55 of the 60 had at least one copied phrase in their notes.
- **Targets:** the same four, unchanged, including a median overlap of at most 0.10 with names counted.
- **Audit:** 40 kept pairs and 10 planted drafts again. The last reviewers missed half the planted drafts, so this time they must list both texts' claims before deciding. That makes the audit stricter than the first one.
- Scaling up waits for the owner even if all four are met.

### Retest result, December 29, 2026

**Better, but the overlap target was missed again, by a hair.** 80 of 120 attempts were kept.

| Target | Before, same 60 | After | |
|---|---:|---:|---|
| At least 60% kept | 78% | 67% (80 of 120) | Met |
| At least 36 of 40 pass a blind audit | | 38 of 40 | Met |
| Six kinds with 10 or more pairs | | 10 to 16 each | Met |
| Median four-word overlap at most 0.10 | 0.122 | 0.103 | **Missed** |

- **The copy check works.** Copied phrases in the notes fell from 175 to 11, and first drafts fell from 0.118 to 0.090.
- **The repair step puts some wording back.** Among repaired drafts, overlap rose from 0.098 to 0.109.
- **Fewer pairs survive.** Plainer notes lose some precision, so more drafts still differed in meaning after one repair (40 against 27).
- **The stricter audit is more believable.** Reviewers caught 7 of 10 planted drafts, up from 5. The planted sets differ, and five of these ten came from Qwen, whose errors are easier to spot. The two kept pairs that failed had small shifts of stance or certainty.
- **Possible next rule, not yet tested on new pieces.** Dropping any pair above 0.20 would leave 69 of these 80 with a median of 0.090. It was chosen after seeing these results, so it needs confirming on fresh pieces.

## Fresh confirmation, frozen December 30, 2026 before any new draft

The owner approved this: add the cap, build 200 new pairs, and go on to 2,000 only if they pass.

- **One change:** a pair is dropped when its four-word overlap with the human text is above 0.20. The copy check on the notes stays. Nothing else changes.
- **Pieces:** 180 human pieces that no earlier batch drafted from, spread as evenly over the kinds as the supply allows, with two drafts each. That is 360 attempts, fixed in advance. The retest rate predicts about 207 pairs.
- **Targets:** the same four. A pair dropped by the cap **counts as not kept** in the 60% target. That is the strict reading, and it makes that target the likely one to miss: on the retest it would have been 57.5% (69 of 120).
- **Audit:** 40 kept pairs and 10 planted drafts, with the stricter reviewer instructions from the retest.
- **Decision:** all four met means scaling to 2,000. Any miss means stopping and reporting to the owner.

### Confirmation result, December 30, 2026

**All four frozen targets were met, but the blind audit was weak, so it is being repeated before scaling.** 220 of 360 attempts were kept, from 150 human pieces.

| Target | Result | |
|---|---|---|
| At least 60% kept, cap drops counted as failures | 61% (220 of 360) | Met, narrowly |
| At least 36 of 40 pass a blind audit | 39 of 40 | Met, see below |
| Six kinds with 10 or more pairs | Personal 51, advice 49, opinion 37, review 31, notice 24, explainer 19 | Met |
| Median four-word overlap at most 0.10 | 0.083, highest 0.182 | Met |

- **The cap removed 19 pairs** that otherwise passed.
- **By model:** Neon 107 of 144, Astra 104 of 144, Qwen only 9 of 72.
- **The reviewers caught 3 of 10 planted drafts,** down from 7. Several misses were small, but one changed the speaker from first to third person and one had five listed differences. 39 of 40 is therefore weak evidence.

**Second audit, frozen before it runs.** The same 50 items go to new blind reviewers, who must write out both texts' claims and grade every difference as material or minor. Material means a reader would come away with a different fact, instruction, stance, speaker or certainty, or would miss a point. If fewer than 36 of the 40 kept pairs are free of material differences, scaling stops and the owner is told, even though the four targets were met. How many planted drafts get any difference listed is reported beside it.

**Second audit result.** None of the 40 kept pairs had a material difference, so scaling goes ahead. The reviewers listed a difference in all 10 planted drafts and called five of them material.

**What it does show:** small shifts are common. 33 of the 40 kept pairs had at least one minor difference, 1.7 per pair on average across about 14 claims. Typical ones are a contrast turned into a cause, or "began to realize" becoming "realized". The pairs make the same points, but they are not claim-for-claim identical, and a model trained on them could learn that looseness.

## Scaling to 2,000, started December 30, 2026

- **Recipe:** unchanged, including the three drafters and the 0.20 cap. The 220 confirmation pairs count towards the 2,000. The trial and retest pairs do not.
- **Pieces:** unused human pieces only, with kinds as even as the supply allows, shuffled into batches of 120 by [the runner](../../scripts/native_scale.py).
- **It stops by itself** if a stage fails, more than a tenth of a batch's drafts are missing or never checked, or a batch keeps under half its attempts.
- **After it finishes:** the same four targets on the full set, with a fresh strict audit. Training still needs the owner's approval.

### Stopped at 871 pairs, December 30, 2026

**Short of 2,000: the run stopped by itself when the Gemini plan limit ran out.** Four of 13 batches finished. With the 220 confirmation pairs there are 871, from 565 human pieces.

| Target | Result on what exists | |
|---|---|---|
| At least 60% kept | 66% (871 of 1,320) | Met |
| At least 36 of 40 pass a blind audit | 39 of 40 without a material difference, from the 651 new pairs | Met |
| Six kinds with 10 or more pairs | Personal 236, advice 172, opinion 163, review 116, explainer 86, notice 68, plus how-to 17 and letter 13 | Met |
| Median four-word overlap at most 0.10 | 0.076, highest 0.199 | Met |

- **Audit detail.** All 10 planted drafts had a difference listed, two of them graded material. 31 of the 40 kept pairs had minor differences only. The one failure is a Qwen draft that turned a company speaking to its customer into a third-person description.
- **Drafters.** Astra 406 pairs, Neon 397, Qwen 68 of 264 attempts.
- **Possible spending.** The Gemini CLI has automatic use of AI credits switched on in the owner's settings, which was not checked before the run. The balance reads 0 now and the logs do not show what it was before, so spending is unknown, not confirmed as $0. The runner now reads the plan limits before every stage and stops at 30% of the five-hour limit or 12% of the weekly limit.
- **To resume.** The weekly limit resets on January 2, 2027 at 23:38 UTC. Two batches stopped part-way through note repair and will redo that step. Nine batches remain, enough on paper to pass 2,000.
