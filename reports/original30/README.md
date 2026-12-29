# Inkling 2 Small on Original30

> Historical v1 work. The [active protocol](../../docs/original-idea.md) supersedes the proposed next steps here.

December 28, 2026 · [Frozen test](../../benchmarks/original30/README.md) · [Failure analysis and next experiment](diagnosis.md) · [Edits by ID](edits.csv) · [Summary](summary.json) · [Source review](../pangram/source-review.md)

**Inkling scored 0/30 on the frozen test.** Pangram 4.2 classified 100% of the text as AI in every draft and every output. The percentages refer to the share of text. All 30 drafts were initially flagged, so the conversion rate was also 0/30. There were no wins, no losses and 30 ties. No output could meet the combined requirement of a fully human label and preserved meaning. The independent blind fidelity score remains unmeasured. EcoHuman-1 has yet to run.

| Draft generator | Fully human drafts | Fully human outputs | Joint successes |
|---|---:|---:|---:|
| Gemini | 0/10 | 0/10 | 0/10 |
| GPT via CLI | 0/10 | 0/10 | 0/10 |
| Llama | 0/10 | 0/10 | 0/10 |
| All | 0/30 | 0/30 | 0/30 |

The [48 saved reports](pangram.csv) cover 30 drafts and 18 changed outputs. We verified the local files against the frozen inputs and saved predictions. Each exact copy in [edits.csv](edits.csv) uses the corresponding draft's report. All 48 detailed reports showed 100% AI, including the largest edit, o07 (20.5%). The batch used 144 web credits. Reading the results required no new scans. Pangram's word counts differ from whitespace counts.

## How much did Inkling change?

All 30 generations completed on the first attempt. Twelve were identical to their drafts, including seven of ten local Llama drafts. Across all 30, 22 changed fewer than 5% of words and just five changed at least 10%. In o04 the only edit was replacing “does not” with “doesn’t”.

| Draft generator | Exact copies | Median word edit | Draft words | Output words |
|---|---:|---:|---:|---:|
| Gemini | 4/10 | 0.41% | 2,402 | 2,386 |
| GPT via CLI | 1/10 | 6.03% | 2,371 | 2,351 |
| Llama | 7/10 | 0.00% | 2,294 | 2,297 |
| All | 12/30 | 0.84% | 7,067 | 7,034 |

Counts use whitespace. The [edit function](../../scripts/compare_generators.py) uses word-level Levenshtein distance divided by the longer token count, ignoring case and most punctuation. The exact-copy comparison uses the UTF-8 text, including punctuation and whitespace. Generator groups use different topics, so their differences are exploratory.

## Training

The [200-pair plan](../pangram/inkling.json) ran for one epoch on Fireworks with the free tier confirmed. Thirteen ordered updates covered 73,469 supervised tokens out of 158,857 total. Average negative log likelihood on the same 9,319 target tokens in 20 validation examples fell from 0.858864 to 0.798778, a relative decrease of 7.0%. This measures how well the model predicted the original answers. It cannot tell us whether the rewriter changed detection outcomes.

The synthetic smoke run generated a valid sentence inside Inkling message markers. The first parser rejected that envelope before the reload step. The corrected parser passed a local replay and regression test. The main run used [11e0706](https://github.com/Sudhendra/talklikeahuman/commit/11e0706) with one checkpoint and no selection among candidate outputs. Each draft had one request with temperature 0.45, no thinking, a 1,024-token cap and seeds 42 through 71 in ID order.

The saved training state reloaded successfully. The validation loss after reload matched the post-training value to the recorded precision. After the free session ended, the account listed both training and inference LoRA checkpoints. No deployment or promotion was requested. Sampling after the free session ends is [billed separately](https://docs.fireworks.ai/fine-tuning/training-api/free-training).

## Fidelity review notes

A first review compared the changed words and surrounding context in all 18 nonidentical outputs, with model identity visible and no detector scores. I found no clear numerical change or reversal. For example, o18 converts half an hour to thirty minutes. A blinded reviewer should check subtle changes, including o07 specifying that the date is printed, o10 changing a conditional to “even when” and o16 describing a switch as “Starting in June”. The source problems flagged in o16, o21 and o24 remain. This review is provisional.

## What to test next

The [training inputs](../pangram/README.md#what-the-scores-mean) were AI edits of human answers. Pangram labeled 198 of 200 Mixed and two AI. All 30 test inputs were written from scratch. The median word edit distance from each training draft to its target was 50%, compared with 0.84% from each test draft to Inkling's output. We used the same edit function for both and removed the instruction from the training inputs.

The difference in inputs could help explain the result. This run cannot separate its effect from the instruction, base model or training settings. Before scaling, compare the base model and checkpoint on a separate development set of fresh AI drafts and inspect what each actually changes. Keep Original30 out of training and model selection.
