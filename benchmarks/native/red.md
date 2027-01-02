# The writer, trained with a red pen

[Plan](../../reports/review3/README.md#plan-to-january-7) · [Last scan](voice.md#scan-result) · [Script](../../scripts/native_red.py) · [Reward code](../../src/talklikeahuman/train/red.py)

**Status, January 2, 2027: approved by the owner. These rules were written before the full run.** Free Fireworks training, no Pangram credits.

## The bar

The owner set it on January 2, 2027: **the only acceptable result is a humanizer that beats the best public ones by a clear margin.** A model that only beats our own earlier ones is a step, not a result. We stop improving when the [final benchmark](../final/README.md) shows that lead, or when we can show that we cannot reach it.

## What happens in one update

1. The writer takes 24 practice drafts and writes each four times, in one shot.
2. Astra reads all 96 texts once and quotes the exact words behind every clear mistake.
3. Code marks runs of four or more words copied from the draft. Names, numbers and quotations are free.
4. Every word gets a reward. Marked words share the cost of their mistake. All other words share a small credit, so the four tries of a draft add up to zero.
5. One step of learning, then the next 24 drafts.

| Setting | Value |
|---|---|
| Starts from | Our best copy |
| One clear mistake | costs 1, on its words. If something is left out, the whole try shares it |
| Copying | 10 points cost 1, counted between 5% and 20% |
| Unfinished, or far too short or long | one worse than the worst of its group |
| Updates | up to 60, learning rate 3e-5, 938 practice drafts |
| Pangram and EcoSlop | give no reward |

**Changed from the plan:** EcoSlop was to have a veto inside the training. It is left out, because none of the 8 scanned texts above its cut was Human.

**Tested before the run, two updates on 16 drafts, copy thrown away.** All 97 mistakes with quoted words were found in the texts, and 9 more were omissions. After the first update the blamed words were less likely by 0.18 in log-probability, the others by 0.02. One update with 96 texts should take about 5 minutes.

## Looks and stop rules

Before the first update and after every ten, it writes one answer for each of the 60 held-out drafts, always with the same seeds. Astra reads each once. The run stops if any of these happens:

- fewer than 57 of 60 finish
- it copies over 1 point more than at the start
- more than six texts open with the same three words, or twice as many as at the start
- it makes no fewer mistakes than at the start after 20 updates or later

## What it has to reach

On the 60 held-out drafts: **a quarter fewer mistakes than at the start, 10% copied or less, and 57 finished.** If several looks reach it, the one with the fewest mistakes is taken. Then the owner scans 36 first tries: one per draft, drawn at random from those with at most one clear mistake. The rule for that scan is in the [plan](../../reports/review3/README.md#plan-to-january-7).

**Limits.** The 60 drafts have been used for choosing many times. Astra both teaches and marks here, so fewer mistakes by Astra's reading is not proof. Nothing in the reward measures how human a text sounds. Only the scan does.
