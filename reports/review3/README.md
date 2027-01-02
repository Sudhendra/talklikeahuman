# Third look back: stop pasting, start marking

January 2, 2027 · [First review](../review/README.md) · [Second review](../review2/README.md) · [First one-model run](../../benchmarks/native/one.md) · [Second one-model run](../../benchmarks/native/voice.md) · [Final benchmark](../../benchmarks/final/README.md)

**Status: approved January 2, 2027. The [first scan](../../benchmarks/native/voice.md#scan-result) is done: 6 of 24 first tries and 3 of 24 final answers were Human, so the next training starts again from the best copy. Nothing was trained, scanned or paid for to write the plan below.** It uses all 615 Pangram labels we hold, 3,141 saved Astra readings, every run so far, one free Fireworks session without updates, four web research passes, and a hostile review by a fresh reader that changed the plan.

## Answer

1. **We have probably been closer than we said.** A cut-off we trusted was wrong. Two runs we called failures may win about 11 of 60, against 3 for the model they started from. That is a rough estimate, not a scan.
2. **Every gain in meaning came with more copying from the draft,** and texts that copy more are labelled Human less often. It happens in two places: the writer drifted toward the draft during training, and the fixes paste the draft's words back in. We do not know how much each costs.
3. **So scan 24 before-and-after pairs first:** 48 files, about 145 credits. That shows which leak to close before we spend the free days.
4. **Then train with a red pen.** The model writes and fixes each draft several times. We mark only the wrong words and the pasted words, and reward the cleaner versions. This is reinforcement learning, which is free until January 7 and which we have never used.

## What we got wrong

| Mistake | What it cost |
|---|---|
| **We used EcoSlop's cut as pass or fail.** On 291 labelled rewrites, Pangram called 49% of those below the cut Human, and 69% of those above | Three days of steering by a weak ruler. The "above cut" and "both" rules failed runs that had probably improved |
| **We said the writer was the limit,** because only one in three first tries cleared that cut | Wrong. Pangram labelled 26 of 40 plain first tries Human |
| **We taught a way of fixing that pastes.** Our 292 examples came from untrained Inkling | Our models' final answers copy 28% of their wording. The best copy alone copies 15% |
| **We never scanned either one-model run** | We do not know their real win rate |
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

1. **Try many times.** For each draft the model writes four first tries. For one of them it makes four separate fixes.
2. **Mark exact words.** Astra lists each clear mistake and quotes the words that are wrong. Plain code marks runs of four or more words lifted from the draft, leaving out names, numbers and quotations.
3. **Blame the step that caused it.** A wrong word is charged to the first try or the swap that wrote it, not to the final copy. Something left out has no wrong words, so its cost is spread over the step.
4. **Compare like with like.** First tries are compared with first tries, and fixes with other fixes of the same text. A good fix is not blamed for a bad start.
5. **Meaning counts most.** A clear mistake costs 1. Pasting is charged only beyond what the starting model does, and never adds up to more than one mistake, so paraphrasing correct sentences cannot beat fixing a wrong one.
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
- **Astra's weekly plan is at 3%.** 60 updates need about 7,700 readings, which I estimate at 20% of it. Our own stop stays at 85%.

## What each part is worth

A rough calculation for 40 drafts, each row on top of the one before. The Human rates are the predictor's, so they carry its errors.

| | Faithful | Human among them | Wins |
|---|---:|---:|---:|
| Today, one model | 61% | 30% | 7 |
| Fixes add no copying | 61% | 42% | 10 |
| The writer gets back the best copy's voice | 61% | 57% | 14 |
| A third fewer mistakes in the first try | 72% | 57% | 16 |
| The check misses a third fewer | 80% | 57% | 18 |

The mark is 18 of 40. **Nothing here gets there alone.** My first draft said better fixes would double the wins. The hostile review showed that they would not.

## Plan to January 7

| When | What | Go on only if |
|---|---|---|
| **Jan 2** | The owner scans 24 pairs from the second one-model run: the hidden first try and the final answer of the same draft. 48 files, about 145 credits. Meanwhile I build and test the trainer | See the rule below |
| **Jan 2, night** | One ordinary free pass on Astra's 378 fixes, which barely paste, with Inkling writing the reasoning that leads to them. Also 300 new practice drafts from Gemini, an open model and Astra, a third of them long, and 60 more as a fresh exam | On the fresh exam it copies less than today's model and is as faithful |
| **Jan 3 to 5** | One red pen run from the better of the two, up to 60 updates, with a saved copy and a look at the exam every 10 | After 20 updates: a fifth fewer mistakes, and no more copying than at the start |
| **Jan 5** | Scan 24 random faithful answers, about 72 credits | |
| **Jan 6** | Lock the best copy and write every final answer | |
| **Jan 7 on** | Judge, scan and race the rivals | |

**The rule for the first scan, fixed now.** The predictor expects about 10 Human of the 24 first tries and 6 of the 24 final answers.

| What comes back | What it means | What changes |
|---|---|---|
| 14 or more final answers Human | The voice is fine and the predictor is wrong | Train for meaning only, with no charge for pasting |
| Otherwise, first tries ahead by 5 or more | The fixes lose the label | Charge pasting in the fixes, keep today's model as the start |
| Otherwise, 12 or fewer first tries Human | The writer lost its voice in training | Start again from the best copy, which scored 26 of 40 |
| Anything else | Both leak | Both parts, equal weight |

**When to stop a run:** first tries or final answers copying more than at the start, EcoSlop's average down by more than 1, the same openings again and again, or fewer than 57 of 60 answers finished. Then go back to the last good copy.

**If the red pen run fails,** we enter the best copy we have and say so.

## Benchmark

The [final benchmark](../../benchmarks/final/README.md) keeps its 130 drafts and one answer per draft. Five changes, made before any final answer exists:

1. **Two judges who never trained the model decide meaning: Gemini and Claude, and both must agree.** Astra marks our training, so its verdict is shown separately.
2. **Two meaning rules, fixed now.** Strict: no clear change. Loose: no fact altered, added or lost that matters to the reader. On the same 50 texts EcoHuman-1 gets anywhere from 2% to 86% depending on the rule, so one rule alone would mislead.
3. **A free race against 20 paid tools.** [HumanizerBench](https://github.com/HumanizerBench/humanizerbench) published 30 drafts, every tool's answers and their Pangram 4.2 results on January 1, under CC BY 4.0. We write our 30 answers, judge all tools the same way, and pay only for our own scans. WriteHuman runs that site and competes in it, so we use its data and not its ranking. StealthGPT's rows stay out.
4. **Proof before results.** We publish fingerprints of the drafts, prompts and scoring code before the first scan.
5. **We claim "best" only if we lead under both meaning rules.** The main claim still needs a clear lead under the strict rule. The loose one covers 30 drafts, so there the lead only has to point the same way.

**Credits: 933 left.** About 217 for the two scans above and 675 for the final, which leaves about 40. The public race needs about 100 for our 30 answers. So we write and judge them before January 7, and scan them when the plan's next monthly credits arrive.

## The case against this plan

- **My last two plans also sounded sure, and both missed their rules.** This one rests on more data, but its win rates stay estimates until the first scan.
- **Copying may be a symptom.** Across our one-shot texts, more copying goes with fewer Human labels even within the same kind of writing. Among the 48 checked rewrites we scanned it shows no link at all, and 56% of them were Human. They were picked for high EcoSlop scores, so that settles nothing. The first scan is for this.
- **Others got little from RL.** EcoHuman's maker saw no gain on all gates together, 70% before and 67% after. Our start is weaker, so there is more to gain, but that is a hope.
- **Astra is both teacher and marker.** The model may learn Astra's taste. That is why other judges decide the final.
- **RL can narrow a voice.** Training on its own answers has raised copying every time. The stop rules watch for it.
- **Time is short.** Fireworks says free through January 7 and gives no hour.

**My odds, a judgment:** about one in five to reach 18 of 40 by January 7. About two in three to beat every open rival in our final test.

## Two things only the owner can settle

- **The model's use policy.** Inkling's licence is Apache 2.0, but its model card links a [use policy](https://thinkingmachines.ai/model-acceptable-use-policy). It covers the weights and bars content "falsely representing AI-generated outputs as human-generated". That may apply to a humanizer, and I cannot judge it. Please read it before we publish weights or a product, and ask Thinking Machines if it is unclear.
- **Pangram's terms.** They do not mention training on its labels, and they bar outside tools on the site. This plan uses Pangram only to test, and the owner does the uploads.

## Evidence

Research notes and scripts are in the ignored `runs/review3/` folder. Most outside figures are makers testing their own models. I checked the December study's numbers, the HumanizerBench licence and its 30 drafts, the use policy and the StealthRL correction at the source. The rest comes from the research notes.
