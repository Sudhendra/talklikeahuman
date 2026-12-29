# Talk Like a Human implementation plan

> Historical v1 work. The [active protocol](original-idea.md) supersedes the proposed next steps here.

December 28, 2026 · Proposed work · [Budget and calculator](budget.md)

## Decision and research question

Build a general English rewriter. At inference it gets a draft and one fixed instruction. No author samples, retrieval, detector feedback, best-of-N selection or repair pass. The first experiment asks whether reversing preference labels when a source fact changes improves **source fidelity at comparable naturalness** on a fixed sparse MoE.

[Palmer's study](https://github.com/kbdevs/research/blob/main/papers/humanizer-detection-coevolution/Palmer-2026-Adversarial-Style-Transfer-and-AI-Text-Detection.tex) reports 57.3–60.4% factual pass rates for specific 3B/12B-active MoE checkpoints under high detector pass rates and 87.5% for one 122.6B dense checkpoint. It already tests fact-contrastive training. Our distinguishing intervention is a balanced, source-dependent label reversal with the same two candidate completions. Its incremental effect is measurable even if no leaderboard score improves.

Start with [Inkling 2 Small](https://thinkingmachines.ai/news/inkling-2-small/) (17B active, 594B total). Replicate a successful comparison on [GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) (18B active, 320B total) if time permits. Both exceed 12B active. A stronger outcome here would motivate repeating the recipe on a 3B–12B-active model with the original suite. Avoid claims about a universal ceiling, cost or speed from active parameters alone.

## Delivery order

Dates are targets in local time, assuming work starts December 28 and the [Fireworks promotion](https://fireworks.ai/blog/train-inkling-2-small-and-glm-5.3-flash-for-free) remains available. Reserve January 7 for contingencies. Finish all eligible sampling before the offer closes. Analysis can run later.

| Order | Target | Deliverable | Completion test |
|---|---|---|---|
| 1 | Dec 28–29 | Offline harness, fixtures, split registry, spend controls | Replay twice with identical metrics and zero provider calls |
| 2 | Dec 29–30 | Freeze evaluation manifests, generate 25-source pilot | Audit every pilot family and resolve every split collision |
| 3 | Dec 30–31 | Grow to 500 attempted sources, port Fireworks, smoke test | One update, nonzero validation tokens, save/reload, sample and close |
| 4 | Jan 1–2 | Inkling baseline and SFT | Paired development report, valid frozen reference log probabilities |
| 5 | Jan 3–4 | Ordinary vs reversed-pair DPO | Same initialization, examples budget, optimizer steps and scoring |
| 6 | Jan 5–6 | Lock checkpoints, collect test predictions and archive | All attempted IDs accounted for, session costs reconciled |
| 7 | After sampling | Blind review, uncertainty, reproducibility release | Regenerate tables offline from frozen artifacts |

**If time slips**, drop GSPO, GLM replication and data expansion in that order. Preserve the ordinary preference control. If DPO cannot be verified, report the SFT pilot separately and defer the causal claim.

## 1. Evaluation harness first

### 1.1 Package and interfaces

Create a Python 3.11+ package with a `tlah` CLI, separate extras for data, local inference, training and tests. Keep importing the offline scorer independent of the Fireworks SDK. Borrow the task manifests, per-sample logging and checkpoint comparison pattern of [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness). Use custom document-level scoring because a rewrite can have many valid outputs.

| Proposed path under `src/talklikeahuman/` | Responsibility |
|---|---|
| `schema.py`, `config.py`, `cli.py` | Versioned records, validated configs, seed, offline default, explicit run IDs |
| `eval/suites.py`, `eval/run.py` | Frozen manifests, deterministic ordering, generation and restart |
| `eval/checks.py`, `eval/audit.py` | Structural flags, claim evidence and manual adjudication |
| `eval/blind.py`, `eval/report.py` | Randomized review packets, paired resampling, tables and failure examples |
| `data/sources.py`, `data/split.py`, `data/pairs.py` | Provenance, overlap checks, candidate creation and export |
| `providers/local.py`, `providers/fireworks.py`, `providers/budget.py` | Replay, local generation, session lifecycle, usage ledger |
| `train/codec.py`, `train/sft.py`, `train/dpo.py` | Tokenization, reference cache, optimization and checkpoints |

**Data contracts.** Store one JSON object per line. Every record carries a schema version. Separate private text from publishable metadata.

| Record | Required fields beyond version |
|---|---|
| Source | `source_id, family_id, origin, revision, license, allowed_uses, domain, generator, text, text_hash, split` |
| Evaluation item | `item_id, family_id, suite, draft, word_count, prompt_version, checks, reference_id` (reference nullable and withheld from model) |
| Prediction | `run_id, item_id, checkpoint, config_hash, seed, text, status, finish_reason, tokens_in, tokens_out, latency_ms, cost_usd` |
| Audit | `run_id, item_id, rule_flags, claims, evidence_spans, verdict, reviewer, rubric_version` |
| Preference | `pair_id, family_id, prompt, chosen, rejected, axis, edit_span, twin_id, origin, review_status` |

Write `runs/<id>/{manifest.json,predictions.jsonl,audits.jsonl,usage.jsonl,report.md}`. Manifest pins git revision, data hashes, model and tokenizer revisions, exact prompt, sampling parameters, scorer versions and seeds. Cache key includes input digest, prompt, checkpoint ID and decoding config. On resume, reuse completed rows only when keys match. Keep original predictions immutable when changing scorers. Ignore raw data, credentials, model states, traces and run outputs in git.

### 1.2 Freeze evaluation data before generating training rows

| Split or suite | First release | Use |
|---|---:|---|
| Handwritten fixtures | 24 documents with paired clean and defective rewrites | Unit tests, including copy, malformed output, reordered clauses, currencies, Unicode, negation and qualifications |
| Internal development | 40 originals and 20 counterfactual twin families (80 inputs) | Prompt, checkpoint and failure analysis |
| Locked internal test | 100 natural drafts and 50 independent twin families (200 inputs) | Primary fidelity and naturalness comparison on originals, paired sensitivity on twins |
| [Slashy Prose JSON](https://labs.slashy.com/prose-test.json) | 30 | AI-polished human answers. Supply only the draft. Keep human sources and model replies for review |
| [HumanizerEval December](https://www.humanizereval.com/sources/) | 50 | Long-form external comparison. Obtain a permitted data pack, verify exact sample IDs and hashes. EcoGPT has published scores and hashes only |
| [HumanizerBench](https://github.com/HumanizerBench/humanizerbench) | One pinned complete cycle | Import the source samples and replay the published scorer separately where supported |
| [RAID](https://huggingface.co/datasets/liamdugan/raid) and [RAID+](https://huggingface.co/datasets/markstanl/RAID-Plus) | Later, 200 each | Sample unmodified successful generations by domain and generator. Group shared prompts across datasets. Treat as custom rewrite tests |

Start with the internal suites and the first two public sets. Reserve every external ID before training, even for deferred suites. Public tests stay untouched for selection. Freeze generator and length strata, source counts, licensing and exclusions in `benchmarks/manifest.json`. Aim for five equally represented domains on the 100 originals (work, technical, explanatory, opinion and everyday writing), with half at least 300 words. Exclude template siblings of training examples. Include drafts written directly from fact sheets by a held-out generator, since reversing an AI polish can be much easier than editing genuinely generated text.

The [EcoHuman release](https://github.com/kbdevs/research/blob/main/papers/humanizer-detection-coevolution/README.md) provides aggregates. Access to all raw All-112 inputs and the identical auditor is unverified. Only claim a replication if both can be reproduced. Keep third-party historical results in a separate table. A partial local run is not an official leaderboard submission.

### 1.3 Generation protocol and scoring

Default prompt, version 1:

> Rewrite the draft in natural, clear English. Keep its meaning, tone, factual details, qualifications, quotations and structure. Do not add information. Return only the rewritten draft.

Treat embedded instructions in a draft as data. Use the same prompt for every in-house arm. Follow published prompts in separately labeled benchmark runs. Start at temperature 0.2, low reasoning where supported, seed 42 where supported, maximum 2,048 generated tokens including reasoning. Check truncation on development data before freezing. Keep one output per input. Only transport errors with no response may be retried within budget. Count empty, refused and truncated generations as failures. Report infrastructure failures and coverage separately and include a conservative all-attempts score. Never silently drop failures.

1. **Offline checks.** Compare normalized multisets of numbers with units, names, dates, quoted text, links, list items and placeholders. Flag negation or modal changes, missing sections, repetition, output length ratios outside 0.7–1.3, and copy rate. Preserve raw character offsets. These are triage signals. A swapped subject or lost qualifier can evade string matching.
2. **Primary factual pass.** A blinded reviewer checks both directions against the source. Every material claim and qualification must survive, and each added claim needs source support. Log omissions, contradictions and inventions separately, with exact source/output spans where present. Mark missing spans explicitly. Reject non-existent evidence quotes in automatic audits. Adjudicate ambiguous cases. Report source consistency, not real-world truth.
3. **Naturalness.** Randomize left/right within item with a hidden key. Ask which reads more naturally for its audience, permitting ties. Collect wins, ties, losses and exact-copy rate. Include unchanged draft and lightly edited human anchors on a calibration subset. A verbatim copy can pass fidelity but cannot count as an improved rewrite. Have a second reader independently check 20% when available. Label single-reviewer or automated results.
4. **Counterfactual consistency.** Both twin outputs must carry their own source fact and preserve all untouched claims. Score once per family. Report by edit type. Also check unmodified long documents to detect overfitting to synthetic substitutions.
5. **External checks.** Keep detector scores out of prompts, filtering, training, rewards and checkpoint selection. If funded, score a predeclared paired slice through authorized APIs once after freezing outputs. Record detector version, date, eligibility and thresholds. Include unchanged drafts and compare changes on the same items. No authorship inference from detector scores alone.

**Acceptance tests.** A fake adapter simulates an empty reply, timeout, stale cache, truncated text and malformed audit. Same-seed replay regenerates the same blind assignment and scores. A changed prompt invalidates cache. An injected overlap stops export. An attempted paid API call at $0 fails before network access. A clean paraphrase with equivalent units is reviewable. A rewrite changing “may” to “will” fails human factual review even when every number matches.

## 2. Generate and audit the dataset

### 2.1 Source registry and split firewall

1. Start with 25 rights-cleared source families, five per domain. Use original or explicitly licensed modern prose, approved human revisions, and original fact sheets with reviewed reference rewrites. [IteraTeR human document revisions](https://huggingface.co/datasets/wanyu/IteraTeR_human_doc) are a candidate for clarity and fluency edits after checking rights per source. Exclude factual updates. Record training and redistribution rights separately. Keep private correspondence out of the corpus.
2. Assign a stable family ID before chunking. Union documents sharing a source document, revision chain, prompt instance, fact sheet, original passage or counterfactual parent. Group families by author for splitting when known. Reserve test, then development, then training. Hold out at least one generator or mark generalization untested.
3. Screen normalized exact hashes and near-duplicates against all reserved texts, including evaluation replies. Start with word five-gram Jaccard ≥0.8 and containment ≥0.9 for excerpts. Review borderline matches and repetitive boilerplate. Re-run after generation. Quarantine the whole conflicting family. Publish split counts and a collision log. Store all rejected attempts for yield accounting.
4. Expand to 500 attempted training families only after pilot review. Keep SFT and preference source families disjoint for the controlled comparison. Target roughly 60% SFT and 40% preference families, stratified by length and domain. Cap any one source collection at 40% where feasible. Do not duplicate rows to meet a quota.

### 2.2 Candidate construction

- **SFT.** From a reviewed human passage, generate two deliberately stiff but accurate drafts using local generators or distinct prompt variants. Preserve source structure and claims. For each draft, verify that the target contains nothing absent from that draft. Keep at most one diverse, verified pair per source for the first run. Mix in genuinely AI-originated drafts with human-edited targets to reduce reverse-polishing artifacts. Log their proportion.
- **Style preferences.** Compare two accurate rewrites of the same draft. Have a reviewer choose the clearer, more natural one while preserving register. Match length within 15% when possible. Store ties separately. A model output can win. Never use a provenance label as the preference.
- **Factual preferences.** Start with a natural, faithful rewrite. Make one plausible error while preserving fluency. Cover quantities, dates, units, entity roles, negation, attribution, modality and causality. Generate a second source in which the alternative is true. Propagate dependent mentions, check chronology and arithmetic, or discard ambiguous edits. Vary position and direction. Reserve unseen transformations for testing.
- **Quality gate.** Manually inspect all 25 pilot families and at least 50 stratified families after expansion. Check both candidates for unintended changes, unsupported facts, dubious provenance and obvious generator markers. Require at least 90% correct labels on reviewed families and zero unresolved overlap before export. Quarantine errors, revise the generator and re-audit a fresh sample if needed. At <50% yield fix the pipeline before buying more generation.

Example with the exact same alternatives for both inputs:

| Source | Chosen | Rejected |
|---|---|---|
| Approval may arrive in June. | They might get approval in June. | They will get approval in June. |
| Approval will arrive in June. | They will get approval in June. | They might get approval in June. |

**Pilot sizing.** At 50% acceptance across 500 training families, allocate 150 to SFT and 100 to preference data. For 50 factual families produce two rows per arm. For 50 style families collect two independently reviewed comparisons per family. That yields 200 pairs per arm before any further quality exclusions, or about 25 updates at eight pairs per batch. Additional candidates come from local generation or human edits. Reduce the target if the labels are too noisy.

**Matched control design.** For each factual family construct two verified paraphrases of the original input, plus a counterfactual version of paraphrase two. The control sees both paraphrases with the same correct fact. The treatment sees paraphrase one and the counterfactual second, reversing the labels for the second row. Randomly swap which fact is original across families. Reuse the identical candidate strings and identical style rows across arms. This tests the effect of within-family reversal plus changed source content. Add a later unpaired counterfactual control if separating these effects matters.

Export `train.sft.jsonl` with `messages` ending in an assistant target, plus `control.dpo.jsonl` and `reversal.dpo.jsonl` with prompt messages and two assistant completions. Keep provenance in a keyed sidecar, invisible to the model. Validate exactly two orientations per treatment family, no prompt leakage, distinct candidates, valid template prefixes and matching prompt hashes within each preference pair. Publish actual accepted counts, token totals and rejection reasons.

## 3. Reuse infer-climb's Fireworks setup

Port the smallest reusable units from [infer-climb revision b1f69fe](https://github.com/Sudhendra/infer-climb/tree/b1f69fe6bb4076e0a3e5e8156f8ff1a2e9597105). Keep Apache-2.0 notices and a record of modifications. Avoid a runtime dependency on a sibling checkout. Use its installed `fireworks-ai[training]==1.2.44` as the initial compatibility target. Declare Jinja2, NumPy, tokenizers, huggingface_hub and HTTP dependencies explicitly in this project's training extra. Lock tested versions. Do not copy environment files, sessions or adapters.

| Existing module in `src/infer_climb/` | Reuse | Adapt or remove |
|---|---|---|
| `train/fireworks_smoke.py` | Model-family detection, tokenizer resolution, template compilation, EOS/stop discovery, client setup | Replace kernel examples with short prose. Check final-only assistant messages on both templates. Remove automatic promotion |
| `train/sampler_client.py` | Tokenization, decoding, stop stripping, reasoning/content split, token counts and latency | Inject the active service and checkpoint path. Persist only final text and usage. Bound retries. Avoid creating a detached paid sampler |
| `train/fireworks_sft.py` | `encode_sft_record`, token batching, cosine LR, clipping, state and sampler snapshots | Replace default paths and model IDs. Count skipped rows and reject missing metrics. Evaluate active snapshots before close |
| `data/contamination.py` | Fail-closed audit and blocklist pattern | Replace code identifiers with family IDs, prompt lineage and prose overlap checks |
| `train/fireworks_rl.py` | Later only, group advantages, zero-variance skip, token/logprob alignment and replay | Exclude Modal, GPU kernel verification, multi-turn state, SMI deployments and reward constants |
| `tests/test_data_and_train.py`, `tests/test_rl.py` | Template prefix, reasoning split, batching, LR, alignment and group tests | Add prose templates, Unicode, evidence checks, free-session teardown and budget failure tests |

**Known pitfalls from the checkout.** Both historical v1 SFT logs show zero validation response tokens at every evaluation. Treat missing metrics as unavailable. Compute token-weighted NLL from verified SDK loss totals or masked target log probabilities and cross-check against a hand-calculated tiny batch. Require finite loss and positive response counts before selecting a checkpoint. The old trainer's promotion logic picks the latest promotable artifact. Disable promotion by default and resolve exact selected checkpoint IDs for any later export.

**Free smoke test before scale.** Use `FIREWORKS_API_KEY` only from the environment, `FiretitanServiceClient` at `https://api.fireworks.ai/training/v1/serverless`, `accounts/fireworks/models/inkling-2-small` or `accounts/fireworks/models/glm-5p3-flash`, and explicit `training_tier="free"`. Apply the [cost controls](budget.md). Test eight examples, check prompt masking including EOS, run one update, save trainer state and sampler separately, reload, compare validation logits within tolerance, sample two examples and close. Confirm that no standalone sampler or deployment was created. Missing eligibility stops live work while offline work continues.

## 4. Controlled training runs

| Arm | Initialization | Starting configuration |
|---|---|---|
| A | Unchanged draft | Copy control for factual ceiling and editing rate |
| B | Untuned model | Fixed prompt, verified eligible step-zero snapshot if available |
| C | SFT from base | LoRA rank/alpha 32/32, attention + MLP, frozen output head, one epoch, 16 rows or 32k tokens per batch, 8,192 sequence cap, LR 1e-4 to 1e-5, 5% warmup with minimum one step, weight decay 0.01, clip 1.0 |
| D | Same C weights | Ordinary DPO on shared style rows and factual control, one epoch, 8 pairs or 32k tokens, LR 1e-5, beta 0.1 |
| E | Same C weights | Same optimizer, budget and style rows as D. Swap only the specified factual pairs |

Start with equal counts of style and fact rows, downsampling the larger pool by family. Keep both completions of each pair and both orientations of each twin family in the same batch. Use the same family order, seed, initialization, step count and schedule for D/E. Pack both arms against the larger token cost per corresponding pair. Report actual tokens and rebalance before training if totals differ by >5%. If a pilot produces fewer than ten optimizer steps, reduce microbatch size or report it as a smoke test. Never split a long row silently.

**DPO implementation is new.** Before updating C, cache frozen reference sums of assistant-token log probabilities for all candidates on both datasets using the trainer's forward pass. Key by checkpoint, tokenizer, template, input IDs and mask. This avoids requiring a concurrent second free trainer. Verify via a two-pair test that the SDK's custom log-probability loss works on the free endpoint. For each candidate compute `r = log p_policy(y|x) − log p_C(y|x)`. Minimize the batch mean of `softplus(−beta × (r_chosen − r_rejected))`. Exclude prompt tokens and include EOS consistently. Expect loss near ln(2) on initialization. Check gradient sign, label reversal, finite values, and a held-out reference hash unchanged after one step. Do not substitute an embedding contrastive endpoint for this objective.

Save C, cache reference scores, run D, then restore C with a fresh matching optimizer for E. Prove reset equivalence on a probe batch. Use sequential free sessions if reset is unsupported and state transfer passes the smoke test. If these checks fail, freeze C results and debug locally. No automatic switch to a paid trainer.

**Reporting.** Select checkpoints on development data only. Precommit to E versus D as the primary comparison. Report paired differences in document factual pass rate, blind naturalness (wins plus half ties), copying, length, truncation, cost and latency. Use 10,000 paired bootstrap resamples by independent source family, 95% intervals, and a per-domain and length breakdown. Do not count two directions as independent documents. Report missing verdicts and disagreements. Keep public results separate by suite, model version and date.

**Proposed decision rule.** Expand if development fidelity improves by ≥5 percentage points, blind naturalness for E versus D is at least 45% with ties split, and copy and truncation rates each rise by ≤2 points. These are engineering thresholds. For a research claim require a positive lower confidence bound on fidelity gain and a lower bound above 45% on naturalness preference. Otherwise report an inconclusive pilot and use observed discordance to size the next independent test. Do not tune against the locked test.

**Optional work.** Only after data and preference diagnostics, replicate D/E on GLM. Consider single-turn GSPO if blinded reviewers consistently prefer some sampled candidates and a separate reward agrees with them. Start with 4 prompts × 4 samples for 10 steps, LR 5e-6. Track zero-variance groups and prevent copies from earning a style improvement. Stop on rising inventions or copying. Keep the public tests and their detector results outside the reward.

## 5. First pull request and release checklist

The following are planned CLI acceptance commands. Only the [budget calculator](../scripts/estimate_cost.py) exists today.

```sh
python -m pytest -q
tlah eval run --suite fixtures --provider replay --budget-usd 0
tlah eval report --run fixtures --offline
tlah data audit --registry benchmarks/manifest.json
tlah data build --families 25 --provider local --seed 42 --budget-usd 0
tlah data validate --check-twins --check-overlap
```

- [ ] PR 1 ships offline fixtures, replay, typed manifests, evidence spans, blind packets, cost guard and deterministic report tests. CI runs without secrets or network.
- [ ] PR 2 freezes splits, adds licensed adapters, exports canonical paired records and audits the 25-family pilot. Review the yield before expansion.
- [ ] PR 3 ports and tests Fireworks codecs, smoke and SFT, including missing validation metrics and checkpoint identity.
- [ ] PR 4 implements reference caching, DPO parity tests, matched training manifests and paired reporting.
- [ ] Release pinned configs, data cards, allowed examples, derived scores, failure cases, confidence intervals and actual spend. Verify export rights and adapter download access before promising weights. Withhold private text, raw traces, restricted outputs and account identifiers.
