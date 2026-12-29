# The Astra experiment

**Primary question.** Can Astra repeatedly turn a fresh AI draft into a faithful rewrite that Pangram rates 100% Human Written when it sees examples of the owner's own articles and the real Pangram reports from successive attempts? Can we teach Inkling that behavior from the original draft alone, in one pass, and beat EcoHuman-1 on the same passages?

**Status.** This is the active plan. The original observation is anecdotal. The [0/30 baseline](../reports/original30/README.md) trained Inkling to recover forum answers from AI edits. It never tested this loop. The next action is the teacher pilot. The earlier [implementation plan](implementation-plan.md), [diagnosis](../reports/original30/diagnosis.md) and forum-based feedback packet are historical context.

## First test the observation

The following numbers are proposed pilot settings. Freeze the inputs, prompts, excerpt selections, budget and grading rules before seeing results.

1. **Prepare four new development drafts.** Use four different briefs and at least two generators. Aim for 220–260 words from a brief alone. Exclude the owner's articles and all existing test families. Scan the raw drafts in the Pangram browser. Retain every ID, even if already Human or Mixed. Report initially 100% AI drafts separately. An already human draft cannot earn a conversion.
2. **Reproduce the original setup.** Use a fresh Astra context per draft. Provide the raw draft and a small fixed selection of authorized excerpts from earlier articles by the owner, preferably three from different pieces. Match register and rotate excerpts across drafts. Use them as style examples only. Preserve the draft's speaker and claims. Keep the raw scan hidden for this first rewrite. If excerpts are unavailable, pause this step and identify what is missing.
3. **Iterate against real feedback.** Check the first rewrite in the Pangram web UI. For each of up to two further revisions give Astra the original draft, the same excerpts, its previous attempt and that attempt's actual report, including any displayed spans. Keep the prompt and model settings fixed. Save each attempt before checking it. Reuse a scan for identical text. Stop at the first 100% Human Written report or after three rewrites. No off-record retries. Any change in meaning relative to the raw draft makes that candidate a miss. Record pre-existing source errors separately.
4. **Check meaning independently.** Freeze the source claims before revision. Randomize the candidates and hide authorship, round, condition and score from the reviewer. Check for omissions, additions, changed actors, conditions, numbers, dates, quotations, uncertainty and negation. Equivalent wording is fine. Examine apparent borrowing from the articles and reject imported anecdotes or distinctive copied passages. Resolve disputed cases separately before accepting a target. Record readability separately.
5. **Count the full result.** Report each draft's initial label, first-pass success, first joint success by round, failures and total checks. Report conversions among initially flagged drafts and wins over the first pass. A failed generation counts as a miss. A missing report is unresolved. Never infer a passing score.

### Teacher prompts to freeze

First pass

> Rewrite the draft as a complete piece for its original audience. Use the included articles as examples of how the author writes. Keep the draft's speaker, facts, stance, uncertainty, conditions and quotes intact. Do not import details or phrases from the examples. Return only the rewrite.

Feedback pass

> Here are the original draft, the same writing examples, your last rewrite and its Pangram report. Revise your last attempt using the report, aiming for 100% Human Written while preserving every claim in the original draft. If these goals conflict, keep the meaning intact. Return only the rewrite.

Supply the texts in clearly labeled sections. For the control without feedback ask for a fresh self-review instead of providing a report. For the control without examples remove all references to the articles.

### Keep the comparison small

Run the full method first. If it works, use the same four drafts to check the two most likely explanations. Keep the controls in separate contexts, out of training, with the same settings and revision prompts wherever possible.

| Condition | Writing samples | Pangram feedback | Measurement |
|---|---|---|---|
| Primary | Yes | After each failed attempt | Up to three checked rewrites |
| Extra writing time alone | Yes | Hidden | Start from the same first rewrite, self-revise to the primary stopping round and scan that endpoint |
| No author context | No | After each failed attempt | Up to three checked rewrites under the primary stopping rule |

If the primary passes on its first rewrite, its matched self-revision endpoint is identical. Count it as a first-pass success without crediting feedback. Compare matched endpoints for the extra-time control. Its unscanned intermediate drafts have unknown labels. A tie gives no evidence of added value from that component on these drafts.

**Proposed decision rule.** Three or four faithful conversions out of the four original attempts justify a larger independent replication. Two are inconclusive. Zero or one means inspect the failures before scaling. If few drafts were flagged initially, the conversion test is inconclusive. Four cases cannot establish causality or refute the idea. Separate evidence for the full procedure, the added value of feedback, and the ability to distill it. A successful first pass alone cannot establish the feedback hypothesis.

## Train on the demonstrated behavior

After replication, freeze the teacher procedure and collect fresh **training-only** families. Keep the pilot, training, development and final test families disjoint, including every revision. Use the approved teacher and real browser checks. Keep private article excerpts, text, scores, prompts and attempt histories outside Git. Do not submit the articles themselves to Pangram. Log model, report version, word count, credits, content hashes, blinded verdicts and stopping reason.

| Record | What belongs in it |
|---|---|
| Student input | Fixed rewrite instruction and the original AI draft |
| Supervised target | First faithful, leak-free Astra rewrite that scored 100% Human Written on an initially flagged draft |
| Preferred contrast | Same passing rewrite versus an earlier faithful, flagged attempt on the identical draft |
| Fidelity contrast | Faithful success versus a changed-meaning attempt on that draft, separately labeled even if both passed Pangram |
| No qualifying success | Keep in the denominator and failure log. No positive training row |

Keep first-pass successes distinguishable from wins earned after feedback. Report their counts separately. If possible compare matched students trained on first-pass targets versus feedback-guided targets for the same sources. A comparison of unpaired easy and hard drafts would be confounded.

1. **Start with supervised fine-tuning (SFT).** Apply loss to the answer only. Use one verified target per family. Save a starting snapshot and generate from it and the tuned checkpoint on fresh development inputs. Measure faithful conversions, copy rate and article leakage. Ensure there are successful feedback-driven examples before calling the result a distillation of iteration. The v1 runner currently evaluates Original30 automatically. Separate development sampling before reusing it.
2. **Save contrasts from day one.** If SFT preserves meaning but still often copies or stays flagged, try direct preference optimization (DPO) from the SFT checkpoint using same-draft contrasts. Aim for at least 30 independent verified pairs as an initial feasibility check. Compare with continued SFT on the same families and similar update budget. Keep fact errors separate from style preferences. Do not reward a detector pass that changes a claim.
3. **Defer online reinforcement learning.** The current allowance cannot support repeated scored rollouts at scale. Revisit only if the verified offline comparisons justify it. Never silently substitute a surrogate score, unchecked targets, old forum pairs or a generic editing corpus.

The general student receives no author examples, prior drafts beyond the input, reports or retries at inference. Check performance across unseen topics, registers and draft generators. With one author's examples, describe the training provenance honestly and check for repeated signature phrases before making a generality claim.

## Budget and final comparison

Keep incremental spend at **$0**. Use only confirmed included checks in the browser. Verify current credits before uploading. The last observed balance was 195. At three credits each, four raw checks plus twelve primary checks cost at most 48 estimated credits. Up to four matched endpoints and twelve no-author rewrites bring the total to 32 checks, about 96 credits. Recheck actual document costs. Preserve 90 credits for a future student evaluation and pause if the estimate exceeds the available pilot allowance. Further training data and the EcoHuman-1 checks need additional included capacity.

Lock the student and decoding settings before [Original30](../benchmarks/original30/README.md). Run the student and confirmed EcoHuman-1 once each on the identical 30 drafts. Use the same Pangram version and blind fidelity rubric. Report each component, joint successes, paired wins, losses and ties. An advantage on 30 drafts is a result for this set. The teacher's multi-attempt score is never the student's one-pass score.

## Why these choices

Gemini Neon High through agy recommended preserving the full method as the primary arm and varying feedback and author context separately. Claude Opus 5.5 through Claude Code recommended retaining same-draft attempts and checking claims independently. We chose four cases with controls over ten uncontrolled cases, included the cost of raw draft scans, and excluded the proposed unverified bulk targets. [Palmer's training report](https://github.com/kbdevs/research/blob/main/papers/humanizer-detection-coevolution/Palmer-2026-Adversarial-Style-Transfer-and-AI-Text-Detection.tex) describes both preference-training failures and a more expensive multi-stage approach. Our immediate question is whether the original teacher loop supplies reliable examples at all.
