# The writer, trained with a red pen

[Plan](../../reports/review3/README.md#plan-to-january-7) · [Last scan](voice.md#scan-result) · [Script](../../scripts/native_red.py) · [Reward code](../../src/talklikeahuman/train/red.py)

**Status, January 2, 2027: the new writer makes 60% to 70% fewer clear mistakes than our best copy, and sounds human about as often. Copying less did not help.** Pangram called 16 of its 36 scanned first tries Human. 17 or fewer was our line for "no sign that copying less helps", so training no longer pays for it. The fourth run was paused after one update. The owner then approved training on human originals and accuracy together, [as set out below](#what-comes-next-fixed-january-2-2027). Approved by the owner. Free Fireworks training, 115 Pangram credits.

## First run

| 60 held-out drafts, one answer each | Start | After 10 updates |
|---|---|---|
| Clear mistakes per text | 2.98 | **0.37** |
| Fully faithful by one Astra reading | 5 | **42** |
| Wording copied from the draft | 14.1% | **34.3%** |
| Finished | 60 | 60 |

**It learned fast, and it learned the wrong trade.** Copying was charged only up to 20% of a text. Above that, more copying cost nothing and still removed mistakes. By updates 7 to 10, 82% of the texts were past the limit. That limit was our mistake.

**Part of the gain is not copying.** Among practice texts that copied 10 to 20%, clear mistakes fell from 2.86 in updates 1 to 3 to 0.91 in updates 7 to 10. These texts share about as many two-word runs with the draft as before, but follow its word order somewhat more.

**This copy is not a candidate.** Of our 235 Pangram labels on similar rewrites, only 10 of the 47 that copied most came back Human. None of this run's texts has been scanned.

**Which copying measure matters:** on those labels the share of copied four-word runs separates Human from AI best of five measures (0.72, where 0.5 is chance). Shared word order adds nothing to it. So the measure stays and only the price changes.

## Second run

Its rules are the ones below, without the two rows marked *new*.

| 60 held-out drafts, one answer each | Start | After 10 | After 20 | After 30 |
|---|---|---|---|---|
| Clear mistakes per text | 3.10 | 2.22 | 1.31 | **0.48** |
| Fully faithful by one Astra reading | 4 | 7 | 15 | **36** |
| Wording copied from the draft | 15.6% | 6.5% | 4.5% | 10.2% |
| Length compared with the draft | 1.02 | 1.08 | 1.16 | **1.25** |
| Commas per 100 words | 3.5 | 4.3 | 6.4 | **15.8** |
| Finished | 60 | 60 | 59 | 60 |

**The numbers we steered by look excellent, and the texts are bad.** After 30 updates they read like "All swapping will be, on the basis, of agreement, between owners." People's texts in our set have 3 to 7 commas per 100 words.

**The cause is the reward, which is our mistake.** Blame falls on exact words. A comma or a filler word is almost never part of a mistake or of a copied run, so at every point in a text it was the choice with the least risk. The stop rules did not look at commas or length either, so the run went on. It was found by reading the texts.

**So 0.48 mistakes is not a result we claim.** It is not known how much of it survives without the loophole. The 11 texts of update 30 with at most 7 commas per 100 words had 1 clear mistake between them, which is encouraging, but they picked themselves.

## Third run

It went on from update 20 of the second run with the two rows marked *new* in the table below. Updates are counted from there.

| 60 held-out drafts, one answer each | Best copy | Start of this run | After 2 | **After 3** | After 4 | After 5 | After 10 | After 20 | Limit |
|---|---|---|---|---|---|---|---|---|---|
| Clear mistakes per text | 3.10 | 1.38 | 1.03 | **0.93** | 0.85 | 0.98 | 1.45 | 2.78 | 2.3 |
| Fully faithful by one Astra reading | 4 | 16 | 22 | **23** | 27 | 21 | 17 | 5 | |
| Wording copied from the draft | 15.6% | 4.4% | 7.0% | **9.7%** | 11.1% | 14.3% | 15.8% | 6.9% | 10% |
| Length compared with the draft | 1.02 | 1.19 | 1.14 | **1.12** | 1.10 | 1.09 | 1.05 | 1.05 | 1.15 |
| Commas per 100 words | 3.5 | 6.3 | 5.2 | **5.2** | 5.0 | 4.6 | 4.1 | 4.9 | 6 |
| Finished | 60 | 60 | 60 | **60** | 60 | 60 | 60 | 60 | 57 |

**The loophole is closed.** Commas and length went back to normal within ten updates.

**Most of the gain in accuracy is real.** After 10 updates the writer copied as much as our best copy, was 3% longer and used slightly more commas, and made half as many clear mistakes (1.65 fewer per text, 95% interval 1.1 to 2.2).

**Then the price of copying ruined it.** The rule raised the price by a quarter for every update that copied too much. It reacted late and went from 10 to 80, where ten points of copying cost as much as eight mistakes. The writer stopped hearing about its mistakes. Less copying explains only about half of the loss: among tries at the same draft, ten points less goes with 0.65 more mistakes, and after update 20 there were 1.33 more.

**How the good copy was found.** The planned looks were at 0, 10 and 20. Copies 2 to 5 were looked at afterwards, because practice texts from that stretch had come close to the limits or met them. Copies 2 and 3 meet them all, and by the rule below the one with fewer mistakes is taken, though 0.93 and 1.03 are too close to call. It is the best of several looks, which flatters it a little. The gain over our best copy is far larger than that: 2.17 fewer mistakes per text, 95% interval 1.7 to 2.6, fewer in 52 of 60 drafts.

**What is still wrong with it.** In 23 of the 60 texts most paragraphs are a single sentence, against 2 for our best copy. That is left over from the second run. On our old labels this does not go with the AI label (23 of 32 such texts were Human), but it reads choppy. Some wording is stiff, such as "prior to" and "accommodate".

**Second look at the same copy, at the start of the fourth run:** 1.28 clear mistakes per text, 15 fully faithful, 9.2% copied. The seeds were the same, but no text came out identical. So its real level is nearer 1.1 than 0.93, and the first look was partly luck.

## Scan of 36 first tries

On January 2, 2027 the owner scanned 36 first tries of copy 3, drawn at random from the 45 with at most one clear mistake. 115 credits, 674 left.

| Human | Mixed | AI | Line for "copying less works" | Line for "no sign that it helps" |
|---:|---:|---:|---:|---:|
| **16** | 3 | 17 | 23 or more | 17 or fewer |

- **The rule says: no sign that copying less helps.** Stop charging for it, and train the fixes from the best copy for meaning only.
- **The label did not get worse either.** Faithful rewrites of other hard drafts by our best copy, weighted to the same kinds of writing, predict 16.5 Human of 36. No text of the best copy on these same drafts was scanned, so this is an estimate. The range for the new copy's true share is wide, about 28% to 62%.
- **So the gain is accuracy.** A bit over a third of the mistakes, at about the same share of Human labels. The rule did not foresee that case.
- **Fully faithful ones did no better.** 8 of 21 were Human, and 8 of the 15 others. With 15 to 23 faithful texts of 60, this copy alone would win about 5 of 40.
- **A lead, found after the scan.** Stiff words such as "prior to", "ensure" and "during" are three times as common in this copy as in our best copy or in people's texts (1.28, 0.41 and 0.40 per 100 words). Here the Human texts had fewer of them (0.98 against 1.52). On 483 older labels they made no difference, so this is a guess. Paying the writer to avoid the draft's wording is a likely source: they are rarest where the copying cost was weakest.

## What we learned from the labels after the scan

**Copying is mostly a symptom. Being easy to guess is the better sign.** For every scanned rewrite we took the share of words that the untrained Inkling gives less than 61%, its hard words. This measure was chosen in the [third review](../../reports/review3/README.md), before the last two scans, and ranks their 84 labels right 69% of the time, as it did the older ones. With it in hand, copying adds nothing (weights 0.68 and 0.14 per standard deviation, 406 labels).

| Hard words | Human |
|---|---:|
| under 28% | 8 of 42 |
| 28% to 32% | 11 of 43 |
| 32% to 36% | 39 of 82 |
| 36% to 40% | 57 of 108 |
| 40% to 44% | 46 of 70 |
| over 44% | 43 of 61 |

It is still a weak sign, and within the 36 alone it was weaker (58%). A text can also be hard to guess because it is odd.

**The red pen pulled the writer away from people's writing.** A free check: how likely does each copy find 64 held-out texts that people wrote, given the AI draft with the same points? Lower is closer.

| Copy | Score | Clear mistakes | Hard words |
|---|---:|---:|---:|
| Best copy | 0.977 | 3.10 | 39.2% |
| First run, after 10 | 1.028 | 0.37 | 23.9% |
| Second run, after 20 | 1.114 | 1.31 | 45.4% |
| Third run, after 3 (scanned) | 1.065 | 0.93 and 1.28 | 38.5% |
| Third run, after 4 | 1.048 | 0.85 | 38.0% |
| Third run, after 10 | 1.001 | 1.45 | 35.3% |

The same check shows that the best copy has partly memorized its 807 training pairs, so showing it those again would not help. It needs new ones.

## What comes next, fixed January 2, 2027

1. **More human originals.** The [pair builder](README.md#stopped-at-871-pairs-december-30-2026) goes on with the 1,068 human pieces that were set aside, with the same recipe and only included plans. It now also stops at 55% of the weekly Astra plan.
2. **Fifth run, while the pairs are built.** It goes on from copy 4 of the third run and tests the new reward. Copying is free up to 15% of a text, which is what our best copy does. Above that it costs 2.5 mistakes per ten points, and the price never moves. A text with fewer than 42% hard words pays one mistake for every ten points it is short, and nothing above that line. The pull towards our best copy is twice as strong. Looks come every five updates.
3. **A stronger base.** One pass over the new pairs, from our best copy and from the fifth run's best copy. The one with the lower score on people's texts is kept. If they are within 0.02, the one with fewer mistakes.
4. **Red pen from that base,** with the base as the copy it is pulled towards.
5. **The fixing step,** then the last small scan, about 18 files.

**What a copy must reach on the 60 held-out drafts before the fixes:** at most 1.3 clear mistakes, 57 finished, a score of 1.00 or lower on people's texts, 40% hard words or more, at most 6 commas per 100 words and at most 1.15 times the draft's length.

**Extra stop rules for the fifth run,** from update 10: half a mistake more than where it began, or a score on people's texts more than 0.03 worse than where it began.

## Fifth run: stopped after 5 updates, January 2, 2027

It stopped itself because it copied more than the limit allows: 19.4%, where our best copy has 15.6% and may be passed by one point.

| 60 held-out drafts | Start (copy 4 of the third run) | After 5 updates | Needed |
|---|---:|---:|---:|
| Clear mistakes per text | 1.10 | 1.32 | 1.3 or fewer |
| Faithful | 16 of 59 | 13 of 60 | |
| Score on people's texts (lower is closer) | 1.048 | 1.005 | 1.00 or lower |
| Hard words | 37.6% | 32.8% | 40% or more |
| Copied | 11.8% | 19.4% | |
| Commas per 100 words | 4.5 | 4.0 | 6 or fewer |
| Length against the draft | 1.11 | 1.05 | 1.15 or less |

On the same 59 drafts, copying rose by 7.6 points (95% interval 5.9 to 9.3). The change in mistakes, +0.22, could be chance (-0.12 to 0.58).

**What it taught us.** The stronger pull did bring the writer back towards people's writing. But once copying was free up to 15%, copying the draft became the easy way to avoid mistakes, and copied text is easy to guess. The small cost for easy words did not hold that back. This reward is not used again as it is. The next step, more human originals, does not depend on it. Since this run has no better copy to offer, copy 4 of the third run takes its place as the second starting point for the stronger base.

## The bar

The owner set it on January 2, 2027: **the only acceptable result is a humanizer that beats the best public ones by a clear margin.** A model that only beats our own earlier ones is a step, not a result. We stop improving when the [final benchmark](../final/README.md) shows that lead, or when we can show that we cannot reach it.

## The rules: what happens in one update

1. The writer takes 24 practice drafts and writes each four times, in one shot.
2. Astra reads all 96 texts once and quotes the exact words behind every clear mistake.
3. Code marks runs of four or more words copied from the draft. Names, numbers and quotations are free.
4. Every word gets a reward. Marked words share the cost of their mistake. All other words share a small credit, so the four tries of a draft add up to zero.
5. The copy we started from says how likely it finds every word. A word that has become likelier than it was costs something, one that has become less likely earns it back.
6. One step of learning, then the next 24 drafts.

| Setting | Value |
|---|---|
| Starts from | Third run: update 20 of the second run, the last one before commas took off. Fourth run: update 3 of the third |
| One clear mistake | costs 1, on its words. If something is left out, the whole try shares it |
| Copying | Every point above 5% costs the same, **without a limit**. 10 points cost 2 mistakes at the start |
| Price of copying, runs 1 to 3 | Goes up by a quarter after an update that copied more than 10%, down by a fifth after one below 8%. It stays between 1 and 8 mistakes per 10 points |
| Price of copying, run 4 | Set only by how much the last update copied: ten points cost 2.5 mistakes at 8% copied, 3.7 at 10%, 5.6 at 12%, and never less than 1 or more than 8 |
| Moving away from the starting copy (*new*) | 0.01 for each unit of log-probability gained over our best copy, on the word itself. A comma it gave a 1 in 200 chance and now gets 1 in 3 costs 0.04, about ten times what an average word costs |
| Running long (*new*) | Free up to 1.1 times the draft. Beyond that, each tenth costs half a mistake, shared by the whole text |
| Unfinished, or far too short or long | one worse than the worst of its group |
| Updates | up to 40 in the third run and 30 in the fourth, learning rate 3e-5, 938 practice drafts |
| Pangram and EcoSlop | give no reward |

**Changed from the plan:** EcoSlop was to have a veto inside the training. It is left out, because none of the 8 scanned texts above its cut was Human.

**Why not just a price on commas:** the next free trick would take their place. The second cost works on any habit that the starting copy did not have.

**Tested before the third run, two updates on 16 drafts, copy thrown away.** Commas became less likely by 0.12 in log-probability after the first update and 0.09 after the second. Blamed words fell by 0.33 and 0.23, and the others moved by 0.01. A copy reads back the probabilities it wrote with to within 0.03. At update 20 a word was on average 0.27 units likelier than for our best copy, and a comma 0.57, so the new cost is about one mistake per text at the start.

**Replayed on the first run's saved texts:** the old rule's favorite of four tries copied as much as the average try (27.3% against 27.1% at update 7). The new rule's favorite copied 21.1% and still made fewer mistakes than the average, 0.79 against 1.20.

**Tested before the first run, two updates on 16 drafts, copy thrown away.** All 97 mistakes with quoted words were found in the texts, and 9 more were omissions. After the first update the blamed words were less likely by 0.18 in log-probability, the others by 0.02. One update with 96 texts should take about 5 minutes.

## Looks and stop rules

Before the first update and after every ten, in the fourth run after every five, it writes one answer for each of the 60 held-out drafts, always with the same seeds. Astra reads each once. The run stops if any of these happens, always compared with our best copy:

- fewer than 57 of 60 finish
- it copies over 1 point more than at the start
- more than six texts open with the same three words, or twice as many as at the start
- it makes no fewer mistakes than at the start
- after 20 updates or later it still uses more than 6 commas per 100 words, or runs over 1.15 times the draft's length. In the fourth run this counts after 10
- fourth run only, after 10 updates or later: it makes over half a mistake more per text than where that run began

Ten of the texts are also read by eye at every look. The fourth run also reports the share of one-sentence paragraphs.

## What it has to reach

On the 60 held-out drafts: **a quarter fewer mistakes than at the start, 10% copied or less, 57 finished, at most 6 commas per 100 words and at most 1.15 times the draft's length.** If several looks reach it, the one with the fewest mistakes is taken. Then the owner scans 36 first tries: one per draft, drawn at random from those with at most one clear mistake. The rule for that scan is in the [plan](../../reports/review3/README.md#plan-to-january-7).

**Limits.** The 60 drafts have been used for choosing many times. Astra both teaches and marks here, so fewer mistakes by Astra's reading is not proof. Nothing in the reward measures how human a text sounds. Only the scan does.
