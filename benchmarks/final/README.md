# The final benchmark

[Plan](../../reports/review3/README.md) · [Earlier race](../race/README.md) · [Original30](../original30/README.md)

**Status, January 2, 2027: design, changed once before any draft or answer exists.** The drafts are made and locked before the final model is chosen. Changes after that are listed here with a reason.

**Changed January 2, 2027, proposed in the [third review](../../reports/review3/README.md):**

- **Meaning is decided by Gemini and Claude, and both must agree.** It was two of three with Astra. Astra marks our training, so its verdict would favour us and is now shown on its own.
- **A second, looser meaning rule,** because results for the same texts swing widely with the rule.
- **Fewer long drafts,** 15 instead of 30, and fewer scans of untouched drafts and of the plain prompt, to fit the credits we have.
- **A race against paid tools on public data,** as a separate result.
- **Fingerprints published before the first scan.**
- **Ten untouched drafts scanned instead of 30,** proposed after the scan of January 2, to pay for a look at our final answers before the model is locked.

## The question

Given one AI draft and one try, how often does each model return a text that Pangram calls 100% human **and** that still says the same thing?

## Drafts: 130

| Set | Drafts | Why |
|---|---:|---|
| Original30 | 30 | Frozen December 28 and never used for training or choosing |
| New drafts | 100 | 30 texts cannot separate close models |

The 100 new ones, ten in each of our ten kinds of writing:

- **Four writers, 25 each:** Astra, Claude, Gemini and one open model. Our practice drafts come from Astra, Gemini and an open model, so Claude's 25 show how it does on an AI it never practised on. The open model here is a different one.
- **Length:** 85 of about 250 words and 15 of 400 to 600. We have never tested long ones.
- **Harder facts:** at least 30 carry several numbers, dates, names or a quotation.
- **No shared topics** with any training or test brief, by the same check as before.

## Who runs

| Contender | How |
|---|---|
| Ours, write, check, patch | One request, hidden second look |
| Ours, one shot | The same model with thinking off, so the gain from the second look is visible |
| [EcoHuman-1](https://huggingface.co/ecogpt/humanizer-v195b-nvfp4) by [EcoGPT](https://ecogpt.com) | Its maker's prompt and settings |
| [humanizer](https://huggingface.co/jialinyyzz/humanizer) and [Smaug-Humanizer](https://huggingface.co/abacusai/Smaug-Humanizer) | Their makers' prompts and settings |
| A plain prompt to a frontier model | Shows what training adds |

**One output per draft, no retries.** An empty or cut-off answer is a miss. Paid tools stay out unless their terms allow it. StealthGPT's do not.

## Judging

1. **Meaning first, by two readers who never trained our model: Gemini and Claude.** Each reads every rewrite once, mixed under neutral codes. Both must pass it. Astra reads them too, and its verdict is reported separately.
   - **Strict rule, the main result:** no clear change of any kind.
   - **Loose rule:** no fact altered, added or lost that would matter to the reader.
2. **Then Pangram,** the same version for everyone, as close together in time as uploads allow. Every rewrite that passes the strict rule is scanned. On Original30, ours and EcoHuman-1 are also scanned where only the loose rule is passed. For the plain prompt, 10 random faithful rewrites are scanned. A win needs 100%, and 99% is a miss.
3. **Draft check:** 10 random untouched drafts are scanned, to show how many Pangram already calls Human.
4. **The owner reads 30 rewrites blind,** ours and the best rival's, and says which one they would send.

## What we report

- **Main number:** wins of 130 for each model, with a 95% range.
- **Claim of best:** only if our strict wins beat the best rival's on the same drafts with a two-sided sign test below 0.05, and we also lead EcoHuman-1 under the loose rule on Original30. Otherwise we say it is too close.
- **Also:** wins under the loose rule on Original30, Human and meaning kept for every scanned rewrite, verdicts by Astra alone, results by writer, kind and length, share of wording copied, and rewrites that read badly.
- **Every failure stays in.** Drafts, rewrites, verdicts and scripts are published with the result.

130 drafts are enough to separate 25% from 10% about nine times in ten.

## Against paid tools, on public data

[HumanizerBench](https://github.com/HumanizerBench/humanizerbench) published 30 drafts on January 1, 2027, with the answers of 21 tools and their Pangram 4.2 results, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). WriteHuman runs it and competes in it.

- We check its drafts for overlap with our training data, write one answer to each, and judge every tool's published answers with our own two readers and both rules.
- We pay only for scans of our own 30 answers, about 100 credits. They wait until the final is paid for.
- We use its data with credit, not its ranking or its name as an endorsement. StealthGPT's rows stay out, because its terms do not allow this use.
- The drafts were public before our answers, so this is a side result, never the main one.

[HumanizerEval](https://www.humanizereval.com/submit/) needs our model behind an API and is run by StealthGPT, a competitor. It comes later, if at all, and needs the owner's approval.

## Cost and timing

- **Our rewrites must be written before January 7,** while Fireworks is free. The judging can come later.
- **Pangram:** about 615 credits. Roughly 285 for ours, 195 for three rivals, 65 for the loose rule, 35 for the plain prompt and 35 for untouched drafts. Based on ours keeping the meaning 65% of the time and the rivals 8% to 25%.
- **Rivals:** a rented GPU for about an hour, about $3 from the RunPod balance. The earlier $8 approval was for the first race only, so this needs a new yes.
