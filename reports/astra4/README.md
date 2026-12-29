# Astra 6.3 High with iterative Pangram feedback

[Protocol](../../docs/original-idea.md) · [Briefs and workflow](../../benchmarks/astra4/README.md) · [Summary](summary.json) · [Round statistics](rounds.json)

**No faithful conversions in either group.** All four originals, all twelve revisions guided by detector reports and all four matched control endpoints scored 100% AI on Pangram 4.2. This percentage is the share of the passage labeled AI. No model was trained. The supervised and contrastive previews are empty.

| Group and round | Scans | 100% Human | Faithful by blind model review | Median word edit distance from original |
|---|---:|---:|---:|---:|
| Original | 4 | 0/4 | — | — |
| Feedback 1 | 4 | 0/4 | 3/4 | 55.33% |
| Feedback 2 | 4 | 0/4 | 4/4 | 47.99% |
| Feedback 3 | 4 | 0/4 | 2/4 | 58.76% |
| Control 1 | 0 | Unknown | 4/4 | 53.08% |
| Control 2 | 0 | Unknown | 4/4 | 43.27% |
| Control 3 | 4 | 0/4 | 3/4 | 48.68% |

## Interpretation

The second round is informative. All four rewrites passed the independent meaning check and each still scored entirely AI. Substantial rewriting occurred in both groups. The [word distance](../../scripts/compare_generators.py) counts insertions, deletions and substitutions relative to the longer word sequence. It measures how much text changed, not whether it improved.

The feedback was identical at every step. The entire passage was labeled AI, with no narrower region distinguished in the feedback we supplied. The control knew the goal and received no scores. We found no benefit from adding the report in this setup. Four distinct drafts, each revised repeatedly, give only four paired outcomes. This pilot cannot establish that Astra always fails, or that reference writing is necessary.

## What we tested

- The four original passages were a camera explanation, an opinion column, a fictional studio update and overnight train advice. All were generated from briefs alone. No articles, tweets, forum pairs or frozen test inputs were supplied to Astra.
- Each of seven calls used the same Astra model with high reasoning effort. Each call batched four tasks. Each round used a fresh context containing the original and the most recent version. The feedback group also received the prior report's version, percentages and full-text scope. We did not replay an uninterrupted chat or give Astra control of a browser. All 24 revisions are saved locally.
- One independent Claude Opus 5.5 review received 24 shuffled original and candidate pairs with prewritten claim reminders. It saw no detector results, group labels or round numbers. All were judged readable. The reviewer flagged two fan explanations for treating a possible visual effect as given, one train rewrite for changing who is spared rummaging noise, and one control column for moving an event between concert cycles. The fan judgments are debatable. These are model judgments without human adjudication. Even accepting all 24 as faithful would leave both joint scores at zero.
- The browser upload picker stalled, so we used Pangram's text editor. We matched submission fingerprints against the local files. Each check used three included credits. Twenty checks used 60 credits, leaving 135. No API charges, purchases or Fireworks jobs. All four families remain development-only.

## Decision

Do not scale this procedure or start student training. The most informative follow-up is a single reproduction of a previously successful interaction using its exact prompt sequence, context and feedback format if available. Compare it with this pilot before expanding. That addresses the gap between a continuing conversation and the fixed, batched prompts used here.
