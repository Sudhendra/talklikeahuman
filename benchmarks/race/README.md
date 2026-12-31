# Racing the rivals

[Why](../../reports/review/README.md) · [Runner](../../scripts/race.py) · [Runs on the rented GPU](../../scripts/race_pod.py)

**Status, December 30, 2026: ready, not run.** These rules were written before any rival output existed. Renting a GPU breaks the project's $0 rule, so it waits for the owner's OK.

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
