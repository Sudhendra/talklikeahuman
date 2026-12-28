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

The 100-source reserve was excluded from all generation and review. The local file `data/scale/full/review.html` shows the original, both drafts and each reviewer's reasons. The raw corpus, model outputs and generated training previews are excluded from Git.
