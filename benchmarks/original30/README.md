# Original30

Thirty new English drafts written from briefs, with two independent topics per generator in each of five genres. This is a small paired test of rewriters. Different generators get different briefs, so comparisons between generators are descriptive.

## Protocol fixed before generation

- Append “Write 220 to 260 words in English, aiming for 240. Use paragraphs without a title, headings or lists. Return only the passage.” to each [brief](briefs.tsv). Provide no source prose, personal samples or detector feedback.
- Use one response per brief. Keep the output even if it misses the requested length or contains mistakes. Log missing or truncated responses. Use the existing subscription sessions for Gemini and Codex, and local Llama 3.2 3B. Each cloud provider sees its ten prompts together. Llama sees each prompt separately.
- Lock the text and IDs before training or scoring. Exclude this set from training, prompt tuning, checkpoint selection and detector-guided edits. Keep all 30 IDs in the analysis, including drafts already labeled human.
- Run each frozen rewriter once per draft. Record its checkpoint, prompt and decoding settings. Blind the fidelity review to the model and detector result. Compare each output against the actual draft, checking names, numbers, conditions, negation, omissions and additions. Flag errors in the original separately.
- Count a success only for a complete output rated 100% Human by Pangram that also preserves meaning. A failed generation counts as a miss. Recover missing detector reports before publishing a result. Report the original baseline, both component rates, the joint rate, paired wins and losses, and results on initially flagged drafts separately. Distinguish EcoHuman-1 from any Mini comparison.
