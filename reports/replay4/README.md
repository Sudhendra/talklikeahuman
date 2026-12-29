# Historical replay and Astra 6.3 xhigh

[Protocol and sources](../../benchmarks/replay4/README.md) · [Per-scan results](scores.csv) · [Earlier four-draft pilot](../astra4/README.md)

## A · Three unchanged documents

| Document | 4.1 human share | 4.2 human share | 4.2 AI share |
|---|---:|---:|---:|
| A1 · Technical follow-up | 100% | 47% | 53% |
| A2 · Project launch | 100% | 11% | 89% |
| A3 · Revised launch | 100% | 0% | 100% |

The original strings matched the text displayed in the three saved 4.1 reports after whitespace normalization. Each string was submitted unchanged in the browser and each new report showed 4.2. None retained a full human label. Percentages describe how much of a document received each label. These results establish that the service's verdict changed on the same writing. They cannot isolate a particular change inside Pangram or estimate a general pass rate. All three were selected successes from the same project.

## B · Same draft with and without conversation history

One new museum guide scored 100% human before any feedback. It was excluded from the conversion denominator. The engineering, science and sports drafts each scored 100% AI. All 18 subsequent revisions also scored 100% AI. Every Phase B report carried the short-text warning. The headings were “Possibly AI” or “Possibly human” even where the coverage was 100%.

Each draft had its own Astra 6.3 xhigh session. The continuing track resumed the original session each time. The isolated track used a fresh session each time. Both saw the same instructions, fact notes and original, plus their respective latest version and Pangram feedback including highlighted spans and confidence. Session IDs, effort settings and feedback inputs were checked against the run logs.

| Session strategy | Faithful conversions by round 1 / 2 / 3 | Faithful revisions | Median final word edit distance |
|---|---|---:|---:|
| Continuing | 0/3 · 0/3 · 0/3 | 9/9 | 73.3% |
| Fresh | 0/3 · 0/3 · 0/3 | 9/9 | 75.3% |

Claude Opus 5.5 reviewed all 18 shuffled pairs without seeing scores, session types or round numbers. It judged each faithful and readable. This is a single model's assessment. [Edit distance](../../scripts/compare_generators.py) measures token insertions, deletions and substitutions relative to the longer sequence. Reordering material can produce high distances.

Only three independent draft pairs entered revision. Conversation history gave no observed benefit here. The design cannot resolve whether feedback helps compared with no feedback. For any replication, use documents comparable in length to the historical reports and check the detector's confidence. Keep these cases development-only. There were no qualifying targets for training.

## Accounting

The 25 checks used 31 included credits (9 historical, 4 initial, 18 revisions), leaving 104 from 135. No additional purchases, metered API requests or training jobs. The public CSV reports the word count displayed in each completed report. Billing reflects actual balance changes.
