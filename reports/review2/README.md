# Second look back: teach the fix, not just the pass

December 31, 2026 · [Fix test](../../benchmarks/native/repair.md) · [Script](../../scripts/probe.py) · [First review](../review/README.md) · [Round 1](../../benchmarks/native/round1.md)

**Status: approved December 31, 2026.** The owner approved the 59-file scan and told us to go ahead with the plan. **The scan met both rules:** 19 of 21 stayed Human and 26 of 38 near misses are Human ([results](../../benchmarks/native/repair.md)). The checks below were free. [Final benchmark](../../benchmarks/final/README.md).

## Answer

1. **Our model already sounds human often enough. It loses on small slips.** On the first test 26 of 40 rewrites were labelled Human, and 22 of those failed only on meaning.
2. **Tiny fixes repair the meaning.** Astra changed about 5% of the words and 59 of 60 failed rewrites became faithful. If Pangram still calls the fixed ones Human, that test goes from 4 wins to as many as 25 of 40.
3. **So train the model to write, check and fix inside one request,** with a loss that treats voice and facts separately. We call it write, check, patch.
4. **Do not buy API credits now.** A dollar on the subscription buys about seven times more scans. If we need more, the $65 Professional plan beats API credits.

**The one thing we must know first:** does a fixed rewrite keep its Human label? 59 files are ready, about 184 credits.

## What we got wrong

| Mistake | What it cost |
|---|---|
| **We threw away near misses.** Round 1 kept 181 rewrites that were faithful by luck and dropped 1,754 that sounded human with only one to three errors | Most of our best material |
| **We taught it to play safe.** Rewrites that pass by luck stay closer to the draft. The new copy did too | Faithful went from 5 to 18 of 60, but Pangram flagged 15 of the 18. Wins stayed at 3 |
| **We tested Inkling as a judge without letting it think.** It had to answer yes or no at once | We wrote off a free checker too early |
| **We used EcoSlop as if it were Pangram** | It cleared 5 of the 18, and Pangram agreed on 2 |
| **Our checks were too small** | 60 drafts cannot show a rise from 5% to 15%. That takes about 140 |

What still holds: human-written targets teach the voice, one light pass beats three, and a human-sounding rewrite must never be used as a bad example.

## What we found today

**The errors are changes, not inventions.** Astra listed 7,572 clear errors in 3,141 round 1 rewrites: 92% changed a detail, 6% lost one, 2% added one. A typical rewrite has two. "Hardly any potatoes left" becomes "the potatoes had run out".

**Fixing works, and Inkling can do some of it alone.**

| Who fixes | Knows the errors | Faithful after | Words changed |
|---|---|---:|---:|
| Astra, two rounds | Yes, Astra listed them | 59 of 60 | 5% |
| Inkling, untrained, light thinking | No | 35 of 59 | 13% |
| Inkling, untrained, long thinking | No | 27 of 32, and 28 more ran out of room | 18% |

- **An outside reader agrees.** Two blind Claude reviewers passed 40 of 40 fixed rewrites, and 23 of the 40 originals that Astra had failed. Astra is much stricter than a normal careful reader.
- **Light fixes keep EcoSlop's score,** 9.64 before and 9.48 after on the near misses. Inkling's heavier ones lose more. EcoSlop is a weak guide, so only Pangram settles this.
- **Inkling is still too kind as a judge.** Allowed to think, it agreed with Astra on 51 of 54 faithful rewrites but also passed 27 of 54 changed ones. It can learn from Astra's 3,141 error lists.

**Cooler sampling only trades one goal for the other.** Same best copy, same 60 drafts:

| Temperature | Faithful | Above the EcoSlop cut | Both |
|---|---:|---:|---:|
| 1.0, as used | 5 | 25 | 4 |
| 0.7 | 23 | 11 | 7 |
| 0.4 | 30 | 6 | 3 |

So most slips are random word choices, and the same randomness carries the human voice. Turning it down everywhere kills both. We have to remove it only where the facts are. That is what the method below does.

**Better one-shot writing alone will not get us there.** If the model made 35% fewer slips, which is what the best comparable study got in one round, we would expect at most about 6 wins of 40. Reaching 18 takes about 85% fewer. A second look inside the same request can remove most of them.

## The method: write, check, patch

One request, one final answer. In its hidden thinking the model:

1. **Writes** a rewrite in its human voice.
2. **Checks** it against the draft and lists each slip.
3. **Patches** only those words. That version is the answer.

**The loss covers both goals, in different places:**

```text
loss =  voice    cross-entropy on the first rewrite, skipping its wrong words
      + facts    extra weight on the slip list and on the patched words
      + contrast push the wrong words down and the right ones up, at the same spot
      + anchor   stay close to the starting copy, so the voice does not drift
```

- **Facts are taught only where facts went wrong.** The rest of the text is identical in both versions, so the model cannot confuse a slip with a style.
- **Voice is protected.** No human-sounding rewrite is ever punished as a whole. EcoHuman's author saw the pass rate fall from 84.8% to 51.5% after doing that, on GPTZero.
- **Fewer scans.** Facts can be learned from fixes nobody scanned. Pangram checks a sample and the results.

**Is it new?** The parts are not. Training on small corrections cut made-up objects by 35% in [image descriptions](https://arxiv.org/html/2312.00849), and [word-level losses](https://arxiv.org/html/2410.16509) beat whole-text ones in translation. We found no one combining them with a detector for rewriting. EcoHuman's author tried planning before writing, and it barely helped facts. Checking after writing is a different step, but untested.

**It changes one rule.** The protocol asks for a one-pass rewriter. This is still one request, one answer, no retries and no outside feedback, but the model gets a hidden second look. We would report results with and without it.

## What others show

- **Nobody has solved this.** Under our rules the rivals won 1, 2 and 4 of 40. Abacus tested three small open models on 100 drafts: 12% to 16% were human and faithful.
- **EcoHuman-1 uses gates, not a blended score.** A rewrite is rewarded only if it passes the detector and the facts. Its last reinforcement step did not improve the joint result: 70.0% before, 66.7% after, on 30 texts.
- **Blended scores get gamed.** In [StealthRL](https://arxiv.org/abs/2602.08934) computed similarity stayed at 0.90 while judged similarity fell to 2.64 of 5, against 4.06 for a plain paraphrase. (Corrected January 2, 2027: we had quoted a score that is not in the paper.)
- **Reinforcement learning comes last.** At a 5% win rate, only about a third of groups of eight contain a single winner to learn from.
- **Pangram 4.2 is harder on our drafter.** It misses 2.2% of Astra's text, down from 7.1% in 4.1.

Most of these figures are makers testing their own models.

## API or subscription?

A 250-word text costs 3 credits on either route.

| What you pay | Scans of 250 words | Who uploads |
|---|---:|---|
| $20 of API credit | 133, or 166 in bulk | Automatic |
| $20 a month, Individual | 1,000, plus $10 of API credit (66 to 83 scans) | You, 100 files at a time |
| $65 a month, Professional | 5,000, plus $200 of API credit (1,333 to 1,666 scans) | Both |

- **Per dollar:** about 7 to 8 scans by API, 50 on Individual, 77 on Professional.
- **What the API adds** is automation and a score for each part of the text, not volume. That matters for reinforcement learning, which we are not ready for.
- **You may already have some.** Individual plans past their trial include $10 of API credit a month.
- **The terms are unclear for our use.** They bar scripts on the website. They do not mention training a rewriter, for or against. Ask info@pangram.com before building on the API.

Prices are from [Pangram's pricing page](https://www.pangram.com/pricing) on December 31, 2026, before tax.

## Plan to January 7

| When | What | Go on only if |
|---|---|---|
| Dec 31 | Scan the 59 fixed rewrites, 184 credits | At least 15 of 21 stay Human, and 19 of 38 near misses are Human |
| Jan 1 | Fix about 400 near misses, one per draft. Freeze the settings | At least 300 pass Astra twice |
| Jan 2 | Train for free. Compare one-shot against write, check, patch on 140 new drafts | Faithful at least doubles and EcoSlop does not fall |
| Jan 3 | Second round, on the new model's own slips | It beats the first round |
| Jan 4 | Test on 40 new drafts, then scan the faithful ones, about 100 credits | 18 of 40 |
| Jan 5 | Write every final rewrite: Original30 plus 60 new drafts, against EcoHuman-1 | |
| Jan 6 | Spare. Free access ends January 7, with no hour given | |

- **Credits:** 1,258 left. This uses about 600.
- **Astra's weekly limit is the tight spot.** We were at 67% with our own stop at 70%. The fixes need about 10% more, so the owner raised the stop to 85% on December 31. Paid credits start only at 100%. The limit resets January 5, and Gemini returns January 2 as a second reader.
- **If the first scan fails,** Astra's hand shows in the fixes. Then our own model writes them, and we scan a smaller sample before training.
- **Odds, my judgment:** about one in three of 18 of 40 by January 7, if the first scan passes. Under one in ten with one-shot writing alone.
- **Email Fireworks support now** about downloading the weights. Without them the model is only usable while Fireworks hosts it.
