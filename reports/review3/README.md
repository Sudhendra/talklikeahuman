# Third look back: stop pasting, start marking

January 2, 2027 · [First review](../review/README.md) · [Second review](../review2/README.md) · [First one-model run](../../benchmarks/native/one.md) · [Second one-model run](../../benchmarks/native/voice.md) · [Final benchmark](../../benchmarks/final/README.md)

**Status: approved January 2, 2027, then scanned, then revised the same day.** The [first scan](../../benchmarks/native/voice.md#scan-result) came back worse than predicted, so the answer, the value table, the plan, the credits and the odds below are new. The owner approved the revision the same day, with the [writer run](../../benchmarks/native/red.md) as its first step. The evidence sections are as first written, except where they say otherwise.

## Answer

1. **We were not closer than we thought.** The first version said our last one-model run may win about 11 of 60. Measured, 3 of its 24 scanned faithful answers were Human, so it is about 4 or 5 of 60, with 2 to 10 possible. The model it started from won 3.
2. **The first try loses most of the label.** 18 of 24 first tries had already missed before any fix. The fixes lost 3 more.
3. **So train the writer first, alone.** Start from the best copy and reward tries with fewer mistakes and less copied wording. Its answers are short, so this is fast and needs no new examples.
4. **Then scan 36 first tries.** That tests the main idea, that copying less brings the label back, before we spend time on the fixes.
5. **Only then train the fixes.**

## What we got wrong

| Mistake | What it cost |
|---|---|
| **We used EcoSlop's cut as pass or fail.** On 291 labelled rewrites, Pangram called 49% of those below the cut Human, and 69% of those above | Three days of steering by a weak ruler. It also hid what we could only learn from scans |
| **We said the writer was the limit,** because only one in three first tries cleared that cut | Right for the wrong reason. Pangram labelled 26 of 40 plain first tries of the best copy Human, but only 6 of 24 from the latest model |
| **We taught a way of fixing that pastes.** Our 292 examples came from untrained Inkling | Our models' final answers copy 28% of their wording. The best copy alone copies 15% |
| **We scanned the one-model runs too late** | The second one wins about 3 of 40, far less than we predicted |
| **We judged cooler sampling by the same cut** | Little. Read again, it also copies, and is worth about 8 wins of 60 |
| **We quoted a StealthRL score that is not in the paper** | Corrected in both earlier reports |

## Every run, read again

60 held-out drafts each. Faithful is measured by Astra, two votes. **Expected wins come from a predictor fitted on our labels. They are not scans, and can be off by five or more either way.**

| What wrote it | Wording copied | Faithful | Expected wins |
|---|---:|---:|---:|
| Best copy, one shot | 15% | 5 | 3 |
| Same, temperature 0.7 | 27% | 23 | 8 |
| Same, temperature 0.4 | 34% | 30 | 5 |
| Write, check, patch run | 25% | 18 | 7 |
| First one-model run | 28% | 34 | 11 |
| Second one-model run | 28% | 36 | 11 |
| Two models, two checks | 22% | 38 | 15 |

**After the scan:** the second one-model run is worth about 4 or 5 of 60, not 11. The other rows come from the same predictor and are probably too high as well.

**How far to trust the predictor.** It uses EcoSlop, five measures of closeness to the draft and the kind of writing. On drafts it has not seen it ranks a Human text above another 70% of the time, and EcoSlop alone 64%. Its lowest fifth was predicted 25% Human and came out 34%, its highest 85% and 77%. But it misses badly on a group it has never seen: it expected 14 Human of our 40 plain first tries, and Pangram said 26. It has only 38 labels for texts that copy as much as our latest models do.

## Two facts that open a way out

**1. Fixes do not have to paste.**

| Who fixes | New wording taken from the draft | Copied before | Copied after |
|---|---:|---:|---:|
| Astra, 378 texts | 18% | 11.8% | 12.8% |
| Untrained Inkling, the 292 examples we trained on | 49% | 12.7% | 19.8% |
| Our two one-model runs | 61% and 63% | 20.0% and 16.7% | 28.3% and 28.2% |

Astra's fixes were faithful after two readings, and 26 of 38 near misses came back Human.

**2. The skill is already in the model, just not reliable.** Two tests on practice drafts, where Astra read several versions of the same thing:

| | Clear mistakes | Faithful | Wording copied |
|---|---:|---:|---:|
| First try, random | 2.2 | 10% | 12.5% |
| First try, best of four | 0.8 | 31% | 12.5% |
| One fix of a first try, random | 1.2 | 28% | 22% |
| One fix, best of four | 0.7 | 54% | 22% |

The first tries had to pass two readings. The fixes were read once, so 54% will shrink. In both, the best version copies no more than a random one. Moving a model toward its own best versions is what reinforcement learning does.

**A warning from the same test:** among fixes of one text, those with fewer mistakes add more of the draft's wording (correlation -0.49). Rewarding meaning alone would walk back into the trap.

## What decides a Pangram label

- **No single cue explains it.** Closeness to the draft, word choice and kind of writing each help a little.
- **Kind matters.** Explainers 84% Human, how-tos 71%, work texts 62%. Emails, reviews, culture and personal pieces are around 40%.
- **Being too predictable hurts, being surprising does not help.** The fifth of texts that the untrained model finds easiest to guess is 31% Human, the next 52%, and the rest about 65%. So this is a warning line, not something to chase.
- **The first try matters a lot.** Eleven drafts were scanned under two different fixes, and 10 got the same label both times.

## The method: red pen training

One model, one request, one answer. It writes, checks and fixes in hidden thinking, as now. What changes is how it learns.

1. **Try many times.** The writer is trained first: four tries for each draft. Then the fixes: four separate fixes of the same first try.
2. **Mark exact words.** Astra lists each clear mistake and quotes the words that are wrong. Plain code marks runs of four or more words lifted from the draft, leaving out names, numbers and quotations.
3. **Blame the step that caused it.** A wrong word is charged to the first try or the swap that wrote it, not to the final copy. Something left out has no wrong words, so its cost is spread over the step.
4. **Compare like with like.** First tries are compared with first tries, and fixes with other fixes of the same text. A good fix is not blamed for a bad start.
5. **Meaning counts most.** A clear mistake costs 1. Ten points of copied wording also cost 1, counted between 5% and 20% for first tries, so never more than 1.5. Fixes are charged only for the copying they add. Names, numbers and quotations are free.
6. **Detectors cannot hand out points.** EcoSlop can only veto: a text far below the starting model's range gets the worst score in its group. Pangram is never in the loop. It is the exam.

**Why this could work where others did not**

- **RL against a detector destroys real passes.** In [one December study](https://github.com/ae-hackathons/recursive-self-humanization) training took its stand-in detectors from 21% to 99% human, while Pangram stayed at 0 of 25.
- **RL with only a fact judge and a copying penalty has helped on a detector it never saw.** The maker of [humanizer](https://huggingface.co/blog/jialinyyzz/llm-judge-grpo-fact-fidelity) reports Originality.ai flags falling from 26 to 11 of 210, with facts slightly better. The author found that only 15% to 18% of the penalty reached the bad sentence, and suggested marking sentences but had not tested it. We mark words.
- **Pass or fail teaches too little at our level.** It separates first tries in 54% of our drafts. Counting mistakes does so in all of them, and in 79% of the groups of fixes.

**Is it new?** Its parts are known. We found nobody who combines word-level blame for meaning and for pasting, separate comparison of writing and fixing, and a detector that can only veto.

### Free checks already done

- **Astra can point.** On 60 rewrites it quoted the exact wrong words for 169 of 169 clear mistakes, and its verdict matched our two-vote label on 56.
- **Speed is enough, not generous.** Nine batches sent together were scored in 52 to 75 seconds. 96 fixes took 12 minutes to write and Astra read 119 texts in 97 seconds. I expect about 15 minutes per update, so 60 updates take about 15 hours.
- **Writing can be much faster, tested after approval.** The library sends only 8 requests at once unless told otherwise. In one free session without training, 8 at once wrote 381 and 551 tokens a second and 32 at once wrote 2,236, with nothing refused. 96 at once was refused five times, cut itself back to 4 and averaged 325. At the 32 rate an update would take about 6 minutes instead of 11 to 15, so 60 updates would take about 6 hours. The 32 setting ran for only 23 seconds, so a longer job still has to show that it holds.
- **Astra's weekly plan is at 3%.** Both stages need about 10,000 readings, which I estimate at 25% of it. Our own stop stays at 85%.

## What each part is worth

Revised after the scan. Each row comes on top of the one before and assumes that step works fully.

| | Faithful | Human among them | Wins of 40 | Where the Human rate comes from |
|---|---:|---:|---:|---|
| Today, one model | 61% | 12% | **3** | Measured, 3 of 24 |
| Restart from the best copy, fixes add no copying | 61% | 45% | 11 | Its faithful tries were 46 of 89 Human, lowered for an even mix of kinds |
| The writer copies 8% instead of 14% | 61% | 58% | 14 | Trend over 211 labels, may not be cause |
| A third fewer mistakes in the first try | 72% | 58% | 17 | |
| The check misses a third fewer | 80% | 58% | 19 | |

The mark is 18 of 40. **Every step has to work to reach it.**

### What the new labels say about the plan

- **The predictor ranks well and promises too much.** On the 48 new texts it put a Human one above another 91% of the time, but it expected 16 Human and 9 came. So we use it to compare texts, and no longer to promise wins.
- **Copying is a good lead, not a proven cause.** An even mix of kinds would be about 60% Human at 8% copied and 45% at 15%. But on drafts with both labels, the Human versions copy less in only 23 of 36 (p = 0.13).
- **There is room to improve the writer.** On 419 training drafts a random try has 2.3 clear mistakes. The best of four has 0.9 and copies no more.
- **Keeping the meaning may itself cost the label.** Of our best copy's 40 plain first tries, 4 of 10 faithful ones were Human and 22 of 30 unfaithful ones, with the same copying (p = 0.12). If that is real, it caps what any method here can reach.

## Plan to January 7

| When | What | Go on only if |
|---|---|---|
| **Jan 2** | Build the writer's trainer and prove it on two updates | The reward and the blame land on the right words |
| **Jan 2 to 3** | **Writer only.** Red pen from the best copy on the 938 practice drafts we have: 24 drafts an update, four tries each, up to 60 updates | On the 60 held-out drafts: a quarter fewer mistakes than the best copy, 10% or less copied, at least 57 finished |
| **Jan 3** | **The owner scans 36 first tries,** one per held-out draft, chosen at random among those with at most one clear mistake. About 108 credits | See the rule below |
| **Jan 3 to 4** | **Fixes.** The untouched Inkling really checks the new writer's tries, four times each. We keep the checks that fix the most and paste the least, teach them in one light pass, then up to 40 red pen updates on the fixes | At least 36 of 60 faithful, as now, final answers copy 15% or less instead of 28%, and first tries copy no more than 2 points above the new writer's |
| **Jan 5** | Spare day for a second attempt at the weaker half. The final drafts are written and locked. The owner scans 20 faithful final answers, about 60 credits | |
| **Jan 6** | Lock the best copy and write every final answer | |
| **Jan 7 on** | Judge, scan and race the rivals | |

**The rule for the 36, fixed now.** The best copy would get about half.

| Human | What it means | What we do |
|---|---|---|
| 23 or more | Copying less works. Luck alone would give this 7% of the time | Go on as planned |
| 18 to 22 | Unclear | Go on, and say that the idea is unproven |
| 17 or fewer | No sign that copying less helps | Stop charging for it, and train the fixes from the best copy for meaning only |

If the writer really rises to 65%, it passes 63% of the time.

**How the reward is set.** One clear mistake costs 1, and so do ten points of copied wording, as set out under the method. By our labels ten points of copying may be worth nearly two mistakes. I count it as one, because it is not proven to be a cause. Pangram stays out of training. EcoSlop may only veto a try that falls far below the starting model: none of the 8 scanned texts above its cut was Human.

**When to stop a run:** after 20 updates without fewer mistakes, more copying than at the start, the same openings again and again, or fewer than 57 of 60 answers finished. Then go back to the last good copy.

### Time

| | Writing per update | Everything per update | Whole stage |
|---|---:|---:|---:|
| Writer, 60 updates | about 32,000 tokens | 5 to 6 minutes | 5 to 6 hours |
| Fixes, 40 updates | about 230,000 tokens | 6 to 14 minutes | 4 to 9 hours |

The writer stage is fast even at the old setting of 8 requests at once. The fixes depend on whether 32 at once holds on a long job. The writer run will show that.

**If all this fails,** we enter the best copy we have and say so. The two-model setup, best copy plus two checks by Inkling, is shown as a separate entry. I estimate 5 to 9 wins of 40 for it, and it is not one model.

## Benchmark

The [final benchmark](../../benchmarks/final/README.md) keeps its 130 drafts and one answer per draft. Six changes, made before any final answer exists:

1. **Two judges who never trained the model decide meaning: Gemini and Claude, and both must agree.** Astra marks our training, so its verdict is shown separately.
2. **Two meaning rules, fixed now.** Strict: no clear change. Loose: no fact altered, added or lost that matters to the reader. On the same 50 texts EcoHuman-1 gets anywhere from 2% to 86% depending on the rule, so one rule alone would mislead.
3. **A free race against 20 paid tools.** [HumanizerBench](https://github.com/HumanizerBench/humanizerbench) published 30 drafts, every tool's answers and their Pangram 4.2 results on January 1, under CC BY 4.0. We write our 30 answers, judge all tools the same way, and pay only for our own scans. WriteHuman runs that site and competes in it, so we use its data and not its ranking. StealthGPT's rows stay out.
4. **Proof before results.** We publish fingerprints of the drafts, prompts and scoring code before the first scan.
5. **We claim "best" only if we lead under both meaning rules.** The main claim still needs a clear lead under the strict rule. The loose one covers 30 drafts, so there the lead only has to point the same way.
6. **Ten untouched drafts are scanned instead of 30.** It frees about 65 credits for a look at our final answers before we lock.

**Credits: 789 left.** About 108 for the writer, 60 for the final answers and 615 for the final, which leaves almost nothing. If it runs short, the scans for the loose meaning rule go first. The public race needs about 100 more, so it waits for the plan's next monthly credits.

## The case against this plan

- **Three plans in a row promised more than they delivered.** The last one expected 6 Human final answers and got 3. Trust the gates more than my table.
- **Copying may be a symptom,** and keeping the meaning may cost the label whatever we do. The scan of 36 tests the first. Nothing here fixes the second.
- **Some kinds may be out of reach.** Notices, reviews, emails and opinions gave 0 Human first tries of 14 in this scan. Older labels put them at 39% to 46%, so part of that is this model or luck.
- **Others got little from RL.** EcoHuman's maker saw no gain on all gates together, 70% before and 67% after. Our start is weaker, so there is more to gain, but that is a hope.
- **Astra is both teacher and marker.** The model may learn Astra's taste. That is why other judges decide the final.
- **RL can narrow a voice.** Training on its own answers has raised copying every time. The stop rules watch for it.
- **Time is short.** Fireworks says free through January 7 and gives no hour.

**My odds, a judgment, lowered after the scan:**

| | Before | Now |
|---|---:|---:|
| 18 wins of 40 by January 7 | 1 in 5 | **1 in 10** |
| More wins than every open rival in our final test | 2 in 3 | **2 in 5** |
| A lead big enough to claim "best" | not given | **1 in 5** |
| Better than our current one model | not given | **2 in 3** |

## Two things only the owner can settle

- **The model's use policy.** Inkling's licence is Apache 2.0, but its model card links a [use policy](https://thinkingmachines.ai/model-acceptable-use-policy). It covers the weights and bars content "falsely representing AI-generated outputs as human-generated". That may apply to a humanizer, and I cannot judge it. The owner is asking Thinking Machines. We publish no weights or product before there is an answer.
- **Pangram's terms.** They do not mention training on its labels, and they bar outside tools on the site. This plan uses Pangram only to test, and the owner does the uploads.

## Evidence

Research notes and scripts are in the ignored `runs/review3/` folder. Most outside figures are makers testing their own models. I checked the December study's numbers, the HumanizerBench licence and its 30 drafts, the use policy and the StealthRL correction at the source. The rest comes from the research notes.
