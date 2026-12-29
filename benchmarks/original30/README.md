# Original30

Thirty new English drafts written from briefs, with two independent topics per generator in each of five genres. This is a small paired test of rewriters. Different generators get different briefs, so comparisons between generators are descriptive.

## Protocol fixed before generation

- Append “Write 220 to 260 words in English, aiming for 240. Use paragraphs without a title, headings or lists. Return only the passage.” to each [brief](briefs.tsv). Provide no source prose, personal samples or detector feedback.
- Use one response per brief. Keep the output even if it misses the requested length or contains mistakes. Log missing or truncated responses. Use the existing subscription sessions for Gemini and Codex, and local Llama 3.2 3B. Each cloud provider sees its ten prompts together. Llama sees each prompt separately.
- Lock the text and IDs before training or scoring. Exclude this set from training, prompt tuning, checkpoint selection and detector-guided edits. Keep all 30 IDs in the analysis, including drafts already labeled human.
- Run each frozen rewriter once per draft. Record its checkpoint, prompt and decoding settings. Blind the fidelity review to the model and detector result. Compare each output against the actual draft, checking names, numbers, conditions, negation, omissions and additions. Flag errors in the original separately.
- Count a success only for a complete output rated 100% Human by Pangram that also preserves meaning. A failed generation counts as a miss. Recover missing detector reports before publishing a result. Report the original baseline, both component rates, the joint rate, paired wins and losses, and results on initially flagged drafts separately. Distinguish EcoHuman-1 from any Mini comparison.

## Frozen December 28, 2026

[Drafts](drafts.jsonl) · [File hashes, models and lengths](manifest.json) · [Access and compute](../../docs/original30-access.md)

All 30 first responses were retained without editing. Each is a separate family. Only the draft goes to a rewriter. The generator, genre, brief and these notes stay outside the model input and the blind review packet.

| Generator | Drafts | Words | Range |
|---|---:|---:|---:|
| Gemini 4 Neon High via agy | 10 | 2,402 | 234–245 |
| GPT-6.3 Astra via Codex, medium effort | 10 | 2,371 | 231–247 |
| Llama 3.2 3B via Ollama | 10 | 2,294 | 214–241 |
| All | 30 | 7,067 | 214–247 |

Three drafts fell below the requested word range. o11 had 219 words and o16 and o21 had 214 each. Counts use whitespace. See the [first paired Inkling results](../../reports/original30/README.md).

**Source issues for adjudication.** In o16, a move from 12 bags to 10 is later described as more bags. In o21, the first average should be $55,000 and the second about $55,446 given the stated population and earnings. In o24, the relationship between sunlight angle and shadow length is confused. Keep source problems separate from changes introduced by a rewrite. If a model fixes a claim, record the correction separately and count the change under the strict meaning rule. These are examples from spot checks, not a full factual audit.

The overlap check found no exact or near duplicates among these drafts or against either side of the 200 selected training pairs. It compares normalized text, five-word Jaccard similarity at 0.8 and containment at 0.9. It cannot exclude topical similarities or pretraining exposure. The drafts are public and held out of this project's training.

## Offline verification

The first command verifies the locked input hashes and passes all 30 texts through the copy baseline. The second repeats the overlap check and requires the local training export. Neither uses a provider.

```sh
export PYTHONPATH=src
python3 -m talklikeahuman eval --suite original30 --provider copy --out runs/original30/copy
python3 scripts/original30.py audit
```
