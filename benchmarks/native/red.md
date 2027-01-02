# The writer, trained with a red pen

[Plan](../../reports/review3/README.md#plan-to-january-7) · [Last scan](voice.md#scan-result) · [Script](../../scripts/native_red.py) · [Reward code](../../src/talklikeahuman/train/red.py)

**Status, January 2, 2027: the first run stopped itself after 10 updates because it copied too much. The second run starts again from our best copy with a corrected price for copying.** Approved by the owner. Free Fireworks training, no Pangram credits.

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

## The bar

The owner set it on January 2, 2027: **the only acceptable result is a humanizer that beats the best public ones by a clear margin.** A model that only beats our own earlier ones is a step, not a result. We stop improving when the [final benchmark](../final/README.md) shows that lead, or when we can show that we cannot reach it.

## Second run: what happens in one update

1. The writer takes 24 practice drafts and writes each four times, in one shot.
2. Astra reads all 96 texts once and quotes the exact words behind every clear mistake.
3. Code marks runs of four or more words copied from the draft. Names, numbers and quotations are free.
4. Every word gets a reward. Marked words share the cost of their mistake. All other words share a small credit, so the four tries of a draft add up to zero.
5. One step of learning, then the next 24 drafts.

| Setting | Value |
|---|---|
| Starts from | Our best copy |
| One clear mistake | costs 1, on its words. If something is left out, the whole try shares it |
| Copying | Every point above 5% costs the same, **without a limit**. 10 points cost 2 mistakes at the start |
| Price of copying | Goes up by a quarter after an update that copied more than 10%, down by a fifth after one below 8%. It stays between 1 and 8 mistakes per 10 points |
| Unfinished, or far too short or long | one worse than the worst of its group |
| Updates | up to 60 (the first run is not counted), learning rate 3e-5, 938 practice drafts |
| Pangram and EcoSlop | give no reward |

**Changed from the plan:** EcoSlop was to have a veto inside the training. It is left out, because none of the 8 scanned texts above its cut was Human.

**Replayed on the first run's saved texts:** the old rule's favorite of four tries copied as much as the average try (27.3% against 27.1% at update 7). The new rule's favorite copied 21.1% and still made fewer mistakes than the average, 0.79 against 1.20.

**Tested before the first run, two updates on 16 drafts, copy thrown away.** All 97 mistakes with quoted words were found in the texts, and 9 more were omissions. After the first update the blamed words were less likely by 0.18 in log-probability, the others by 0.02. One update with 96 texts should take about 5 minutes.

## Looks and stop rules

Before the first update and after every ten, it writes one answer for each of the 60 held-out drafts, always with the same seeds. Astra reads each once. The run stops if any of these happens:

- fewer than 57 of 60 finish
- it copies over 1 point more than at the start
- more than six texts open with the same three words, or twice as many as at the start
- it makes no fewer mistakes than at the start after 20 updates or later

## What it has to reach

On the 60 held-out drafts: **a quarter fewer mistakes than at the start, 10% copied or less, and 57 finished.** If several looks reach it, the one with the fewest mistakes is taken. Then the owner scans 36 first tries: one per draft, drawn at random from those with at most one clear mistake. The rule for that scan is in the [plan](../../reports/review3/README.md#plan-to-january-7).

**Limits.** The 60 drafts have been used for choosing many times. Astra both teaches and marks here, so fewer mistakes by Astra's reading is not proof. Nothing in the reward measures how human a text sounds. Only the scan does.
