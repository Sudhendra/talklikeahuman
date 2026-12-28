# Pangram training pairs

## Batches three through six

These four folders under `runs/pangram/` contain 200 new candidates. Each folder has 50 draft and original pairs covering ten communities. Upload the 100 TXT files from one folder at a time with similarity checks off. Keep the adjacent CSV indexes local. Check the displayed balance before submitting. No additional credits are needed at the estimated rate against the last recorded balance of 1,631. File rounding and word counts can differ.

| Upload | Files | Words | Estimated web credits |
|---|---:|---:|---:|
| [web-03](web-03.txt) | 100 | 28,769 | 342 |
| [web-04](web-04.txt) | 100 | 28,028 | 341 |
| [web-05](web-05.txt) | 100 | 27,024 | 327 |
| [web-06](web-06.txt) | 100 | 27,930 | 335 |
| Total | 400 | 111,751 | 1,345 |

The [upload manifest](uploads.json) binds filenames to the text. Both automated reviewers passed each unmodified pair. The standalone supervised run draws 45 from the original supervised pool, 94 from the training side of the preference experiment and 61 from [cases with a rejected fact swap](swap-only.txt). I screened the latter for objections specific to the proposed substitution. No synthetic fact changes are included. These cases still require a full meaning and context review before acceptance. Keep the original matched preference experiment separate because its training data overlaps this expansion. All 40 development families, the two unused counterfactuals and the 100-source test reserve remain excluded.

There were 43 accepted pairs when these batches were prepared. Reaching 200 requires 157 of 200 new candidates to pass (78.5%). The previous batch yielded 39 of 50 (78%). The new results will determine whether another small batch is needed.

## Batch two and the supervised dataset

[Batch two results](web-02.csv) · [Selected IDs](web-02.txt) · [Dataset manifest](training.json) · [Inkling plan](inkling.json)

On December 28, 2026 the second upload completed all 100 checks on Pangram 4.2. All 50 originals were entirely human according to Pangram. Of the wordier drafts, 47 were Mixed, one was AI (p068) and two were Human (p279 and p414). Of the 47 Mixed drafts, 35 were entirely AI-assisted. The other 12 had multiple categories. The dashboard and history predictions matched by filename. The 12 partial results were checked against the detailed percentages and scanned word counts. The web balance fell from 1,978 to 1,631 credits. No API calls, extra scans or purchases were needed.

**39 of 50 pairs entered training.** I compared the complete texts of the 48 flagged pairs with their originals, with detector labels visible. I checked meaning and context, including conditions, numbers, and quoted wording. This was a single model review. The two unflagged drafts already passed, so neither entered training.

| Held out | Reason |
|---|---|
| p001, p220, p469 | The draft changed quoted example wording. The training instruction asks for quotes to stay intact. |
| p108 | The scripted dialogue changed. |
| p137 | The passage omits the dilemma behind the advice. |
| p169 | The suggestion to add a lockable door became a statement that one was installed. |
| p235 | Both texts switch a grid of squares to spheres halfway through the explanation. |
| p266 | Both introduce example wording for a follow-up message but omit the example. |
| p276 | Both give an inconsistent radius and surface area for the sphere. |

After batch two, the set included 43 distinct Codex pairs across nine communities, with 35,404 Inkling tokens and three batches per epoch. The sole context warning is p166, which credits another answer but explains the method in full. These checks concern preservation of the source, not independent verification of its advice. Only 5 of 43 inputs have any portion classified as fully AI-generated. All are edits of existing human answers. Use fresh, independently AI-written drafts for comparison with EcoHuman-1.

## Rebuilding the local dataset

The first two uploads are complete. Reuse their saved results. To restore a missing folder from the frozen cache, run `PYTHONPATH=src python3 scripts/web_batch.py web-03` with the relevant batch name. Existing folders are protected.

For each completed batch, store the results in `reports/pangram/web-NN.csv` using [batch one's columns](web-01.csv). Use the detail view for percentages. Set review to `contrast` only after comparing the complete pair for meaning and missing context. Any other review value holds the pair out. A missing results file leaves the batch pending. The builder rejects partial files and duplicate IDs.

```sh
export PYTHONPATH=src
python3 scripts/build_pangram.py
.venv/bin/python -m talklikeahuman.train plan --pangram
```

The builder selects Codex drafts flagged by Pangram whose original scored 100% human and passed review. The Gemini examples remain in the review log. Each local `data/pangram/sft.jsonl` record uses the draft as the user input and the original as the assistant target. Scores, source details and exclusions live in `provenance.jsonl`. Unscored candidates live in `pending.jsonl`. All prose stays outside Git.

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
