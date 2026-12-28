# Inkling 2 Small on Original30

December 28, 2026 · [Frozen test](../../benchmarks/original30/README.md) · [Edits by ID](edits.csv) · [Summary](summary.json) · [Source review](../pangram/source-review.md)

**The checkpoint mostly copied the input.** All 30 generations completed on the first attempt. Twelve were identical to their drafts, including seven of ten local Llama drafts. Across all 30, 22 changed fewer than 5% of words and just five changed at least 10%. A high final detector score on an unchanged passage would tell us the original already passed. Measure improvement on initially flagged inputs separately, keeping all 30 in the primary analysis.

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

A first review compared the changed words and surrounding context in all 18 nonidentical outputs, with model identity visible and no detector scores. I found no clear numerical change or reversal. For example, o18 converts half an hour to thirty minutes. A blinded reviewer should check subtle changes, including o07 specifying that the date is printed, o10 changing a conditional to “even when” and o16 describing a switch as “Starting in June”. The source problems flagged in o16, o21 and o24 remain. This inspection is provisional and does not establish the benchmark's joint success rate.

## Detector results pending

The local export retains all 60 files. To avoid paying twice for the same text, the smaller folder contains 30 drafts and 18 changed outputs. Each duplicate uses the draft's scan through the local CSV mapping. Both members of every pair remain in the analysis. Estimated usage is 144 web credits for the 48 documents. The service's word counts can differ.

For the next comparison, record the original baseline, passages converted in each direction and joint successes after blind review. No EcoHuman score has been measured.
