# Can EcoSlop-9B stand in for Pangram during training?

[Plan](../../reports/review/README.md) · [Script](../../scripts/human_signal.py)

**Status, December 30, 2026: passed, by a hair. 0.751 against a bar of 0.75.** The rule below was committed before any score (`ebea255`).

## Result

| Texts | Count | Human | EcoSlop's Pangram score | Its GPTZero score | Low copying |
|---|---:|---:|---:|---:|---:|
| **Hard drafts, decides** | 89 | 46 | **0.751** | 0.719 | 0.695 |
| Three passes, test drafts | 40 | 20 | 0.647 | 0.640 | 0.620 |
| One pass, test drafts | 40 | 26 | 0.739 | 0.766 | 0.602 |
| Rivals, test drafts | 17 | 7 | 0.957 | 0.829 | 0.886 |

- **It meets the rule, but the evidence is thin.** The 95% range is 0.655 to 0.840, so the true value may well be under the bar.
- **It is not proven better than low copying.** Its lead is 0.056, with a range from -0.080 to 0.206.
- **It helps pick.** Of the 29 texts it liked best, 22 were Human (76%), against 52% overall.
- **Its own pass mark is useless here.** It passes 85 of the 89, and 39 of those were not Human to Pangram. Use its ranking, never its verdict.
- **Its origin score is no guide:** 0.531, close to a coin.

**What this allows:** ranking a draft's rewrites so better candidates go into the next training round. This test ranked across drafts, not among rewrites of one draft, so that use is still to be checked. **What it does not allow:** being the only reward in reinforcement learning. A signal this weak would be gamed. Pangram has to check between rounds.

An unplanned look, not part of the rule: adding the two rankings, EcoSlop and low copying, gives 0.782 on the hard drafts. It needs new labels before anyone relies on it.

The first two scan attempts stopped early, one on a graphics compiler error and one because memory ran low. No result was computed until all 186 texts were scored, each once.

Pangram cannot be used inside training. [EcoSlop-9B](https://huggingface.co/ecogpt/dualdet-v3-9b-MLX-4bit) by [EcoGPT](https://ecogpt.com) runs free on this Mac and was built to predict Pangram 4.1. We are scored on Pangram 4.2, so its maker's own numbers do not settle the question.

## Rule, written before any score

1. **Main set:** the 89 rewrites of hard drafts that Pangram labelled: 46 Human, 11 Mixed, 32 AI. All kept the meaning, and all come from our best copy. Human counts as yes, Mixed and AI as no.
2. **Signal:** EcoSlop's Pangram score, from the maker's 4-bit build `b47af781` and own loader, nothing tuned.
3. **Pass:** an AUC of at least 0.75 on the main set. AUC is how often a Human text scores above one that is not. A coin gets 0.50. Low copying from the draft gets 0.695 on the same texts.
4. **Reported, not deciding:** 95% ranges from resampling whole drafts, the lead over low copying, EcoSlop's two other scores, and three smaller sets from test drafts (three passes 40, one pass 40, rivals 17).
5. **Scored once.** If it fails, low copying is the signal and Pangram decides between rounds.
