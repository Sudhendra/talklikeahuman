# Inkling preflight and research audit

> Historical v1 work. The [active protocol](../../docs/original-idea.md) supersedes the proposed next steps here.

December 28, 2026 · [Token counts and splits](inkling.json) · [Feedback pilot](feedback.json) · [Fireworks runbook](../../docs/fireworks.md)

**Recommendation.** Keep this version as a baseline. Do not make a claim about general humanization, detector evasion or factual reasoning from the current labels. No training or detector requests were made during this preflight.

## What supervision we actually have

An attributed answer is edited into a synthetic draft. Supervised fine-tuning (SFT) would teach Inkling to recover the source answer. Direct preference optimization (DPO) would then give the preferred answer more probability relative to an alternative with one changed detail. Both DPO arms start at the same SFT checkpoint. In the control, two prompts support the same fact. In the reversal arm, the second prompt supports the other answer. Both arms use the same candidate strings.

Neither step needs a detector. There are **zero detector-guided revisions** in these training files. The experiment measures a factual preference intervention. It leaves open whether detector feedback improves writing and whether iterative teacher behavior transfers to a single student pass. The reversal arm also sees more varied inputs. To isolate paired reversal from additional data diversity, add a later arm with similar changes across unrelated families.

## Shortcuts and biases

| Finding | Implication and action |
|---|---|
| Counting shared word occurrences wins 238 of 242 reversal rows, with four ties and no losses. On controls it wins 237 and ties five. | A model can copy the changed span. [Twelve new development probes](../../benchmarks/binding.jsonl) use the same word counts in each answer and switch roles, times, attribution or scope. The shortcut ties all 24 rows. Add longer, paraphrased examples where copying fails before treating the result as a reasoning improvement. |
| The 101 training families include 32 entity changes, 24 quantities and 22 time changes. Just two involve negation and none involve modality. | Add human-checked examples of hedging, negation, causal direction and role assignment. Report scores by change type. The short probes are diagnostics only. |
| Both drafts come from polishing an already-written answer. One prompt explicitly preserves a literal phrase. | The task favors reversing stylistic edits. Test on new AI-originated drafts from an unrelated model, paired with independent human edits. Include a copy baseline and a prompt-only baseline. |
| All sources come from Stack Exchange. The two generators also graded themselves. The supervised split uses 112 wordy drafts and 49 light formal drafts. | The data may teach forum language, grader tastes and generator-specific habits. Blind human readers to origin. Stratify by genre, length and generator. Use separate article and email tests. |
| Twelve of 181 supervised targets matched a narrow question-context pattern. 37 source drafts were shorter than the targets. | Check standalone readability and missing context. Typos and length changes can be poor quality signals. Avoid rewarding compression alone. |
| The labels are for facts. There are no independent human style preferences in this export. | A model could score well by copying. Score generated text with readers, separately for factual fidelity and naturalness. Track copies, length, unsupported additions and abstentions. |
| Public text can already be in pretraining. Author dates and profile separation are imperfect proxies. | Keep an unseen, independently collected test. Check the applicable [Stack Exchange revision licenses](https://stackoverflow.com/help/licensing), provider output rights and permissions before uploading. [OpenAI terms](https://openai.com/policies/terms-of-use/) include restrictions on competing models. Check the actual plan and [Antigravity terms](https://antigravity.google/terms/) as well. The metadata alone does not clear downstream training. |

The overlap diagnostic removes the shared instruction, case-folds words and sums multiset intersection counts. A win requires strictly more overlap with the chosen text. Forced-choice scores from the integration compare the two full completion log probabilities for each prompt. Report the number of families where both directions win. A consistently shorter answer cannot win both directions by length alone. Even this score does not show what the model will generate in an open-ended task.

## Where Pangram belongs

The original observation combined personal writing samples, several revision passes, and a detector. Changing all three together obscures what helped. For the general model, leave personal samples out. If author conditioning is revisited, vary it separately with permission.

1. **Before scaling, run a separate teacher experiment.** Ten family IDs were chosen deterministically from the supervised development set, one per community. Keep them out of training. For each, save the attributed source, the synthetic draft and one ordinary first rewrite from a fixed teacher.
2. **Fork that exact first rewrite.** Give the same teacher two separate second passes with matching settings and revision budgets. One sees the initial detector assessment and one does not. Give both the same source draft for checking facts. Keep every result, including failures. Avoid selecting only documents with a favorable score.
3. **Measure the difference.** Have blinded readers compare both revisions with the common first pass, assessing claims, naturalness and usefulness. Separately record detector version, date, grade and word count for all five texts. Source controls can reveal false positives. Ten families are a feasibility check. A detector-only improvement is insufficient evidence of better prose.
4. **If readers benefit, build a separate training-only teacher set.** On fresh, cleared training sources, compare plain revision targets with feedback-assisted targets under equal budgets. Retain only independently faithful edits. Compare students initialized identically. Never move these development examples, their edits or final test feedback into the training set.
5. **After freezing checkpoints**, evaluate single-pass outputs on a separate untouched test once per model. Report source fidelity, blinded naturalness and detection separately. Keep the existing 100-source reserve sealed. Check its unresolved metadata before use.

[Current Pangram pricing](https://www.pangram.com/pricing) includes monthly API credits for non-trial Individual plans. The [API rate](https://www.pangram.com/solutions/api) is $0.05 per 100 words. The selected sources and drafts total 6,851 words. At draft length for each of the other three texts, 50 scans would total about 17,405 words, roughly $8.70 at the linear rate before rounding. This estimate is **not** confirmed credit availability. Check current included balances and metering before scanning. At a $0 ceiling, use only verified included scans, with no purchases, overages or automatic reloads. We ran zero scans.

The offline preparation command is `PYTHONPATH=src python3 scripts/feedback_pilot.py`. The ignored local packet is `runs/feedback/dev-only.jsonl`. Its three revision fields are deliberately empty.
