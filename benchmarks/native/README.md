# Native-draft pairs: 200-pair trial

[Why](../../reports/objective/README.md) · [Builder](../../scripts/native_pairs.py)

Frozen on December 29, 2026, before any draft was generated. This tests whether we can build pairs of **an AI's own draft** and **a human piece making the same points**. No training.

## Recipe

1. **Human side.** English web pages from FineWeb crawls dated 2014 to 2021, 130 to 420 words, at least three paragraphs, one page per site. A model labels the kind of writing and rejects boilerplate, spam, news, encyclopedia text and fragments. The human text is never reworded.
2. **Points.** One model lists every claim, amount, condition and degree of certainty, in shuffled order.
3. **Drafts.** Each human piece is drafted twice, by two different model families, from the list alone. Drafting models never see the original. The request style varies.
4. **Two-way check.** A model from a different family than the drafter compares draft and original. Anything missing, added or changed is listed. One repair is allowed, using corrected points only.
5. **Keep** a pair only if the check is clean after that.

**Drafting models:** Gemini 4 Neon High, GPT-6.3 Astra, and Qwen3 4B running locally. GLM and Inkling wait for a training session, because running them outside one is billed. Claude is not used to select, label or write any training text. It may audit the finished trial.

**Before the trial batch:** a dry run on six pieces checked the prompts. It showed the note-taker swapping plain words for odd synonyms that leaked into drafts, so the note and draft prompts were tightened. A second batch of pages was labeled to fill thin kinds, picked by a simple word signal for advice, how-to, explainer and review writing. The dry-run drafts are not in the trial. Repairs to Qwen drafts are made by Astra, and repairs to other drafts by their own model.

## Good enough to scale

- At least 60% of attempted pairs are kept.
- In a blind audit of 40 kept pairs, at least 36 really make the same points.
- At least six kinds of writing have 10 or more kept pairs.
- A median four-word overlap between draft and human text of at most 0.10, so the drafts are not copies.

The audit mixes in 10 planted drafts that failed their first check, to show whether the auditors catch real differences.

Source texts, points and drafts stay in ignored `data/`. FineWeb is released under ODC-By, but each page keeps its author's rights, so no text is republished here.
