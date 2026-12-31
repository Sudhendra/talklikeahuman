# Racing the rivals

[Why](../../reports/review/README.md) · [Runner](../../scripts/race.py) · [Runs on the rented GPU](../../scripts/race_pod.py)

**Status, December 30, 2026: finished. Ours and humanizer tie at 4 wins of 40.** The rules below were written before any rival output existed. The owner approved the GPU, up to $8.

## Results so far

Pangram labelled all 40 untouched first-test drafts AI, so no win on them can come from a draft that already passed.

| Contender | Kept meaning, first 40 | Second 40 | All 80 | Clear changes per rewrite | Four-word runs copied |
|---|---:|---:|---:|---:|---:|
| Our best copy | 11 | 10 | 21 | 1.7 | 14% |
| humanizer | 7 | 13 | 20 | 1.4 | 10% |
| Smaug-Humanizer | 7 | 3 | 10 | 2.2 | 16% |
| EcoHuman-1 | 3 | 1 | 4 | 3.5 | 4% |

All 240 rival rewrites finished, none empty or cut off, and no judge reading is missing.

### Pangram labels, first 40 drafts

Only the 28 rewrites that kept the meaning were scanned (87 credits, 1,328 left).

| Contender | Scanned | Human | Mixed | AI | Wins (100% Human) |
|---|---:|---:|---:|---:|---:|
| Our best copy | 11 | 5 | 1 | 5 | **4** |
| humanizer | 7 | 4 | 0 | 3 | **4** |
| EcoHuman-1 | 3 | 2 | 1 | 0 | **2** |
| Smaug-Humanizer | 7 | 1 | 3 | 3 | **1** |

- **A win needs 100%.** The owner read the 12 Human reports: 11 say 100% and one of ours says 99%, a miss.
- **Ours and humanizer tie.** They won on completely different drafts. The four together won 10 of the 40. These counts are too small to rank any of the four.
- **The second 40 stay unscanned.** Rule 5 allows a scan when the leader is unclear, but it would cost about 85 credits and could not change the mark below. The credits go to training and the final.
- **The mark for our next model is 18 wins in 40.** No rival can pass 4 here under this judge.
- **Our 11 got the same label as in their earlier scan**, every one. The percentages match too.
- **The judge may favour us.** Astra wrote the drafts, judged our training pairs and is the judge here. It is also strict: it can fail a rewrite over a small detail. A blind check by another reader is needed before we claim a lead over any rival.
- **EcoHuman-1 ran in its maker's compact build**, on a smaller card than its maker tested.

## What it is for

The goal is to train the frontier humanizer. This race finds the mark to beat. It uses drafts we have already spent, so it costs nothing in future tests. Original30 stays untouched.

## Contenders

| Name | Size | Version | Licence |
|---|---:|---|---|
| Untouched draft | | the draft as written | |
| Our best copy | Inkling 2 Small | first-pass checkpoint, outputs already saved | |
| [EcoHuman-1](https://huggingface.co/ecogpt/humanizer-v195b-nvfp4) by [EcoGPT](https://ecogpt.com) | 122.6B | NVFP4 build, `2412d738` | Research and noncommercial use, with credit |
| [humanizer](https://huggingface.co/jialinyyzz/humanizer) | 12B | full weights, `2e57b652` | Apache 2.0 |
| [Smaug-Humanizer](https://huggingface.co/abacusai/Smaug-Humanizer) | 12B | full weights, `02666472` | Apache 2.0 |

This runs the real EcoHuman-1, in the compact build its maker released. The maker's paper reports that this build scored lower than the full one on GPTZero in one 30-text test, 24 against 28. The web app and EcoHuman Mini are no longer needed.

## Rules

1. **Drafts:** the 40 of the first test (n01 to n40), then the 40 of the second (q01 to q40). Every rival writes one rewrite of each. No retries. An empty or cut-off rewrite is a miss.
2. **Settings:** each maker's own prompt and sampling settings, from its model card.
3. **Meaning first:** Astra reads every rewrite three times, mixed under neutral codes. Two votes of three count as kept. Our own copy is judged the same way.
4. **Pangram second:** only rewrites that kept the meaning are scanned, since the rest cannot win. A win needs 100% Human.
5. **Scan the first 40 drafts now.** Scan the second 40 only if the leader is unclear and credits allow.
6. **Report** wins, meaning kept, and wins on drafts Pangram flags before any rewrite. A rival's overall Human rate stays unknown, because its unfaithful rewrites are not scanned.

**The mark for our next model** is the higher of 18 wins in 40 and the best rival's wins on these drafts. Different drafts are not equally hard, so the final must run both models on the same new ones.

## Cost

- **GPU:** one RTX PRO 6000 at $2.69 an hour. EcoHuman-1's files are 79.6 GiB and the card has 96 GB, so it should fit, but its maker only tested a larger card. The run stops at 90 minutes, about $4. If it does not fit, two cards cost $5.38 an hour. **Cap: $8 in total.**
- **Safeguards:** the runner deletes the machine even if something breaks. The machine also deletes itself at 90 minutes. Only draft texts and the runner are sent to it.
- **Pangram:** 126 credits for the untouched drafts, then about 45 for each contender.
