# One model, second try: hold the voice

[First try and its result](one.md#result) · [Script](../../scripts/native_one.py) · [Settings](voice.json)

**Status, January 2, 2027: trained, two of four rules missed.** It keeps the meaning, but no more of its texts sound human than before. It does not go on to the 40 new drafts. [Result](#result). Free on Fireworks. The owner approved this run.

## Why

The [first try](one.md#result) learned to really check and fix its own work: 34 of 60 held-out rewrites kept the meaning. But only 13 were above the EcoSlop cut, and 20 were needed. Its first tries sounded less human than those of the copy it started from, and its fixes often put the draft's own words back.

## What changes

The run starts again from our best copy, not from the first try. Two things change, and everything else stays the same:

1. **1,027 of our best copy's own rewrites are added** in the place of the first try, with nothing after them taught. All score 9 or more on EcoSlop and share at most 15% of their wording with the draft. None is in the checking examples, and none belongs to a held-out draft. They are not filtered for meaning: they teach how the first try sounds, and the check is there to repair the facts.
2. **Corrected words count once instead of three times.** They are mostly the draft's words, and that weight may have taught the copying.

The 253 checking examples and the 253 human-written openings are the same as before. One light pass, 81 updates, with up to 32 rows each instead of 16.

Both changes go in together, so this run cannot tell which of them helped.

## Test, rules written before the run

The same 60 held-out drafts and the same four rules, one answer each, no retries. Astra judges with two votes to pass.

| | Needed | First try | Two models |
|---|---:|---:|---:|
| Answers finish | 57 | 58 | 58 |
| Faithful | 30 | 34 | 38 |
| Above the EcoSlop cut | 20 | 13 | 22 |
| Both | 12 | 6 | 15 |

**All met:** this model goes on to the planned test on 40 new drafts. **Any missed:** it does not, and the two-model setup is the one to test there. Either way the owner decides on that scan.

Every 24 updates the run saves a copy and writes ten answers, only to see whether the check appears. If none of the ten has a swap after 48 updates, it stops. These answers are not judged and choose nothing.

**Limits.** The 60 drafts have been used for choosing many times, and EcoSlop chose the added rows and also scores the test, which can flatter this model. Only Pangram on new drafts settles it.

## Result

81 updates, January 1 and 2, 2027, free. The 60 held-out drafts, one answer each.

| Rule | Needed | Got | |
|---|---:|---:|---|
| Answers finish | 57 | 59 | met |
| Faithful | 30 | 36 | met |
| Above the EcoSlop cut | 20 | 15 | **missed** |
| Both | 12 | 4 | **missed** |

| | Faithful | Above the cut | Both | Wording copied |
|---|---:|---:|---:|---:|
| First try at one model, final texts | 34 | 13 | 6 | 28% |
| This model, hidden first tries | 10 | 17 | 1 | 17% |
| **This model, final texts** | **36** | **15** | **4** | **28%** |
| Two models, two checks | 38 | 22 | 15 | |

- **Nothing moved for sure.** Against the first try at one model, each difference is well within luck (p = 0.73 to 0.84).
- **The check holds up.** It made 27 unfaithful first tries faithful and broke one.
- **The extra voice did not help.** 1,027 added rewrites gave 17 first tries above the cut, against 19 without them.
- **Counting corrected words less did not reduce the copying.** It is 28% both times.
- **Human-sounding texts lose the meaning.** Of the 15 above the cut, 4 are faithful. Of the 44 below it, 32 are (p = 0.002, looked for after seeing the result). The first model showed the same direction, not clearly.

## The explanation was wrong

Both one-model runs were compared with 25 of 60 first tries above the cut from our best copy. That was a lucky draw. On the 938 training drafts, the same copy clears the cut with 35% of its 6,985 rewrites that do not copy too much. For 60 drafts of these kinds that means about 21, and anything from 14 to 28 is ordinary luck. So 19 and 17 do not show that training wore the voice away, and this run tried to fix something that may not have been broken.

Two consequences:

- **The limit is our best copy itself.** About one in three of its first tries sounds human enough, and no run since has raised that.
- **The two-model numbers are flattered too.** They start from the same lucky 25, so 15 of 60 is probably a little high.

## What could still give a big step

With eight tries on each training draft, at least one clears the cut on 70% of the drafts, against 33% with a single try. Four tries give 58%. Letting the system write several first tries and keep the one EcoSlop ranks highest would double what reaches the checker. It still gives one text per draft, but it is no longer a one-pass rewriter and it needs EcoSlop, for noncommercial research with credit to [EcoGPT](https://ecogpt.com), when it runs. That changes the direction of the project, so the owner decides.

## Scan result

On January 2, 2027 the owner scanned 24 random drafts whose final answer was faithful, each as a pair: the hidden first try and the final answer. 48 files, 144 credits, 789 left. The rule was fixed beforehand in the [third review](../../reports/review3/README.md).

| | Human | Mixed | AI | Predicted Human |
|---|---:|---:|---:|---:|
| First tries | **6** | 2 | 16 | 9.5 |
| Final answers | **3** | 2 | 19 | 6.3 |

- **The rule says: start again from the best copy.** That was set for 12 or fewer Human first tries.
- **The fixes cost a little, the first tries cost most.** Three first tries lost the Human label after the fix and none gained it. 18 of 24 had missed before any fix.
- **Lost voice is likely, not proven.** For drafts of the same kinds, the labels we hold for the best copy predict about 10 Human. Six or fewer would happen by luck about 9% of the time. These drafts were also picked for a faithful final answer, which favours texts that stay close to the draft.
- **EcoSlop was no help again.** None of the 8 scanned texts above its cut was Human, and 9 of the 40 below it were.
- **Copying points the same way as before, looked at after the scan.** Across 187 one-shot rewrites with a label, 33 of 43 that copy under 10% are Human, 33 of 61 at 10% to 15%, and 29 of 83 above that. Kind of writing explains part of this.
