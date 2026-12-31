# Can EcoSlop-9B stand in for Pangram during training?

[Plan](../../reports/review/README.md) · [Script](../../scripts/human_signal.py)

**Status, December 30, 2026: rule frozen, not scored.**

Pangram cannot be used inside training. [EcoSlop-9B](https://huggingface.co/ecogpt/dualdet-v3-9b-MLX-4bit) by [EcoGPT](https://ecogpt.com) runs free on this Mac and was built to predict Pangram 4.1. We are scored on Pangram 4.2, so its maker's own numbers do not settle the question.

## Rule, written before any score

1. **Main set:** the 89 rewrites of hard drafts that Pangram labelled: 46 Human, 11 Mixed, 32 AI. All kept the meaning, and all come from our best copy. Human counts as yes, Mixed and AI as no.
2. **Signal:** EcoSlop's Pangram score, from the maker's 4-bit build `b47af781` and own loader, nothing tuned.
3. **Pass:** an AUC of at least 0.75 on the main set. AUC is how often a Human text scores above one that is not. A coin gets 0.50. Low copying from the draft gets 0.695 on the same texts.
4. **Reported, not deciding:** 95% ranges from resampling whole drafts, the lead over low copying, EcoSlop's two other scores, and three smaller sets from test drafts (three passes 40, one pass 40, rivals 17).
5. **Scored once.** If it fails, low copying is the signal and Pangram decides between rounds.
