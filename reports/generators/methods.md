# Generator comparison protocol

December 28, 2026 · exploratory paired study · [interactive review](index.html)

We want a generator that produces realistic **inputs** for a rewriter. The target is the original passage. An unchanged input can preserve every fact but teach almost nothing about editing. Conversely, an exaggerated rewrite may give the student a source that no longer supports the target. This experiment only measures candidate quality. It cannot establish whether a student improves after training.

## Data and generation

- Use the same 25 [short synthetic passages](../../pilot/sources.tsv), five per domain, and four [prompt variants](../../src/talklikeahuman/core.py) as the first run. The reference passages were written by Codex. Each is 32–40 words. There are no genuine human references or long documents in this comparison.
- Reuse all 100 Llama 3.2 3B Q4_K_M generations from the first local run, before filtering and repairs. See [local provenance](../../pilot/provenance.json). No Llama output was regenerated.
- Run Gemini 4 Neon High through Antigravity CLI and GPT-6.3 Astra at medium effort through Codex CLI, using the signed-in subscription sessions. Four generation calls per service, one per prompt variant. The 25 prompts in each call share context. Llama originally saw each prompt separately. Service-side sampling settings were not matched.
- Give each CLI this instruction followed by an ordered JSON array of ID and prompt objects.

> This is a batch of 25 independent text-editing prompts. Do not use tools, access files, or execute commands. For each item, follow its prompt independently. Put only the resulting passage in the value. Respond with a single valid JSON object mapping each original id to its edited string. No markdown, no other keys or explanation.

The per-item prompt hashes matched Llama's for all 100 slots. Stored outputs keep the raw text, source and prompt digests. The output files numbered 0–3 correspond to bureaucratic, wordy assistant, light formal and polished email. No prompt retries, content repairs, detector feedback or paid inference API calls were used.

## Review and screening

Each of the same two services reviewed every generator, including itself, in a separate session for each variant. This gives 600 assessments of 300 drafts. The review packets used different deterministic shuffles for both the source order and candidate positions. The reviewers saw the reference and all three candidates, without generator names. We used the original pilot's preface removal for all three. [The script](../../scripts/compare_generators.py) contains the complete grading rubric and packet generation logic.

- **Reviewer pass** means the model found no material semantic loss and no broken prose or stray commentary. Intentional stiffness and equivalent paraphrases are allowed. Either reviewer's objection is enough to exclude the candidate. Disagreement is preserved for audit. Reviewers may recognize their own style and have correlated errors. This is not a human preference study.
- **Eligible** requires both passes, the designated source anchor present literally once and its counterfactual alternative absent, a cleaned word count 70–130% of the source and a normalized word edit distance of at least 10%. The anchor is a case-sensitive substring check for data construction. Equivalent paraphrases can fail it. Edits use Levenshtein distance over case-folded word tokens divided by the longer sequence length. Punctuation-only changes do not count.
- These are exploratory engineering filters, selected during this analysis. The summary includes results for edit floors from 5% to 20%. Near copies and length alone do not determine whether an output sounds natural. The prior local pilot used a different single-reviewer procedure. Use the freshly graded Llama column for comparisons here.
- The bootstrap draws 25 source families with replacement 10,000 times with seed 42. All four variants and both generators stay together. The summary reports percentile endpoints and the observed difference in percentage points, Codex minus Gemini. Uncertainty covers the sampled passages only, conditional on these particular batches and judges.

## Reproduce offline

From the repository root, run `PYTHONPATH=src python3 scripts/compare_generators.py summarize`. This reads the frozen output and grade JSONL files. It verifies hashes and coverage, then writes [the audit](audit.csv), [summary](summary.json), [screened candidates](eligible.jsonl) and [the browser view](index.html). No service logins are needed. The optional prepare and collect steps are for new runs with raw CLI replies. Do not use them to overwrite this pilot.

Only synthetic evaluation material is included. Treat the screened file as a review shortlist. It has not gone through independent human review, split assignment, licensing checks for reuse at scale or training.
