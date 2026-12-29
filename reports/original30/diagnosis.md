# Why Inkling copied the draft

> Historical v1 work. The [active protocol](../../docs/original-idea.md) supersedes the proposed next steps here.

[First run](README.md) · [Measured statistics](audit.json) · [Offline audit](../../scripts/audit_inkling.py)

**The first model did little rewriting. The original idea remains untested.** We observed 0/30 joint successes. We never demonstrated that this checkpoint could reliably rewrite a fresh draft or that the proposed teacher could do so without personal writing samples and multiple rounds of feedback. Test those two capabilities separately before scaling.

## What the run established

The [training pipeline](../../scripts/run_scale.py) took an existing forum answer, asked one model to make it wordier while preserving content and paragraph breaks, and trained Inkling to reconstruct the original. [Pangram scores](../pangram/README.md) filtered which pairs entered the run. The assistant target was the original answer in every case. No example showed a successful revision produced using detector feedback. There was no detector reward, preference training or reinforcement learning.

The training dashboard counted two AI drafts. The detailed reports show [one at 100%](../pangram/web-02.csv) and [one at 97%](../pangram/web-03.csv). Of the remaining 198 Mixed inputs, 183 had no portion classified as fully AI-generated. All 30 test drafts came from briefs and scored 100% AI. [EditLens](https://arxiv.org/abs/2510.03154) studies how AI editing of human prose differs from full generation. The [Pangram 4.2 card](https://www.pangram.com/research/model-card/pangram-4-2) describes its use of this approach and updated frontier-model data. These labels describe the detector's predictions. They cannot identify which cue the rewriter used.

| Draft compared with target or output | Pairs | Median word edit distance | Median share of output three-word phrases already in draft | Below 5% edits |
|---|---:|---:|---:|---:|
| Training target | 200 | 50.00% | 27.34% | 0 |
| Validation target | 20 | 49.72% | 25.79% | 0 |
| Generated output | 30 | 0.84% | 98.51% | 22 |
| Generated output, excluding exact copies | 18 | 3.75% | 93.58% | 10 |
| Professional editor, LAMP | 1,057 | 31.67% | 68.20% | 29 |
| LAMP excluding literary fiction | 242 | 24.18% | 74.48% | 16 |

**Even the biggest test edit (20.50%) was smaller than the smallest training edit (32.47%).** That rules out an explanation based on near-identical training targets. It does not establish how much a good edit should change. Training targets were only about 4% shorter at the median. Describing the task as simple deletion misses the substantial rephrasing.

The [LAMP study](https://arxiv.org/abs/2409.14509) paired generated paragraphs with professional edits. I computed the two comparison rows on the [published files](https://github.com/salesforce/creativity_eval/tree/main/Writing_Alignment) with the same word tokenizer. Each output triple counts once per position if present anywhere in its input. Word distance uses normalized Levenshtein distance divided by the longer word count. The corpora differ in genre, purpose, length and permitted changes. LAMP gives a reference for editing behavior only. We neither trained on these rows nor scanned them. The downloaded file lacked one comma between span annotations. The audit pins the hash, repairs that delimiter in memory and independently checks all 2,114 paragraph fields against the raw file.

## Which explanations survive inspection?

1. **The training and deployment tasks differ.** This is the leading explanation. There is no underlying forum answer to recover from a standalone draft. The checkpoint copied 1/10 drafts from the generator that made the training inputs, versus 4/10 Gemini and 7/10 Llama. Topics differ across those groups and the base model could already behave this way. We cannot attribute the split to training.
2. **The instruction permits copying.** It asks for natural prose while preserving tone and structure, even on drafts that already read clearly. A temperature of 0.45 can reinforce an existing preference for copying. No comparison isolated either choice. An instruction allowing sentence restructuring is worth testing before adding data.
3. **Training could have been too weak.** The [loop](../../src/talklikeahuman/train/engine.py) ran 13 updates with rank and alpha 32, batch size 16 except the last batch of eight, and a learning rate falling from 0.0001 to 0.00001. Loss on 9,319 validation tokens fell from 0.8589 to 0.7988. That calculation supplies the correct preceding answer tokens at every step. A model can predict the rest of a good rewrite more easily and still choose to copy the first sentence when generating alone. The 20 validation drafts were also derived from human answers, 19 by the training generator. We collected no generated validation outputs.
4. **A serving problem remains possible.** Offline replay reproduced the plan, step sizes, learning rates, shifted labels and response-only loss masks across all 220 examples. The sampler path matched the saved snapshot. All 30 input and response lengths matched after re-encoding. State reload restored the validation loss. These checks make a local formatting, masking or truncation bug unlikely. The client assigns request sequence numbers, so asynchronous submission alone is weak evidence of reordering. The run omitted per-step losses, gradient norms, a starting-model generation baseline and a check that the sampler behaved like the trainer. We cannot certify the remote weights from a route string.
5. **Even good rewriting might fail this detector.** All 18 changed outputs scored 100% AI. This gives no ranking among them. The [DIPPER study](https://arxiv.org/abs/2303.13408) shows that wording and order can be controlled separately. Its detectors differ from ours. [DAMAGE](https://arxiv.org/abs/2501.03437) found that a detector trained on humanizer outputs could remain robust even against a targeted model. Treat success on 4.2 as an open question.

Gemini Neon XHigh via agy and Claude Opus 5.5 via Claude Code independently reviewed the public code and run statistics. Both prioritized testing the base model and generating on the validation inputs. Gemini emphasized direct training pairs and separating prompt effects. Claude emphasized checking the sampler and logging optimization metrics. I would reject two shortcuts suggested in review. Tuning on Original30 would contaminate the benchmark. A handful of failed human edits would warrant investigating the task, but could not establish impossibility.

## The smallest useful next experiment

Keep the final 30 frozen. No additional runs or scans were made for this audit. The cutoffs below are proposed engineering decisions for a small pilot.

### 1. Determine whether Inkling learned to rewrite

Use the 20 existing validation drafts and 12 new development drafts from briefs, four per generator. Include four training inputs as separate debugging examples. Never mix their scores with the holdouts. Use the exact v1 plan and first verify the free tier.

- Save the fresh adapter at step zero and the trained adapter at step 13. Generate once from each snapshot on identical inputs, prompts, seeds and temperature. Record per-step target loss and gradient norms where available. Compare the trainer's likelihood of a held-out answer against an exact copy, especially at the first token where they diverge. Check sampler prompt scores against trainer scores on fixed continuations where the SDK supports comparable unscaled values.
- On the development set only, try a second instruction at 0.45 with both snapshots. For example, “Write a fresh version for the same reader. You may combine, split and reorder sentences. Preserve every claim, condition, degree of certainty, name, number, date and quotation. Keep the point of view. Add no new facts. Return only the revised passage.” If needed isolate temperature by repeating that instruction at 0.8. Keep each arm separate and record failures.
- Measure copies, edit distance, overlap, distance to the held-out reference where available, and blind fidelity. Evaluate median paired differences. Use edit distance to diagnose behavior, never as the success metric.

| Observation | Decision |
|---|---|
| Even the training examples stay unchanged and trainer scores barely move | Verify loss and gradient logs. Try to deliberately overfit eight training pairs in a separate diagnostic run before scaling. |
| Trainer strongly prefers the learned continuation while the sampler still copies on the same prefix | Check route, exact tokens and comparable log probabilities before changing data. |
| Forum outputs move toward their references and fresh drafts stay near copies | Prioritize direct training pairs. More epochs on the same source will not test transfer to new input types. |
| A revised instruction unlocks faithful edits even at step zero | Keep that prompt-only baseline. Require fine-tuning to beat it. |
| Both groups change substantially but lose facts | Improve target review and reject unsupported claims before collecting detector scores. |

### 2. Check the teacher before building another dataset

On the same 12 fresh development drafts, collect one serious rewrite per draft from a strong editor with no access to the detector or personal samples. Freeze those attempts. A second reviewer should check both directions of meaning, including speaker, negation, quantities, quotes and conditional claims. Preserve valid equivalent phrasings such as “half an hour” and “thirty minutes.” [Bidirectional entailment](https://aclanthology.org/2022.acl-srw.23/) can support triage. [A recent audit](https://arxiv.org/abs/2611.00359) found that humanizers frequently changed or dropped checkable details, especially quotations. Check the actual claims before accepting any pair.

Only after blind review, scan the drafts and first rewrites together. Count all attempts. Report initially flagged conversions separately. As a pilot gate, look for at least 10/12 faithful outputs and at least four faithful conversions from initially flagged drafts across two generators. A small pilot justifies the next experiment, never a performance claim.

If the teacher fails, revisit the original observation on a separate development split. Fork each first rewrite into two matched second passes. Give only one arm detector feedback. Keep the editor, source draft and revision budget fixed. Test author samples separately, using only permitted material. This distinguishes useful feedback from simply writing a second draft. If a multi-pass teacher works, save its successful final output paired with the initial draft for distillation, keeping failed attempts in the experiment log.

### 3. Train on the behavior that worked

Start with 60 new training-only drafts, four per generator in each of five genres. Use rights-cleared material and the successful editor procedure. A draft must be written from a brief without access to final prose. The target must be a real revision of that exact draft. Keep the detector result, revision history and factual review in separate metadata. Reserve families before generating variants. Never recycle development winners into training.

At first use supervised learning only. Keep the v1 rank, alpha and peak learning rate fixed. Compare checkpoints after one and two passes against the same starting snapshot, using one schedule over both passes. For a controlled data comparison use equal example counts and update budgets from the old and new pools, and report token totals. If too few faithful targets pass the detector, stop and improve the teacher. If faithful generation works but the model chooses weak alternatives, compare two faithful outputs for the exact same input. The existing counterfactual preferences test factual consistency. They supply no preference between a faithful copy and a successful rewrite. A detector-only reward could encourage changes in meaning.

### 4. Spend credits on comparisons that answer the question

[Fireworks lists free Inkling training through January 7](https://fireworks.ai/blog/train-inkling-2-small-and-glm-5.3-flash-for-free). Its [starter implementation](https://github.com/fw-ai-external/cookbook/blob/main/training/examples/sft/muse_glimmer_starter.py#L654-L737) saves a fresh adapter for the baseline. Verify the same path on Inkling and abort if the tier or route is ambiguous. Only use checkpoints belonging to the active free run. [Standalone base sampling and sampling expired runs are billable](https://docs.fireworks.ai/fine-tuning/training-api/free-training).

At three credits per document, 12 draft and teacher pairs would cost 72 web credits. A subsequent 30-output evaluation would take roughly 90. With 195 at the last check that leaves about 33. This does not cover a second 30-output evaluation or a detector-filtered training set. Verify actual lengths and available allowance first. Defer more scans until the next included allowance. No RunPod rental is needed to diagnose copying.

For a head-to-head, run [EcoGPT](https://ecogpt.com)'s [EcoHuman-1](https://huggingface.co/ecogpt/humanizer-v195b) and the frozen candidate once per identical input with their documented settings. Record precision, model revision and detector version. Report paired wins, losses, ties and blind joint success. EcoGPT reports 90% live Pangram 4.1 on its student set. Its 104/112 Pangram-like result used a surrogate. Neither establishes a 4.2 target for our passages. [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small) has 17B active and 594B total parameters versus EcoHuman-1's 122.6B dense. Any size claim should specify active parameters. Measure real latency and cost separately.

## Reproduce the audit

From the repository root, place the [LAMP snapshot](https://raw.githubusercontent.com/salesforce/creativity_eval/main/Writing_Alignment/LAMP/LAMP.json) at the path below. The first command requires only the checkout, Python and that file. The second also needs the original local data, tokenizer cache, training environment and saved run. Omit the LAMP flag to check just the local run.

```sh
PYTHONPATH=src python3 scripts/audit_inkling.py --lamp-only --lamp runs/diagnosis/LAMP.json
PYTHONPATH=src .venv/bin/python scripts/audit_inkling.py --lamp runs/diagnosis/LAMP.json
```
