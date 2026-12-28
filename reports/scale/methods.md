# Long-passage pilot protocol

## Population and split

The local input is [jed-lee/mirm_style_datasets](https://huggingface.co/datasets/jed-lee/mirm_style_datasets/blob/85b9b32bfd2ecaa501c13e0942ae8a2b0c3f96fb/README.md), specifically the validation shard for Stack Exchange author identification. The upstream source is [HuggingFaceH4/stack-exchange-preferences](https://huggingface.co/datasets/HuggingFaceH4/stack-exchange-preferences). These are attributed posts. Some can contain quotations, errors, boilerplate or machine text. A publication date provides evidence about likely authorship without certifying it. A single Q&A collection limits generalization to articles, essays, conversations and email.

[Selection](../../scripts/select_scale.py) verifies the input SHA-256. It filters for prose, length, working attribution fields, a literal anchor that occurs once and several content exclusions. The seed is 448. Each community contributes ten reserved answers first, then 50 pilot answers. Length strata are 200–249, 250–299, 300–399 and 400–600 whitespace-delimited words. A stratum can borrow from the others when it runs out of unique authors. Each split is shuffled. Pilot indices divisible by five enter the audit, two per ten-item generation batch. The [split hashes](sources.sha256) lock the sequence and audit membership before generation.

No shared profile URL, normalized display name, question URL, answer URL or normalized source text is allowed among the 600 answers. A second check uses public network account IDs across communities. For texts in distinct families, reject exact normalized matches, word five-gram Jaccard overlap of 0.8 or higher, or at least 90% containment of the shorter five-gram set. Check against the other families, development drafts, the 25 earlier references and pinned Slashy Prose drafts, originals and reserved replies. Repeat with both sets of generated drafts. The holdout remains local and excluded from generation, reviewing and selection of winning prompts. Only public post IDs go to the [Stack Exchange metadata endpoint](https://api.stackexchange.com/docs/answers-by-ids).

## Rights and provenance

The frozen input preserves the credited author, profile, answer URL, question URL and dataset identifiers. The local enrichment records the current [answer metadata](https://api.stackexchange.com/docs/types/answer), timeline, post dates, account match and license where available. All 500 pilot answers had a current CC BY-SA label. Of those, 497 had a creation date before 2022-11-30 and 496 also had no subsequent edit recorded on or after that date. Account IDs were unique for the 597 resolved posts. IDs p189, h006 and h046 lacked verifiable network account IDs. One reserve post, h046, had no returned metadata. Exclude h046 from reuse unless resolved. Keep the original split frozen.

[Stack Exchange licensing](https://stackoverflow.com/help/licensing) depends on the revision. A live post can differ from the upstream snapshot. The different CC BY-SA versions, third-party quotations and provider terms all matter for downstream reuse. Keep this as a local evaluation corpus. Before any training or redistribution, check the actual revision and output permissions, include attribution, note modifications and meet applicable share-alike obligations. Full text, identifiers, reviewer notes, CLI prompts and logs stay in ignored directories.

## Two generation recipes

Each of 50 ten-source batches is processed once by each service under the existing signed-in plans. Each request includes only the editing instruction, literal anchor, passage and opaque ID. The CLI runs share a batch context. There is no account data in the prompt. The exact prompts use [draft_prompt](../../src/talklikeahuman/core.py) and the [batch wrapper](../../scripts/run_scale.py).

| Recipe | Model | Variant |
|---|---|---|
| Wordy assistant | GPT-6.3 Astra via Codex, medium effort | 1 |
| Light formal | Gemini 4 Neon High via agy | 2 |

Both the prompt and model change together. The experimental unit is the **recipe on a matched passage**. The local Llama results apply only to the [short pilot](../generators/README.md). This run measures the quality of synthetic inputs for an eventual rewriter. It cannot establish that rewritten outputs sound human, fool detectors or improve after training.

## What passes

1. All 1,000 drafts go through the same automatic screen. Require the designated case-sensitive substring exactly once, 70–130% of source length and at least 10% normalized word edits. The distance is word Levenshtein divided by the longer token count after normalizing case and punctuation. The anchor is sometimes an ordinary word. No counterfactual replacements have been constructed here. Other lexical flags are diagnostics only.
2. Each reviewer gets the same 100 selected sources in packets of ten with two unnamed drafts per source. Candidate positions and row order are shuffled independently for each reviewer. [Review code](../../scripts/scale_review.py) applies the [original rubric](../../scripts/compare_generators.py). Each service also reviews its own drafts. Vote P means no material change found, F indicates a change or omission and G indicates broken prose or stray commentary. Votes have correlated errors and can penalize sensible corrections.
3. Eligibility requires both reviewers to pass the draft and all three automatic checks to pass. The two-draft shortlist also requires distinct normalized word sequences. Unaudited drafts have null review outcomes. No substitutions or manual overrides are used.
4. [Scoring](../../scripts/score_scale.py) resamples the ten complete review packets with replacement 10,000 times, seed 42. Each packet contains the same ten audited source IDs for both reviewers. The interval is the 2.5th to 97.5th percentiles of the paired pass-rate difference in percentage points. Ten blocks give coarse uncertainty estimates and no coverage for different reviewer panels.

## Extra reviewer check

After seeing differences in reviewer strictness, we copied ten of the audited pairs and [changed one number](../../scripts/scale_review.py) in one draft per pair. Five changes were applied to each recipe. We preserved all anchor counts, randomized the presentation and reused the rubric in two fresh masked requests. The unchanged draft can still have preexisting issues. Count a seeded error as detected only after checking the reviewer’s reason. This convenience sample is a sanity check on explicit number changes. It provides no estimate of sensitivity to subtle changes. The altered copies are excluded from the 1,000 drafts, main grades and shortlist.

## Reproduction

From the repository root, use Python 3.11 or later. Source selection used Python 3.13 and PyArrow 22.0.0. To re-score the existing local caches offline, run the following commands.

```sh
export PYTHONPATH=src
shasum -a 256 -c reports/scale/sources.sha256
python3 scripts/score_scale.py
python3 -m pytest -q
```

The local outputs are data/scale/pairs.jsonl, audited.jsonl, shortlist.jsonl and review.html. The public summary and text-free CSV contain only aggregate or per-ID metrics and hashes. The review page works offline.

To fetch the source again, first obtain the pinned Slashy benchmark as described in the [root README](../../README.md). These commands download public data and retrieve metadata. They do not invoke a model.

```sh
mkdir -p data/scale
curl -fLsS https://huggingface.co/datasets/jed-lee/mirm_style_datasets/resolve/85b9b32bfd2ecaa501c13e0942ae8a2b0c3f96fb/h4_stack_exchange/validation-00000.parquet -o data/scale/stack.parquet
PYTHONPATH=src python3 scripts/select_scale.py
shasum -a 256 -c reports/scale/sources.sha256
PYTHONPATH=src python3 scripts/scale_provenance.py
```

Only for a new authorized run, check included service allowances, CLI logins and billing settings first. The runner rejects common API-key environment variables and checks the Codex login. It cannot guarantee future plan pricing or monitor your balance. Use narrow ranges, check quota between batches and stop at the first quota warning. The ranges below are half-open. Start with 0 1. Existing validated caches are reused. A fresh run may give different text and grades. Do not mix runs.

```sh
PYTHONPATH=src python3 scripts/run_scale.py gen 0 50
PYTHONPATH=src python3 scripts/run_scale.py judge 0 10
PYTHONPATH=src python3 scripts/score_scale.py
```

This run also used `PYTHONPATH=src python3 scripts/run_scale.py control 0 1` after generating the referenced drafts. The ten substitutions depend on the exact wording of these outputs. The control is optional on fresh runs. The scorer includes it when its cache is present.
