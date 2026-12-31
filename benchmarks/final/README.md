# The final benchmark

[Plan](../../reports/review2/README.md) · [Earlier race](../race/README.md) · [Original30](../original30/README.md)

**Status, December 31, 2026: design, written before the new model exists.** The drafts are made and locked before the final model is chosen. Changes after that are listed here with a reason.

## The question

Given one AI draft and one try, how often does each model return a text that Pangram calls 100% human **and** that still says the same thing?

## Drafts: 130

| Set | Drafts | Why |
|---|---:|---|
| Original30 | 30 | Frozen December 28 and never used for training or choosing |
| New drafts | 100 | 30 texts cannot separate close models |

The 100 new ones, ten in each of our ten kinds of writing:

- **Four writers, 25 each:** Astra, Claude, Gemini and one open model. Our training drafts for this method all come from Astra, so 75 of the 100 test whether it works on other AIs.
- **Length:** 70 of about 250 words and 30 of 400 to 600. We have never tested long ones.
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

1. **Meaning first, by three readers from different families:** Astra, Gemini and Claude. Each reads every rewrite once, mixed under neutral codes, and two of three decide. Astra helped train our model, so its view alone would favour us.
2. **Then Pangram,** the same version for everyone. Only rewrites that kept the meaning are scanned, since the rest cannot win. A win needs 100%, and 99% is a miss.
3. **Draft check:** every draft that someone wins on is scanned untouched. Wins on drafts Pangram already calls Human are shown apart.
4. **The owner reads 30 rewrites blind,** ours and the best rival's, and says which one they would send.

## What we report

- **Main number:** wins of 130 for each model, with a 95% range.
- **Claim of best:** only if our wins beat the best rival's on the same drafts with a two-sided sign test below 0.05. Otherwise we say it is too close.
- **Also:** Human and meaning kept for every scanned rewrite, strict wins by Astra alone, results by writer, kind and length, share of wording copied, and rewrites that read badly.
- **Every failure stays in.** Drafts, rewrites, verdicts and scripts are published with the result.

130 drafts are enough to separate 25% from 10% about nine times in ten.

## A second, outside test

[HumanizerEval](https://www.humanizereval.com/submit/) runs any submitted humanizer on 50 fixed drafts with seven detectors and publishes every pair. StealthGPT runs it and competes in it, and it needs our model behind an API. So it comes after the weights are downloaded, needs the owner's approval, and is reported as an outside view, not as our main result. It also shows whether we only learned to please Pangram.

## Cost and timing

- **Our rewrites must be written before January 7,** while Fireworks is free. The judging can come later.
- **Pangram:** about 750 credits. Roughly 230 for ours, 300 for three rivals and 200 for untouched drafts.
- **Rivals:** a rented GPU for about an hour, about $3 from the RunPod balance. The earlier $8 approval was for the first race only, so this needs a new yes.
