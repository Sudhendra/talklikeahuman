# The Astra experiment

**Primary question.** Can Astra 6.3 High use repeated Pangram feedback to bring its own writing across topics and genres to 100% Human Written while preserving meaning? Can a general one-pass model learn this behavior from the original drafts and successful revisions, then beat EcoHuman-1 on identical inputs?

The owner's articles and tweets were examples of optional context. The primary test runs without writing samples. No personal material is needed. The variable we want to isolate is access to Pangram feedback during revision.

**Status.** This is the active plan. The original observation is anecdotal. The [0/30 baseline](../reports/original30/README.md) trained Inkling to recover forum answers from AI edits. It never tested this loop. The [first teacher pilot](../reports/astra4/README.md) is complete. Neither group converted any of the four drafts. The [xhigh follow-up](../reports/replay4/README.md) found that all three historical winners lost the full human label under 4.2. Neither session strategy converted a flagged short draft. Training was paused pending faithful conversions until the change of direction below. The earlier [implementation plan](implementation-plan.md), [diagnosis](../reports/original30/diagnosis.md) and forum-based feedback packet are historical context.

## Approved change of direction, December 28, 2026

The owner approved [stage 1](../benchmarks/hip/README.md) of the [human-target plan](../reports/signal/README.md). All 34 scanned Astra revisions stayed 0% human, so Astra could not supply passing targets. The new teacher is Inkling 2 Small, fine-tuned on released pairs of AI paraphrases and their human originals.

- **What stays.** The goal, the $0 budget, the 100% Human Written plus preserved meaning rule, one output per draft in the final test, and Original30 kept out of training, development and selection. The Astra results stay in the record as a failed teacher.
- **What changes.** Training is no longer paused. Supervised targets may be human-written originals from the public pairs. The earlier rule that targets must come from passing Astra revisions is suspended for this track.
- **Gate.** Stage 1 may use about 12 credits on four development rewrites. If none is 100% Human Written on Pangram 4.2 with meaning intact, stop and rethink. Later stages need a new decision from the owner.
- **Result, December 29, 2026.** The gate passed with one of four. The sample was chosen from many, so one-pass reliability is untested. Only 7 of 94 reviewed rewrites kept the meaning. [Details](../benchmarks/hip/README.md).
- **One-pass rate, December 29, 2026.** Without selection, the final checkpoint passes both checks 6 times in 32, on two of the four drafts. [Details](../benchmarks/hip/rate.md).
- **Gate 0, December 29, 2026.** On inputs that began as human writing, 24 of 24 rewrites are labeled Human. This supports training on drafts an AI wrote from scratch. [Details](../benchmarks/hip/gate0.md).
- **Pair trial, December 29, 2026.** The owner approved a trial of pairs whose input is an AI's own draft. 196 of 260 attempts were kept. Three of four targets were met; drafts still share too much wording with the human text. A same-day retest with a copy check cut the overlap from 0.122 to 0.103, just over the 0.10 limit. [Details](../benchmarks/native/README.md).
- **Scaling pairs, December 30, 2026.** Dropping pairs above 0.20 overlap was confirmed on 180 fresh pieces: all four targets met, and 40 of 40 pairs had no material difference in a stricter audit. The owner approved building 2,000 on that condition. The build stopped at 871 pairs on a plan limit; those pass the same four targets. [Details](../benchmarks/native/README.md).
- **Training on the 871 pairs, December 30, 2026.** The owner approved one free Fireworks run. It continues the stage 1 model and compares it with the untouched stage 1 model on 40 fresh drafts, one rewrite each. More pairs are built only if it helps. Result: Human labels rose from 3 to 20 of 40, but faithful rewrites fell from 24 to 11, so wins went from at most 3 to at most 6. That misses the frozen mark, so pair building stops until the owner picks a fix for meaning. The checkpoint after one pass did better, with 26 Human labels, 15 faithful and 8 wins, one short of its bar of 9. The frozen next step is tightening the pairs. [Frozen test](../benchmarks/native/train.md).
- **Tightened pairs, December 30, 2026.** The owner approved repairing small meaning shifts in the pairs and retraining for one pass. 465 pairs passed, and blind reviewers found 22 differences where the old versions had 150. The retrained model still kept the meaning on 15 of 40 new drafts, the same as the model it was compared with. [Details](../benchmarks/native/tight.md).
- **Astra as the meaning judge, December 30, 2026.** The owner approved training directly on meaning, after a check of the judge. Astra passed: all 19 rewrites it accepted were also accepted by blind reviewers, and it picked the faithful one of two in 21.5 of 22 cases. [Details](../benchmarks/native/judge.md).
- **Training on meaning and Pangram together, approved December 30, 2026.** The first-pass copy wrote 2,580 versions of 430 training drafts. 200 that Astra passed twice are ready for the owner to scan. Those labelled Human become the preferred side in preference training. [Rules](../benchmarks/native/prefer.md).
- **Hard drafts added, December 30, 2026.** All 174 files that uploaded were labelled Human, because a person had supplied the ideas behind those drafts. The owner approved adding drafts whose ideas come from Astra, like the test drafts. 89 faithful versions and 10 unrevised drafts are ready to scan. [Details](../benchmarks/native/prefer.md#adding-hard-drafts).

## First test the observation

These are proposed pilot settings. Freeze the briefs, prompts, budget and grading rules before seeing results.

1. **Generate four fresh drafts with Astra 6.3 High.** Use four unrelated briefs across genres, about 220–260 words each. Give Astra only the brief. Exclude all existing test families. Save the originals and their claims before revision.
2. **Scan each original in the Pangram browser.** Keep every ID. Report initially Human, Mixed and 100% AI drafts separately. An already Human draft cannot earn a conversion.
3. **Feed the actual report back to Astra 6.3 High.** Start with the raw draft and its report. On each subsequent round retain the original for meaning checks and supply the previous revision and its report, including any highlighted spans. Save every attempt before scanning it. Reuse a scan for identical text. Stop at the first 100% Human Written result or after three revisions. No off-record retries.
4. **Check meaning independently.** Hide the score, condition and round from the reviewer. Compare each candidate with the original for additions, omissions, changes in speaker, conditions, numbers, dates, quotations, uncertainty and negation. Equivalent wording is fine. Any change in meaning makes that candidate a miss. Record pre-existing errors separately.
5. **Report conversions by round.** Show the share of initially flagged drafts that passed both checks after one, two and three revisions. Include failures and total scans. Mark missing reports as unresolved.

### One comparison

For the same drafts, use separate Astra contexts with the same revision goal, model settings and number of rounds. Withhold all Pangram results from this control. Save the attempts and scan the matched endpoint. Compare faithful conversions at the same round. Earlier unscanned control attempts have unknown labels. This tests whether seeing feedback helps beyond having more chances to revise.

Four drafts are a feasibility check. If the loop works, replicate on fresh topics before scaling. If both conditions do equally well, report that the pilot did not show added value from feedback. Test transfer to drafts from other generators separately.

## Train on the demonstrated behavior

After replication, freeze the teacher procedure and collect fresh **training-only** families. Keep the pilot, training, development and final test families disjoint, including every revision. Use the approved teacher and real browser checks. Keep raw text, scores, prompts and attempt histories outside Git. Log model, report version, word count, credits, content hashes, blinded verdicts and stopping reason.

| Record | What belongs in it |
|---|---|
| Student input | Fixed rewrite instruction and the original AI draft |
| Supervised target | First faithful Astra 6.3 High rewrite that scored 100% Human Written on an initially flagged draft |
| Preferred contrast | Same passing rewrite versus an earlier faithful, flagged attempt on the identical draft |
| Fidelity contrast | Faithful success versus a changed-meaning attempt on that draft, separately labeled even if both passed Pangram |
| No qualifying success | Keep in the denominator and failure log. No positive training row |

Record the first passing round. The first revision already sees feedback from the original scan. Keep control outputs separate from the primary training targets.

1. **Start with supervised fine-tuning (SFT).** Apply loss to the answer only. Use one verified target per family. Save a starting snapshot and generate from it and the tuned checkpoint on fresh development inputs. Measure faithful conversions and copy rate. Ensure there are successful feedback-driven examples before calling the result a distillation of iteration. The v1 runner currently evaluates Original30 automatically. Separate development sampling before reusing it.
2. **Save contrasts from day one.** If SFT preserves meaning but still often copies or stays flagged, try direct preference optimization (DPO) from the SFT checkpoint using same-draft contrasts. Aim for at least 30 independent verified pairs as an initial feasibility check. Compare with continued SFT on the same families and similar update budget. Keep fact errors separate from style preferences. Do not reward a detector pass that changes a claim.
3. **Defer online reinforcement learning.** The current allowance cannot support repeated scored rollouts at scale. Revisit only if the verified offline comparisons justify it. Never silently substitute a surrogate score, unchecked targets, old forum pairs or a generic editing corpus.

The student gets a fixed instruction and the draft alone. No reports, examples or retries at inference. Check transfer across topics, registers and draft generators.

## Budget and final comparison

Keep incremental spend at **$0**. Use only confirmed included checks in the browser. Verify current credits before uploading. The initial balance before the first pilot was 195. After both pilots 104 remain. At three credits each, four raw checks plus twelve primary checks cost at most 48 estimated credits. Four matched control endpoints bring the total to 20 checks, about 60 credits. Recheck actual document costs. Preserve 90 credits for a future student evaluation and pause if the estimate exceeds the available pilot allowance. Further training data and the EcoHuman-1 checks need additional included capacity.

Lock the student and decoding settings before [Original30](../benchmarks/original30/README.md). Run the student and confirmed EcoHuman-1 once each on the identical 30 drafts. Use the same Pangram version and blind fidelity rubric. Report each component, joint successes, paired wins, losses and ties. An advantage on 30 drafts is a result for this set. The teacher's multi-attempt score is never the student's one-pass score.

## Follow-up after the first teacher pilot

The [paired replay](../benchmarks/replay4/README.md) uses Astra 6.3 xhigh for the requested reproduction. First recheck three previously successful documents unchanged. Then compare continuing versus fresh sessions on four new grounded drafts. Both receive real feedback. Historical documents stay separate from generation and training. The budget for this follow-up is 45 included credits out of 135, retaining the original 90-credit reserve.
- **Review, December 30, 2026. Proposal, not yet approved.** Before more training, run the rivals on the 40 drafts of the first test. Then train on meaning with passing examples only, and use reinforcement learning only if a free meaning judge proves itself. The preference training planned above is no longer recommended, because its bad examples were never scanned. [Details](../reports/review/README.md).
- **Goal confirmed, December 30, 2026.** The owner wants the frontier humanizer: a model that beats EcoHuman-1 and every other rival we can fairly run, on the same drafts and under our win rule. The owner approved racing the rivals first. The race sets the mark to beat and does not replace training. [Race rules](../benchmarks/race/README.md).
- **Race finished, December 30, 2026.** Wins on the 40 first-test drafts, with meaning judged by Astra: ours 4, humanizer 12B 4, EcoHuman-1 2, Smaug-Humanizer 1. Too close to rank. The mark for our next model is 18 of 40. A blind check by a reader other than Astra is needed before claiming a lead over any rival. [Results](../benchmarks/race/README.md).
- **Human signal checked, December 30, 2026.** EcoSlop-9B by [EcoGPT](https://ecogpt.com) agrees with our Pangram labels on hard drafts at an AUC of 0.751, just over the 0.75 bar. It may rank candidates. It may not be the only reward in reinforcement learning. [Results](../benchmarks/native/signal.md).
- **Round 1 finished, December 31, 2026.** One light pass on 155 new passing rewrites raised faithful rewrites from 5 to 18 of 60 held-out drafts, by Astra. The human signal did not improve: faithful and above the EcoSlop cut went from 4 to 5. Pangram then scanned the faithful rewrites: 3 wins of 60 for the old copy and 3 for the new one, so the round brought no gain in wins. The free [meaning judge](../benchmarks/native/meaning.md) failed its test, so reinforcement learning does not qualify as planned. [Results](../benchmarks/native/round1.md).
- **Second review, December 31, 2026. Approved.** Most of our human-sounding rewrites fail on one to three small slips, and Astra's tiny fixes made 59 of 60 faithful. The proposal trains the model to write, check and patch inside one request. That gives a one-pass model a hidden second look, still with one answer per draft and no outside feedback. Results are reported with and without it. The first check passed the same day: after the fixes, Pangram still calls 19 of 21 known-Human rewrites Human, and 26 of 38 near misses ([results](../benchmarks/native/repair.md)). The [final benchmark](../benchmarks/final/README.md) is designed before the model exists. [Details](../reports/review2/README.md).
- **First write, check, patch run, December 31, 2026. Missed two of its three rules, so nothing was scanned.** On 60 held-out drafts, 18 answers were faithful (24 needed) and 19 were above the EcoSlop cut (20 needed). The model copies the form of a check without really comparing the texts. The next version needs real reasoning in the check. [Result](../benchmarks/native/patch.md#result).
- **Real checking test, December 31, 2026. All four rules met.** Our best copy wrote and the untouched Inkling checked with its own reasoning, on the same 60 held-out drafts. Faithful rewrites went from 5 to 39, and those also above the EcoSlop cut from 4 to 13. It broke none of the good ones. This uses two requests and two models, so it is a source of training examples and not an entry. The next model should learn both steps in one request. Human sound is now the limit. [Result](../benchmarks/native/check.md#result).
