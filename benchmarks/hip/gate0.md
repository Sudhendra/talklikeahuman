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

## Test A result, December 29, 2026

**All 24 are labeled Human.** The same checkpoint got 9 of 32 to 100% Human on the Astra drafts. By the frozen table the diagnosis is supported, so the new pairs come first.

- **Not yet confirmed at 100%.** Only the labels were read. In the hit-rate check, 1 of 21 Human labels turned out to be 96%. More than 7 of these 24 would have to fall short to change the reading.
- **Missing control.** The 24 machine paraphrases that went in were not scanned. If Pangram already calls some of them Human, the model deserves less credit.
- **Other differences remain.** These texts are shorter (90 to 280 words) and are mostly news, Wikipedia and abstracts. Genre or length could explain part of the gap.
- **Meaning was not checked** on these 24.

The owner uploaded the files and opened the results. The labels were read from a picture of that page. Cost: 46 credits. Test B, the hand rewrite, is still open.
