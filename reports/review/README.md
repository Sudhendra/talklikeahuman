# Looking back, and the best way forward

December 30, 2026 · [Rival check script](../../scripts/rivals.py) · [Active protocol](../../docs/original-idea.md)

**Status: proposal.** Nothing here has been trained or scanned. The owner decides.

## Answer

1. **Measure the rivals now, on drafts we have already used.** We set a bar of 18 wins in 40 without knowing what anyone else scores on it.
2. **Then train on meaning, which is the bottleneck.** Teach only from rewrites that passed, build a free meaning judge, and use reinforcement learning if that judge proves itself.
3. **Do not run the preference training (DPO) proposed earlier today.** Its bad examples were never scanned and many probably sound human, so it could teach the model to sound less human.

## Where we stand

A win is a rewrite that Pangram calls fully human and that keeps the meaning.

| What worked | What failed |
|---|---|
| Learning from human originals: 26 of 40 test rewrites labelled Human, from 3 | Keeping the meaning while doing it: 15 of 40 faithful, from 24 |
| One pass over 807 pairs: **8 wins of 40, our best** | Three passes over the same pairs: 11 of 40 faithful, at most 6 wins |
| Astra as a strict meaning judge: 19 of 19 it accepted were right | Cleaner pairs alone: no change, 15 of 40 faithful |
| Free training and sampling runs work reliably | Astra revising itself with Pangram reports: 0 of 34 |
| 46 rewrites of hard drafts that keep the meaning and are labelled Human | 530 credits on 174 easy drafts that told us almost nothing |

**The two biggest mistakes were in the planning.** We scanned easy drafts, where a person had supplied the ideas, after an earlier check had already hinted they would pass. And we never ran a rival, so we could not tell a weak model from a harsh bar.

## The bar is much harder than published scores suggest

**Prose, a commercial rival, gets 7 of 30 under our meaning judge.** Its makers publish 30 rewrites with Pangram 4 labels, and 27 are Human. We had Astra read them exactly as it reads ours.

| Same Astra reading, two votes of three | Human | Kept meaning | Both |
|---|---:|---:|---:|
| Prose, 30 drafts | 27 | 8 | **7 (23%)** |
| Claude Opus 5.5 on the same 30 | 0 | 14 | 0 |
| Our best copy, 40 other drafts | 26 | 10 | **4 (10%)** |

- **This is not a head-to-head.** The Prose drafts are polished Stack Exchange answers, which is our easy kind. Ours were invented by AI. The ranges overlap widely: 12% to 41% against 4% to 23%.
- **Astra is stricter than our blind reviewers.** By their count our copy has 15 faithful and 8 wins. Any comparison must use one judge for everyone.

**EcoGPT shows the same gap.** We recomputed its [HumanizerEval](https://www.humanizereval.com/detectors/pangram/) results text by text (50 AI drafts, Pangram 4.1).

| EcoGPT web app | Of 50 |
|---|---:|
| Labelled Human | 43 |
| Human, and the judges found the facts consistent | 43 |
| Same, and meaning scored 80 or more | 37 |
| Same as the second row, and nothing unsupported added | 1 |

Our rule fails a rewrite that clearly adds a claim, so EcoGPT could score far below 43 with us. That benchmark is run by StealthGPT, a competitor in it, and its additions check fails nearly every tool. It is a reason to measure, not a result.

## What the strongest models did

| Model | Recipe | What it teaches us |
|---|---|---|
| [EcoHuman-1](https://github.com/kbdevs/research/tree/HEAD/papers/humanizer-detection-coevolution), 122.6B | 1,997 clean pairs, preference rounds, weight averaging, then 38 steps of reinforcement learning on 1,336 rewrites | Small, clean and gated. Never using a human-sounding rewrite as a bad example gave +24 points. Stacked preference rounds cut fact accuracy to 53% |
| [Smaug-Humanizer](https://blog.abacus.ai/blog/2026/10/26/smaug-humanizer-an-open-weight-12b-humanizer), 12B | 3,676 filtered pairs, then 200 steps | Clean pairs gave most of the gain. Without a fact check, reinforcement learning lost facts. At 400 steps rewrites got worse |
| [humanizer](https://huggingface.co/jialinyyzz/humanizer), 12B | 28,598 pairs, 3,918 preferences, 500 steps | Rewarded meaning and low copying, with no detector at all |
| [Prose](https://labs.slashy.com/prose), 27B | 250,000 human samples, distillation, then about 3,500 prompts | The most data, and still 8 of 30 on meaning here |

- **All four finish with reinforcement learning,** and at least three of them score meaning or facts in it. We have not tried it.
- **Published numbers do not transfer.** In [Abacus's own test](https://huggingface.co/abacusai/Smaug-Humanizer-Dial), its model was human and faithful on 16% of 100 drafts, and the third model above on 12%.
- **Model size may limit us.** EcoHuman's author got 58% to 60% on facts from models with 3B active parameters and 84% to 88% from the 122.6B one. Inkling has 17B active. All of these are the makers' own figures.

## The head-to-head

**Round 1, now.** Use the 40 drafts from our first test (n01 to n40). They are already spent for judging our own models, so nothing is lost.

| Contender | How | Note |
|---|---|---|
| The untouched draft | Scan it | Shows which drafts pass with no help. We have never checked |
| Our best copy | Already done | 8 wins |
| EcoGPT web app | The owner pastes 40 drafts by hand | The closest free route to EcoHuman-1. Its paper says the site served that model in December, but the site does not name it. The [terms](https://eco.ai/legal/terms) bar automated collection. The daily allowance is unknown |
| EcoHuman Mini 14B | Runs on this Mac, 8.3 GB | A smaller model, reported under its own name |
| humanizer 12B | Runs on this Mac, 7.6 GB | Open weights |

- **Left out:** StealthGPT, whose [terms](https://www.stealthgpt.ai/tos) bar benchmarking without permission. Prose has a waitlist, so we use its public test instead. EcoHuman-1's own weights need far more memory than this Mac has, and renting would break the $0 rule.
- **Same rules for all:** one rewrite per draft, the maker's recommended settings, no retries, mixed under neutral codes, one meaning judge, the same Pangram version. Report Human, faithful, and both.
- **Cheaper scanning:** judge meaning first and scan only what passes, since the rest cannot win. That gives each rival's wins, not its overall Human rate.

**Final, once the model is frozen.** Original30 plus 60 new drafts, for our model, EcoGPT web and the best local rival. Original30 alone is too small: if we truly win 45% and a rival 20%, 30 drafts would show a clear difference 44% of the time, and 90 drafts 94%.

## The training recipe

1. **Judge.** Train GLM 5.3 Flash, also free until January 7, on the 3,780 rewrites Astra has already judged. Test it on drafts it has not seen. It must be right on at least 85% of what it accepts.
2. **Human signal.** Check whether [EcoSlop-9B](https://huggingface.co/ecogpt/dualdet-v3-9b-MLX-4bit), a local model built to predict Pangram 4.1, agrees with labels we already hold. It must reach an AUC of 0.75 on hard drafts. Low copying alone gets 0.69. If it fails, use low copying as the signal and let Pangram decide between rounds.
3. **Learn from passes only.** Write about 1,000 new hard drafts, spread evenly over the ten kinds. The model writes eight versions of each. Keep those that pass the judge and the human signal, mix in human-written targets, and train one light pass. No bad examples, so nothing human-sounding is punished.
4. **Reinforcement learning,** only if steps 1 and 2 both pass. Meaning is a gate, not a bonus. Rewrites that sound human but change the meaning are left out rather than punished. Stay close to the step 3 model and stop by 200 steps.
5. **Test** on 40 new drafts. 18 wins stays the target. Round 1 adds the comparison that matters: the rivals' wins under the same rules.

**Why not more pairs?** Cleaning them cut the errors from 150 to 22, and the model kept the meaning no more often. Opinion, review, email and personal pieces are weakest, with 2 Human of 20 scanned, so the new drafts must cover them.

## Time, credits and odds

| When | What | Credits, estimated |
|---|---|---:|
| Dec 30 to 31 | Round 1. Train and test the judge | 270 |
| Jan 1 to 2 | New drafts, then learning from passes | 150 |
| Jan 3 to 4 | Reinforcement learning, if it qualifies | 150 |
| Jan 5 | Test on 40 new drafts | 120 |
| Jan 6 | Freeze, then the final | 450 |
| Jan 7 | Spare. Fireworks gives no closing hour | |
| | **Total, of 1,535 left** | **1,140** |

- **Odds, my judgment:** about one in four of reaching 18 of 40 by January 7. Beating EcoGPT cannot be estimated until round 1.
- **Ask early for the weights.** Fireworks says downloads need [an email to support](https://docs.fireworks.ai/fine-tuning/deploying-loras). Free sampling also ends with the free runs, so every final rewrite must be written before then.
- **Rules to respect:** [Pangram's terms](https://www.pangram.com/terms-of-service) bar outside tools, so uploads stay manual. EcoHuman models are for noncommercial research with credit to [EcoGPT](https://ecogpt.com).

## What would change this plan

- **EcoGPT scores well above 18 of 40:** the limit is probably our model or recipe, and matching it by January 7 is unlikely.
- **Rivals score below 8:** our copy already leads under our rules, and the question becomes whether the rules are stricter than the owner wants.
- **Many untouched drafts pass:** the test itself is too easy and needs harder drafts.
