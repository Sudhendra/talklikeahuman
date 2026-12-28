# Pangram training pairs

## Batch two and the supervised dataset

[Batch two IDs](web-02.txt) · [Dataset manifest](training.json) · [Inkling plan](inkling.json)

Batch two contains 50 fresh Codex pairs from the reviewed supervised training pool. I screened excerpts for missing context, including dangling quotes and diagrams. The selection spans all ten communities with uneven counts. These examples come from editing human answers. The batch has 100 text files and 29,533 whitespace-separated words. Allow roughly 349 web credits with per-file rounding. Pangram counts words differently.

For an existing local cache, the files are in `runs/pangram/web-02/`. Select all 100 TXT files in one [dashboard upload](https://www.pangram.com/dashboard). Keep similarity checking off. The CSV outside that folder is the source index. To regenerate missing folders from the frozen cache, run `PYTHONPATH=src python3 scripts/web_batch.py web-01` or use `web-02` for the second batch. Existing folders are protected.

For each completed batch, store the results in `reports/pangram/web-NN.csv` using [batch one's columns](web-01.csv). Use the detail view for percentages. Set review to `contrast` only after comparing the complete pair for meaning and missing context. Any other review value holds the pair out. A missing results file leaves the batch pending. The builder rejects partial files and duplicate IDs.

```sh
export PYTHONPATH=src
python3 scripts/build_pangram.py
.venv/bin/python -m talklikeahuman.train plan --pangram
```

The builder selects Codex drafts flagged by Pangram whose original scored 100% human and passed review. The four initial pairs are a seed for collecting data. The other two Codex pairs lack context. The Gemini examples remain in the review log. Each local `data/pangram/sft.jsonl` record uses the draft as the user input and the original as the assistant target. Scores, source details and exclusions live in `provenance.jsonl`. Unscored candidates live in `pending.jsonl`. All prose stays outside Git.

Inspect the plan after each rebuild and save the approved output as `reports/pangram/inkling.json`. The Fireworks runner uses this subset with `sft --pangram`, retaining all 20 validation examples. The original preview remains the default without that flag. The [live execution and rights checks](../../docs/fireworks.md) still apply. These training passages are excluded from the head-to-head comparison.

## First Pangram check of the training pairs

December 28, 2026 · Pangram 4.2 · [Per-pair results](web-01.csv) · [Batch selection](../../scripts/web_batch.py)

All 10 original answers scored 100% Human Written. Seven drafts received a Mixed label and three were already 100% Human Written. Of the seven, six report AI assistance only. The photography draft is the sole example with a fully AI-written portion (9%). The dashboard calls it Mixed and its detailed overview says AI Detected. Percentages describe portions of the text, not probabilities of authorship.

**Five pairs show a detector difference and have enough context to use first.** I read each complete draft against its target for changes to claims, quantities, conditions and caveats. I found no clear material reversal or omission between versions in any of the ten. Two pairs share missing context. This was a single model review with labels visible. It assesses fidelity to the input, not the accuracy of the source advice.

| ID | Draft human share | Review |
|---|---:|---|
| p287 | 11% | Strong example. Preserves the distinction between committing locally and pushing to a shared branch, including the test-first exception. |
| p224 | 0% | Preserves the 3–4 shot cap, editing order and JPEG options. The target has a small grammatical omission. |
| p438 | 0% | Preserves ingredient quantities, removing the pan from heat and the optional substitution. Target has a run-together sentence. |
| p134 | 0% | Preserves the per-encounter rule and the conditional steps. Target has rough grammar. |
| p388 | 79% | Preserves the vehicle-sharing predictions, with only a small share flagged. Target has agreement errors. |
| p021 | 48% | Hold out. Both versions refer to missing diagrams and unexplained labels despite matching measurements. |
| p351 | 0% | Hold out. Both versions introduce a government quotation that is absent. The timing and discretionary caveats match. |
| p326 | 100% | No label change. Both keep the literature review steps and 20-author illustration. |
| p059 | 100% | No label change. Both require verifying voicemail behavior before lifting the receiver. |
| p409 | 100% | No label change. Both preserve the hypothetical sequence and uncertainties. |

The user uploaded 20 separate files from the supervised training split, one pair per community. Results were read from the existing dashboard reports, matched by filename and scanned word count. Web balance went from 2,054 to 1,978. No new scans or API calls were needed to inspect them. The CSV uses Pangram word counts, which can differ from local whitespace counts.

The wordier recipe yielded six Mixed drafts out of six. The light edit yielded one out of four. Each recipe used a different generator and different passages. Prefer the wordier recipe for the next batch, but judge on the text. Training directly on rough targets risks learning their errors.

These drafts started as edits of human answers. This checks the training examples only. For the EcoHuman-1 comparison use fresh AI-written inputs and count a win for each model only when its one-pass rewrite both preserves meaning and scores 100% Human Written.
