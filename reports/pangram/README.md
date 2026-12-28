# Pangram training pairs

## Batches three through six

**200 distinct pairs are ready for supervised training across ten communities.** These uploads added 157 to the first 43. The [local Inkling plan](inkling.json) counts 158,857 training tokens and 13 steps per epoch. All 20 supervised validation examples remain separate. The [first training run](../original30/README.md) used this exact selection.

| Saved reports | Files scored | Complete pairs | Draft flagged | Draft Human | Held after flag | Accepted |
|---|---:|---:|---:|---:|---:|---:|
| [web-03](web-03.csv) | 100 | 50 | 43 | 7 | 1 | 42 |
| [web-04](web-04.csv) | 100 | 50 | 45 | 5 | 4 | 41 |
| [web-05](web-05.csv) | 100 | 50 | 48 | 2 | 4 | 44 |
| [web-06](web-06.csv) | 86 | 39 | 33 | 6 | 3 | 30 |
| Total | 386 | 189 | 169 | 20 | 12 | 157 |

The draft columns count complete pairs only. All scored originals showed 100% Human. The Pangram 4.2 web balance went from 1,631 to 339 credits. Fourteen failed uploads in batch six left eight pairs with one report and three with neither. Their 11 rows remain pending. The local folder `runs/pangram/web-06-retry/` contains only the missing files, estimated at 49 credits. No retries are needed to reach 200.

### What the scores mean

Of the 200 accepted drafts, Pangram labeled 198 Mixed and two AI. For 147 it identified the entire draft as AI-assisted. Only 17 contained any portion classified as AI-generated. The drafts are edits of human answers and the targets are those original answers. These figures measure the training data. To measure performance against EcoHuman-1, use the same unseen AI-written drafts for both models and require both a fully human score and preserved meaning.

### Review

The [upload manifest](uploads.json) binds each filename to its text. The builder checks the original source, the draft and the two saved full-text assessments from Codex and Gemini. Both reviewers passed each pair in the expansion. The additional checks used scans of the texts for numbers, quotation changes, qualifications and missing references, followed by targeted inspection with labels visible. There was no fresh human review of every passage or independent fact check.

| Held out | Reason |
|---|---|
| p061, p245, p410, p483 | The draft changed a quoted definition, quotation or example wording. |
| p101, p141, p487, p489 | The answers refer to missing designs or an absent route planner example. |
| p147, p352 | The answers respond point by point to missing questions. |
| p339 | Rewriting the intentionally misspelled sentence changed the demonstration. |
| p292 | The Mixed draft displayed only 99% AI Assisted. The remaining percentage was unspecified. |

The Human draft p027 likewise displayed 99% Human, so it is among the 20 without a label change. The CSV records the missing point for both reports without assigning it to a category.

Thirteen accepted targets mention a question or another answer. They retain the relevant advice, but some still refer to their original threads. For example, p123 explains the employers' expectations while referring to two numbered cases. Some targets also have spelling or grammar errors. Review these limitations when assessing output quality.

The 200 candidates came from 45 supervised families, 94 preference training families and 61 [rejected fact swaps](swap-only.txt) where the objection concerned the substitution. Only the unmodified original and its draft are used. The accepted set includes 47 of these 61. The preference experiment overlaps this expansion and should be kept separate. All 40 development families, the two unused counterfactuals and the 100-source test reserve remain excluded.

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

Reuse the saved reports for all six uploads. To restore a missing folder from the frozen cache, run `PYTHONPATH=src python3 scripts/web_batch.py web-03` with the relevant batch name. Existing folders are protected.

For each completed batch, store the results in `reports/pangram/web-NN.csv` using [batch one's columns](web-01.csv). Use the detail view for percentages. Set review to `contrast` only after comparing the complete pair for meaning and missing context. For a failed upload, retain the row, leave all fields for the missing side blank and set review to `upload_failed`. Preserve any successful side. A missing results file leaves the batch pending. The builder rejects missing IDs, duplicate IDs and incomplete fields within a scored side. If a report displays only 99% in total, explicitly record 1 in `draft_unassigned_pct`. These pairs cannot enter training.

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
