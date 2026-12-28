# All 500 pairs reviewed

**Use the wordy assistant recipe first.** It produced 414 eligible drafts out of 500. The light formal recipe recovered another 57 sources for which the first recipe failed. For the counterfactual experiment we need two distinct, eligible drafts per source. We have 304 of those sources before checking the proposed edits.

[Methods](methods.md) · [Full results](summary.json) · [Per-draft grades](screen.csv) · [Original 100-pair audit](../README.md)

| Eligible drafts by source | Initial 100 | Additional 400 | All 500 |
|---|---:|---:|---:|
| Both | 62 | 242 | 304 |
| Wordy assistant only | 23 | 87 | 110 |
| Light formal only | 8 | 49 | 57 |
| Neither | 7 | 22 | 29 |

| Recipe | Both reviewers approved | Also passed text checks | Median word edits |
|---|---:|---:|---:|
| Codex wordy assistant | 414 | 414 (82.8%) | 50.0% |
| Gemini light formal | 375 | 361 (72.2%) | 22.8% |

The recipe gap narrowed from 15 percentage points in the initial sample to 9.5 points on the remaining 400. The pooled gap was 10.6 points. The prompt changes with the service, so this result is specific to these recipes.

All 1,000 draft hashes and the initial 200 draft assessments matched the frozen pilot. Each service graded every draft, including its own output. The reviewers disagreed on 162 drafts. We used the stricter rule of requiring two passes. Eligibility measures fidelity and the amount of editing. Neither human preference nor detector performance was measured.

## Counterfactual results

Of the 342 families that passed both draft checks from the first reviewer, the editor proposed 313 factual changes. The span and round-trip checks retained 297. Both services accepted 145. Of those, 11 were excluded after context inspection, two had recent source revisions and nine lacked two fully eligible drafts. **123 counterfactual families remained.** These counts describe successive checks and overlap with draft eligibility.

The [training preview](training.json) assigns 181 sources to supervised rewriting and 121 separate sources to factual preferences. Two more valid counterfactuals are in reserve. Each preference family contributes two rows to each of two alternative datasets, for 242 rows per arm. Both arms start with the same 60 original and 61 changed facts. The reversal arm presents the opposite fact on the second row of each pair. The same two answers trade places. The control keeps the same fact and ranking for both prompts.

For a local walkthrough, open `data/scale/training/examples.html`. Family p461 shows the effect of changing a time interval in lines 23 and 24. Family p302 changes the day of the week in lines 89 and 90. In supervised mode, p414 shows an example of shortening a sentence on line 5. The viewer also displays each complete record. Keep the raw passages local pending source and output rights review. This preview covers factual preferences only. A separate human quality audit and style preference collection remain outstanding.

One second-review verification response omitted p394. A targeted request recovered that verdict alone. The other nine original responses were unchanged. The CLI work used included subscription quotas, with $0 additional spend. No training jobs or detector scans ran.

The 100-source reserve was excluded from all generation and review. The local file `data/scale/full/review.html` shows the original, both drafts and each reviewer's reasons. The raw corpus, model outputs and generated training previews are excluded from Git.
