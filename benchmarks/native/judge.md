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

## Practice result, and what is fixed for the final set

| 120 practice rewrites | Astra |
|---|---:|
| Passed with at least 2 of 3 votes | 30, of which reviewers passed 27 (90%) |
| Share of the 42 faithful ones found | 64% |
| Picks the faithful one from the same draft | 47 of 54 (87%) |
| Same answer all three times | 107 of 120 |

The prompt was the first one written and was not changed. **Fixed now for the final set:** the same prompt, three readings, at least two votes. When two rewrites have equal votes, the one with fewer clear differences wins, then the one with fewer slight ones.

## Final result, December 30, 2026

**Passed. Astra can judge meaning well enough to train on.**

| 80 rewrites it was not tuned on | Needed | Astra |
|---|---:|---:|
| Rewrites it passed that the reviewers also passed | 70% | 19 of 19 |
| Share of the reviewers' 30 faithful ones it found | 50% | 63% |
| Same draft, picks the faithful one | 17 of 22 | 21.5 of 22 (one tie) |

- **It is strict.** It missed 11 of the 30 faithful rewrites. For training that is the safer mistake.
- **One reading is nearly as good as three.** Single readings passed 16, 18 and 19 rewrites, and 16, 18 and 18 of those were right.
- **No peeking.** All 150 call logs show one question and one answer, with no command run and no answer file opened.
- **Cost:** about 1% of the weekly Codex plan for 600 readings, no paid credits.
- **Limit of the evidence.** The answers come from Claude reviewers, not people, so this shows two different AI judges agreeing.

## The risk this exposes

Rewrites that keep the meaning may sound less human. Among the first-pass copy's 40 rewrites, all scanned earlier, Pangram labelled Human:

| Astra's verdict | Labelled Human |
|---|---:|
| Kept the meaning | 4 of 10 |
| Did not | 22 of 30 |

The numbers are small, and the reviewers' own verdicts show a weaker gap (9 of 15 against 17 of 25). Still, training on meaning alone could pull the model back toward AI-sounding text. The preferred versions should pass both checks, not one.

## Proposed training, approved by the owner on December 30, 2026

1. The first-pass copy writes several versions of about 400 training drafts, free, inside an active run.
2. Astra marks which keep the meaning.
3. The owner scans about 200 of those that do, roughly 640 of the 2,361 credits. Only versions labelled Human are used as good examples.
4. Preference training (DPO) from the first-pass copy: the good version over a version of the same draft that changed the meaning.
5. Same test as before on 40 new drafts, with 18 wins needed.

Without step 3 it costs no credits, but the risk above goes unchecked until the final test.

[Rules and progress](prefer.md)
