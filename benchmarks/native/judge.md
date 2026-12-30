# Can Astra judge meaning?

[Why](tight.md) · [Script](../../scripts/native_judge.py)

Cleaner training pairs did not make the model keep meaning more often. The owner approved the next idea: let the model write several versions of a draft and train it to prefer the ones that keep the meaning. That needs a judge that can run thousands of times. This page tests whether Astra 6.3 can be that judge. No training starts until the owner has seen the result.

## Test, written December 30, 2026, before Astra judged anything

- **Answers to compare with:** verdicts blind Claude reviewers already gave. Astra never sees them. Claude's verdicts are used only to grade the judge, never as training labels.
- **Practice set:** the 120 rewrites of the first 40 test drafts. The prompt and the number of votes needed are settled here.
- **Final set:** the 80 rewrites of the 40 newer drafts. Scored once, after the prompt and votes are fixed.
- **Method:** Astra reads each rewrite three separate times, lists every difference, and votes faithful or not.

**Astra passes only if all three hold on the final set:**

| Check | Needed | For scale |
|---|---:|---|
| Rewrites it passes that the reviewers also passed | 70% | Guessing gets 38%. Two sets of reviewers agreed 77% of the time on the same measure |
| Share of the reviewers' faithful rewrites it finds | 50% | |
| Same draft, one faithful and one not: picks the faithful one | 75% (17 of 22) | Guessing gets 50% |

The third check matters most, because that comparison is what the model would be trained on. If Astra fails, stop and tell the owner.

**The answers are not perfect.** Two reviewer teams judged the same 80 rewrites and disagreed on 8, always with the second team stricter.
