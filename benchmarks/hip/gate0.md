# Gate 0: is the diagnosis right?

[Proposal](../../reports/objective/README.md) · [Stage 1](README.md)

Approved and frozen on December 29, 2026, before any scan. The claim under test: the stage 1 model already writes like a person when a person supplied the content, and struggles when an AI did.

**Test A, 24 scans, about 46 credits.** One rewrite at temperature 1.0 for each of the 24 held-out pairs sampled in stage 1. Their inputs are machine paraphrases of human text. All 24 are uploaded, none dropped. A pass is 100% Human Written on Pangram 4.2.

| Passes | Reading |
|---:|---|
| 17 or more | Diagnosis supported. Build the new pairs first |
| 10 to 16 | Mixed. Build pairs and judge together |
| 9 or fewer | The model still carries its own accent. Judge first |

**Test B, one scan, about 3 credits.** The owner rewrites the orchestra column by hand, without AI help, keeping every claim, amount and degree of certainty. One blind meaning check, then one scan. If it is faithful and flagged, that is evidence that Pangram reacts to the content of this piece. One text cannot settle it.

**Limits.** The held-out texts are mostly news, Wikipedia and abstracts, and shorter than the pilot drafts. Genre and length differ along with who supplied the content, so a pass supports the diagnosis without proving it. The final-checkpoint comparison is 9 of 32 on the Astra drafts.

The owner uploads and reads the results by hand. No script touches Pangram.
