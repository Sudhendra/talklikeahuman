# First Pangram check of the training pairs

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
