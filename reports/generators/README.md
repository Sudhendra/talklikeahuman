# Which generator should we scale?

**Use Gemini Neon High for breadth across prompts. If two drafts are useful per source, pair Gemini light formal with Codex wordy assistant.** Each of those prompts yielded 25 eligible drafts. Across all 25 passages, the two versions differed even after stripping punctuation and case. This choice is exploratory and needs a fresh test on longer human-authored material.

[Explore 300 drafts](index.html) · [Paired shortlist](paired-shortlist.jsonl) · [Individual reviewer notes](audit.csv) · [Methods](methods.md) · [Summary](summary.json)

## Same 25 passages, four prompt styles each

| Generator | Both reviewers passed | Eligible drafts | Median word edit | Sources with two distinct eligible drafts |
|---|---:|---:|---:|---:|
| Gemini 4 Neon High via agy | 98/100 | **95/100** | 34.2% | 25/25 |
| GPT-6.3 Astra via Codex | 97/100 | **75/100** | 26.6% | 25/25 |
| Llama 3.2 3B locally | 11/100 | **8/100** | 72.1% | 1/25 |

Eligibility requires both masked model reviews to pass, a verbatim designated fact, 70–130% of the original word count and at least 10% word edits. Llama's eight eligible rows include one repeated draft. The earlier local pilot's 32 passes used a single unblinded reviewer. The new comparison regrades the original Llama drafts under the same two-reviewer protocol as the new drafts.

## How the prompt changes the decision

| Prompt | Gemini | Codex | Llama |
|---|---:|---:|---:|
| Bureaucratic | 22 | 25 | 0 |
| Wordy assistant | 24 | 25 | 0 |
| Light formal | 25 | 19 | 6 |
| Polished email | 24 | 6 | 2 |

All cells are eligible drafts out of 25. Codex won both heavier prompts. Its email prompt changed a median of only 5.4% of words and produced four token-identical copies. Gemini changed a median of 15% on the same prompt. The email arm accounts for 18 of the 20 extra eligible Gemini rows. In contrast, Llama's bureaucratic drafts averaged 1.84 times the original length.

**The fidelity results are close.** Gemini's one-point advantage in dual-review passes has a paired 95% bootstrap interval of −3 to +5 percentage points. Its 20-point eligibility advantage spans +14 to +26 points under the selected edit rule. Raising the edit threshold from 10% to 20% reduces the gap to three drafts (64 versus 61). This is a prompt and filtering decision, with little evidence for a general model-quality ranking.

On the everyday seedling example, Llama changed six seedlings minus half into five survivors. Both larger models preserved the arithmetic. On the canal example, both reviewers rejected a Codex draft that changed houses facing the wrong way to houses facing exactly the opposite direction. The audit includes disagreements so debatable calls can be checked.

## Before scaling

The generator prompts were identical at the item level. The cloud CLIs used four batches of 25, while Llama ran item by item. Codex authored the synthetic references. Both generator families also acted as judges. These are 25 short source families, not 300 independent documents. No detector scores or human preferences were measured.

Use the paired shortlist for inspection. Validate the selected prompts on a separate rights-cleared set of longer passages before committing to bulk generation. The two services used included subscription quota. No paid API, Pangram scans, purchases or training jobs were used.
