# Private run source review

December 28, 2026. Scope limited to the single-purpose Inkling rewrite experiment. Training uses 200 paired inputs and targets. Twenty other answers are used for validation only. The supervised run omits the separate preference tasks.

## Source audit

I compared each selected answer with the public Stack Exchange answer returned by the [answers endpoint](https://api.stackexchange.com/docs/answers-by-ids) with the body included. All 220 matched after removing block quotations, preformatted blocks and markup, decoding HTML entities, case folding and ignoring punctuation and whitespace. This comparison can miss punctuation differences. Account IDs and the recorded license matched. I also checked the creation or last edit date against [the platform's licensing dates](https://stackoverflow.com/help/licensing).

| Source license | Training | Validation |
|---|---:|---:|
| [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/legalcode.en) | 8 | 0 |
| [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/legalcode.en) | 121 | 13 |
| [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en) | 71 | 7 |

The local attribution records preserve credited names, profiles, answer links, dates, license versions and modifications. Source formatting was removed. The original prose supplies the supervised response. Rephrased drafts supply the input. Reviewers' votes and detector values are excluded from the prompt and target. The [selection protocol](../scale/methods.md) excludes long quotations, contact details and several sensitive topics. The review cannot establish ownership of every embedded phrase.

## Use and limits

This is a private experiment comparing a specialized editor with EcoHuman. The private checkpoint is for evaluation only. The [OpenAI terms](https://openai.com/policies/terms-of-use/) restrict using output to develop competing models. The training inputs are edits made with the signed-in plan. The assistant loss is applied only to the original Stack Exchange prose and its end token. One validation input used [Gemini via Antigravity](https://antigravity.google/terms/). The frozen tests include outputs from three generators and supply no training labels.

[Fireworks describes fine-tuned models as private to the account](https://fireworks.ai/security). The [base model card](https://huggingface.co/thinkingmachines/Inkling-2-Small) lists Apache 2.0. No public model release, corpus redistribution, or commercial rights conclusion is covered here. Reassess relevant provider terms, third-party text, attribution and share-alike obligations before any such use. Keep the source texts, individual outputs, account IDs and checkpoint paths out of public commits.
