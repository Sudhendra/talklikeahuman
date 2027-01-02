# What to train for a step change

December 29, 2026 · [Diagnosis script](../../scripts/hip_gap.py) · [Hit rate](../../benchmarks/hip/rate.md) · [Active protocol](../../docs/original-idea.md)

**Status: proposal.** Nothing here has been trained or scanned. It needs the owner's approval before the protocol changes.

## Answer

Stage 1 trained the wrong task. It learned to undo a machine paraphrase of something a human had already written. We ask it to turn something a machine *thought up* into something a human would write. More steps on the same pairs will not close that gap.

Three changes, in order of expected value:

1. **Data.** Train on drafts an AI wrote from a list of facts, paired with the human original those facts came from.
2. **Objective.** Reward "cannot be told apart from human writing on the same content", using a judge that is retrained against our own model. Count the reward only when the meaning is exact.
3. **Meaning.** Remove pairs that teach the model to invent, and train the checker on one-word meaning changes.

## What the evidence says

| Finding | Number | What it implies |
|---|---:|---|
| Wins by topic, both checkpoints | 7 of 32 on two drafts, 0 of 32 on the other two | Picking the best of many samples cannot rescue a topic with no wins |
| Scoring human vs keeping meaning, on the two good drafts | 7 of 19 human samples faithful, 6 of 13 others | No sign of a trade-off. Fix both and the rates should roughly multiply |
| Halfway to final checkpoint | Faithful 2 to 14 of 32. 100% human 11 to 9 | More of this training buys meaning, not human wording |
| Our held-out rewrites vs their human originals, local detector | AUC 0.52. The machine paraphrases they started from: 0.96 | On the task it was trained for, the model may already be close to human |
| Training pairs addressed to a reader | 2% | It has barely seen advice, notices or instructions |
| Pairs with one paragraph | 99.9% | Paragraph loss was taught |
| Pairs whose sentence count barely changes | 75% | It learned to rewrite sentence by sentence |
| Pairs whose human side has a quantifier the input lacks | 46%, or 27% for words like "most" and "all" | "Many" becoming "most" was taught too |

The first and fourth rows together are the core argument. The model does well when the content came from a person and unevenly when it came from Astra.

**How sure this is.** The 0.52 comes from 24 pairs and a weak detector that did not predict Pangram on our 64 scans (AUC 0.55). The quantifier count is a word match, so it includes harmless rewording. All four pilot drafts are far from the training topics, yet two did well, so topic coverage alone does not explain the split. Gate 0 below tests the main claim directly.

## The objective

We want the model's writing to follow the same distribution as human writing about the same content:

> minimize KL( model(y given draft) ‖ human(y given the draft's content) ), subject to y and the draft making exactly the same claims

A judge trained to separate human text from *our model's* text estimates exactly that ratio. Its score is the reward. When it can no longer tell them apart, the reward goes flat. That is why this differs from chasing a fixed detector, which pays the model to find that detector's blind spots.

For each draft, sample eight rewrites and score each one:

| | Judge says human | Judge says AI |
|---|---|---|
| **Same meaning** | Push up | Push down gently |
| **Meaning changed** | Leave out | Push down |

- **"Leave out" matters.** [Palmer](https://github.com/kbdevs/research/tree/HEAD/papers/humanizer-detection-coevolution) reports a 24-point gain in detector pass rate from never punishing a rewrite that sounded human.
- **Meaning is a gate, not a bonus.** [StealthRL](https://arxiv.org/abs/2602.08934) added a small similarity bonus. Judged similarity fell to 2.64 of 5, against 4.06 for a plain paraphrase. (Corrected January 2, 2027: we had quoted an entailment score that is not in the paper.)
- **Anchor to people.** Mix human-target training batches into every update. The Fireworks docs describe no penalty for drifting from a reference model, and this does the same job.
- **Keep temperature at 1.0.** At 0.45 our own samples were easier to detect.

### The judge is the real asset

Pangram says its own detector is an open language model adapted with LoRA. We can build the same kind of thing. Fireworks lists GLM 5.3 Flash as free alongside Inkling, with one free run per model, so Inkling can be the writer and GLM the judge. It does two jobs: human or ours, and same meaning or not. It is refreshed as the writer improves, and older samples stay in its training set so the writer cannot cycle back to old tricks.

**No reinforcement learning until the judge earns it:** AUC of at least 0.75 at predicting Pangram passes on topics it has not seen. Our current local detector scores 0.55 and would fail.

## The data

About 12,000 human documents, each with two AI drafts. The size is an estimate, not a measured requirement.

1. **Collect** human writing from before late 2022, 80 to 800 words, with paragraphs kept. Weight it toward opinion, advice, how-to, notices, email, reviews, personal essays and explainers. Cap news, Wikipedia and abstracts at 15%.
2. **Extract** every claim as a plain list, including who says it, how strongly, and exact quantities.
3. **Draft** from that list alone. The drafting model never sees the original. Use several model families and varied instructions, so inputs carry real AI structure as well as AI wording.
4. **Check both ways.** Everything in the draft must be in the original and the reverse. Repair the draft, never the human side. Drop what cannot be repaired.
5. **Train** draft in, human original out. Add about 10% human text that should come back unchanged, so the model learns to leave good writing alone.
6. **Make meaning traps.** Change one word in a faithful rewrite: many to most, can to will, weeks to hours. These train the judge and cost nothing.

### Who writes the AI drafts

The owner suggested mixing Astra, Claude and Neon. A mix is better than one family, because each has its own habits and a single source would teach the model to fix only those. Proposed shares, to be adjusted after a 200-document pilot:

| Drafting model | Share | Why |
|---|---:|---|
| Gemini 4 Neon | 30% | Most reliable in our earlier drafting test |
| GPT-6.3 Astra | 30% | A main target for the rewriter |
| GLM 5.3 Flash | 20% | Open weights, MIT license |
| Inkling 2 Small | 10% | Open weights, Apache 2.0 |
| A small local model | 10% | Rougher writing. Our Llama 3.2 3B drafts often broke facts, so expect heavy filtering |
| Claude | 0%, test only | Kept as a drafting model the rewriter has never seen |

- **Why Claude is test only.** [Anthropic's usage policy](https://www.anthropic.com/legal/aup) bars training an AI model on Claude outputs without its authorization, and does not limit that to competing models. As an unseen source it also gives a fair test of whether the rewriter generalizes.
- **Astra and Neon have a narrower limit.** [OpenAI](https://openai.com/policies/row-terms-of-use/) and [Google](https://ai.google.dev/gemini-api/terms) bar using outputs to develop *competing* models. Neither defines competing in the pages read. The owner should decide before release, and the open-weight models can take over their share if needed.
- **Vary the request as much as the model.** Short casual asks, detailed briefs and "make this more professional" each leave different marks. Each human document gets drafts from two different families.

**A second bet, tested separately:** have the model list the claims before writing. That breaks the sentence-by-sentence habit and gives it something to check against. The list is stripped, so there is still one output per draft.

## Gates

| Gate | Test | Continue if |
|---|---|---|
| **0. Is the diagnosis right?** | Upload the 24 held-out rewrites we already have, about 48 credits. The owner also rewrites the orchestra column by hand, keeping its meaning, and scans it | Held-out rewrites pass at 70% or more. Below 40%, the accent is in the model and the judge comes first. In between, build both |
| **1. New data** | One output each on 40 fresh drafts, ten genres, two drafting models | At least 45% pass both checks and no more than two genres score zero |
| **2. New objective** | Judge validated first, then reinforcement learning in short rounds, with a Pangram check on fresh drafts after each | Both checks rise together. Stop if Pangram and the judge disagree |
| **3. Freeze** | Original30 once, against EcoHuman-1 | |

The hand rewrite is the cheapest important test. If a person's faithful version is also flagged, Pangram is reacting to the content, and no model can win that genre under our strict meaning rule.

**Target:** 80% passing both on fresh topics from one try, which needs about 90% on each. Today it is 19% on four familiar drafts. My judgment, not a measurement: roughly even odds of reaching 50% by January 7, and about one in five of reaching 80%.

## What I would not do

- **More epochs on the current pairs.** Human wording stopped improving at the halfway point.
- **Best-of-many or extra passes.** They hide the zero-win topics, and passes two and three kept meaning less often in stage 1.
- **Preference training on our 64 samples.** Four drafts would teach those drafts. Palmer's stacked preference rounds also degraded facts.
- **Use Pangram as the training reward.** It gives almost no gradient, and its terms are a problem.

## Constraints to settle

- **Pangram's terms.** [Section 10](https://www.pangram.com/terms-of-service) bars using the service through any tool or agent other than Pangram's own software. Reading reports with a script, as was done for the hit-rate check, likely breaches that. From here, uploads and reading should be manual or go through the API. The [Individual plan](https://www.pangram.com/pricing) lists $10 of API credit a month outside the trial, at $0.05 per 100 words. That is roughly 65 to 75 rewrites.
- **Time.** Free training steps take about three minutes each. One pass over 24,000 pairs is about 375 steps, or 18 to 21 hours. Free sampling speed at this scale is unmeasured and could be the bottleneck.
- **Unverified.** That GLM's free run works alongside Inkling's, that both can be sampled in bulk for drafting, and the licences of the human sources.
- **Inkling itself.** Palmer's smaller mixture-of-experts models stalled near 60% on facts, against 87.5% for a large dense one. If meaning plateaus after the data is clean, the model is the limit.

## Other work

[HIP](https://arxiv.org/abs/2605.19516) is the source of our current pairs and trains only on paraphrases of human text. [DEPO](https://arxiv.org/abs/2606.00392) treats meaning as a constraint on the batch average, which still lets single outputs fail. All results quoted from these papers are the authors' own.
