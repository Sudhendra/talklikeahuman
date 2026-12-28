# Local pilot · December 28, 2026

**Decision: keep the pilot small.** Light formal editing retained meaning in 17 of 25 passages. It is worth testing on longer material, but an automatic pass is unreliable. Two of five factual preference families needed an edited second draft. No model training or commercial detector calls took place.

## What ran

Codex wrote [25 synthetic English passages](../../pilot/sources.tsv) across work, technical, explanatory, opinion and everyday prose. Each contains 32–40 words (mean 36.08). Ollama 0.14.2 ran Llama 3.2 3B Q4_K_M on the Mac, four generations per passage, temperature 0.45 and a 384-token cap. Seeds start at 42 for each two-prompt batch. All 100 requests completed. Incremental provider cost was $0. The development check ran another 12 one-pass generations from separate drafts. No additional sources were added to the pilot.

I reviewed each output against the corresponding reference, allowing equivalent paraphrases and removing an introductory line such as “Here is the revised paragraph” before assessment. **These are unblinded Codex judgments** on synthetic text. There were no human raters. A pass means the original meaning seemed recoverable without adding or removing material details. It does not measure the quality of an eventual trained model. See [per-draft verdicts and reasons](../../pilot/review.tsv), [raw first batch](../../pilot/drafts.jsonl), [raw second batch](../../pilot/light.jsonl) and [rule flags](audit.jsonl).

| Prompt | Accepted | Mean draft/reference word ratio | Prefaces removed |
|---|---:|---:|---:|
| Formal bureaucratic | 1/25 (4%) | 1.84 | 0 |
| Wordy assistant | 7/25 (28%) | 1.79 | 0 |
| Light formal edits | 17/25 (68%) | 1.15 | 1 |
| Polished email | 7/25 (28%) | 1.34 | 15 |

I added the lighter prompt pair after seeing early failures. These are exploratory comparisons with repeated sources. The results cannot distinguish prompt effects from sampling variation or establish generalization to longer human writing.

## What failed

- **Invented arithmetic.** In d2 the dog dug up half of six seedlings. Two drafts said five survived. The email draft added that number even after an explicit instruction to preserve quantities.
- **Swapped speaker.** In w5 the writer takes the van to the garage. Both heavier prompts shifted the trip to the person being asked to cover the desk.
- **Lost condition.** In e5 the baker waits for bread to cool. One email draft replaced this with monitoring the oven. Another changed “no head start” to “no advance warning.”
- **Benign surface changes.** In e1 the lighter prompt wrote “fourteen” instead of “14”. It preserved the loan period. A literal number check still flagged it.

The lexical screen flagged 93/100 drafts. It missed 5 of 68 rejected drafts and flagged 30 of 32 accepted ones. Treat these flags as locations for review. They are too noisy for automatic reward or rejection. Check actor, action, modality and quantities together. Keep human review in the next round.

## What can be used

21/25 source families had a usable draft. Four were quarantined (e5, o2, o3, d5). Of the 21, the fixed roles produced:

- [13 SFT rows](sft.jsonl) with the reviewed synthetic reference as target.
- [13 ordinary preference rows](control.jsonl) and [13 counterfactual preference rows](reversal.jsonl). Each arm contains the same three style rows and ten factual rows across five families. They share data and must be trained separately.
- [Two explicitly repaired drafts](../../pilot/repairs.tsv) for w4 and o4 and [three synthetic style alternatives](../../pilot/style.tsv). These are additional Codex edits. They do not count as local generator passes. Only three factual families could be constructed without repairs.

[Selection log](selection.jsonl) and [metrics](metrics.json) record the decisions. No exact or high-overlap collisions were detected against the reserved development items or the 30 Slashy drafts, original answers and published rewrites. The external suite was used for import, a copy-path sanity check and overlap checks only.

## Does the evaluator work?

The [development smoke test](../dev/predictions.jsonl) used six source families with two distinct factual variants apiece. Both expected strings survived in **4/6 families**. The remaining two used “may” instead of “might” and “chosen to extend” instead of “decided to renew”. Exact matching cannot establish semantic failure. Conversely, changing “before paying” to “when making your payment” in dev1-0 passed the price check despite shifting timing. The copy baseline preserved all six anchors. These tests exercise the pipeline, not a public ranking.

## Next decision

Compare the same light-edit instruction on these exact inputs using a second generator, with shuffled independent review. Before scaling to 500 sources, include rights-cleared human prose, longer paragraphs and a held-out generator. Audit at least 50 accepted candidates independently against the planned 90% label-accuracy gate. The present 32% acceptance yield across prompts is distinct from label accuracy. Save Pangram credits for a frozen model comparison.
