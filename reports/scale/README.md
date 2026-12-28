# Which recipe should we scale?

**Start with Codex wordy assistant for the next review queue.** Keep Gemini light formal as a source of more conservative edits. Both usable drafts can be valuable for the same reference. Check each rejected paraphrase before using it as a negative for preference training.

[Method and reproduction](methods.md) · [Per-draft scores](screen.csv) · [Summary by domain and length](summary.json) · [Earlier 25-source comparison](../generators/README.md)

## What changed on longer sources

The pilot used 500 attributed Stack Exchange answers from ten communities, totaling 142,885 words. Each was 200–599 words. We made one draft per recipe on every source and set aside another 100 answers before generation. Two masked model reviewers assessed the same 100 preselected pilot pairs. The other 400 pairs have automatic checks only.

| Measure | Codex wordy assistant | Gemini light formal |
|---|---:|---:|
| Median word edits, all 500 | 50.0% | 22.8% |
| Automatic checks passed | 500/500 | 486/500 |
| Passed Codex review | 87/100 | 76/100 |
| Passed Gemini review | 95/100 | 89/100 |
| Reviewer disagreements | 12/100 | 19/100 |
| Both reviewers passed | 85/100 | 73/100 |
| **Eligible after all checks** | **85/100** | **70/100** |

**62 sources yielded two eligible drafts.** Another 23 yielded only Codex, eight only Gemini and seven neither. That gives 155 eligible drafts across 93 audited sources. On these data, using Gemini as a fallback after a Codex rejection could recover eight of the 15 missed sources. Use both when two distinct inputs are the point of the experiment. A two-draft source still needs an independently verified fact change for the planned contrastive study.

Codex led by **15 percentage points** on eligibility, with an approximate 95% paired bootstrap interval of +7 to +23 points. Twelve points of the gap came from reviewer decisions alone (+3 to +21 points). Both reviewers favored the Codex recipe despite differing in strictness. The intervals resample only ten review batches, so they are approximate. The models used different prompts, and each also graded its own output. These numbers describe the recipes on this sample.

Raising the minimum word edit fraction from 10% to 20% leaves 85 eligible Codex drafts and 50 Gemini drafts. At 5%, the result is 85 and 72. A higher edit fraction gives the rewriter more to change. It cannot establish that the result will be more natural.

Codex passed the text checks on every source. Gemini made too few edits in 11 drafts and failed the exact-once anchor rule in three. Text checks alone would give an overly optimistic picture of either recipe. Both recipes passed all 25 cases in the earlier short synthetic test. Here the source type, difficulty, length and anchor strategy changed together.

## Examples worth reading

- In [p105](https://academia.stackexchange.com/a/17980), Codex used a male pronoun for a professor whose gender was unspecified. Both reviewers caught it.
- In [p460](https://workplace.stackexchange.com/a/179303), the original advice was for a job seeker. Gemini changed the wording to suggest conducting interviews, putting the applicant in the interviewer’s role. Such changes can slip through every length and literal-string check.
- In [p120](https://workplace.stackexchange.com/a/1545), both drafts corrected what appears to be a typo from vocation to vacation. A reviewer flagged both. The original may itself be wrong, which makes preserving every word a poor substitute for preserving intended meaning.

These are spot checks. The original grades remain unchanged. A separate check introduced ten explicit number errors, one per pair, preserving the literal anchor. Each reviewer identified all ten changes and named the affected quantity. That result says little about sensitivity to missing conditions, perspective shifts and humor.

## How to use the data

Open `data/scale/review.html` locally to filter the 500 pairs by outcome, ID or community. The JSONL files in the same directory contain the full pairs, the 100 audited pairs and the shortlist of sources with two distinct eligible drafts. The shortlist is for inspection. Look at the original answer as carefully as the drafts. Some answers rely on an absent question or contain errors.

The source snapshot comes from [a public Stack Exchange corpus](https://huggingface.co/datasets/jed-lee/mirm_style_datasets). The live metadata shows 497 of the pilot posts were created before November 30, 2022. That supports using the collection as a proxy for human writing. Authorship remains unverified. [Revision-specific licenses](https://stackoverflow.com/help/licensing) and model-output permissions need review before training or release. The same two services generated and graded drafts. No human panel or detector was used.

**Incremental spend was $0.** Generation and reviews used existing subscription allowances. There were 100 generation requests, 20 audit requests and two separate number checks. No paid inference API, Pangram scan, Fireworks job or publication was involved.
