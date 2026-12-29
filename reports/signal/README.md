# What makes AI text detectable, and what to train

December 28, 2026 · [Scripts](../../scripts/signal) · [Active protocol](../../docs/original-idea.md)

**Status.** The findings are measured or cited. The training plan is a proposal. It changes where training targets come from, so it needs the owner's approval before the protocol changes. No Pangram checks, training runs or purchases were made for this report.

## Answer

AI text is detectable because post-training narrows a model onto one preferred way of writing. The evidence is a small bias in almost every word choice, spread over the whole passage. A single token's probability barely shows it. A language model reading the whole passage sees it easily.

Asking an aligned model to "sound human" draws another sample from the same narrowed distribution. Moving the distribution itself takes training on human-written targets, followed by sampling at full temperature.

## Why post-training leaves a mark

This is an idealized model of the process, not a measurement.

- A pretrained model minimizes cross-entropy on mostly human text. Its best solution is the human distribution, `p(x)`.
- Preference training favors outputs with a high reward `r(x)`. With a KL penalty of strength β, the ideal result is `q(x) ∝ p(x) · exp(r(x)/β)`.
- The best possible test between the two is then `log q(x)/p(x) = r(x)/β − constant`. **The detector's ideal signal is the reward itself.** What raters preferred is what gives the text away.

[Liu et al.](https://arxiv.org/abs/2604.21223) use this ratio, instruction-tuned over base, as a zero-shot detector. [Xu et al. at CMU](https://arxiv.org/abs/2605.19516) tested the consequence on Pangram and GPTZero. Pangram gave text from the Llama-3-8B base model a mean human probability of 98.8%, against 17.1% for the instruction-tuned version, both continuing human-written prefixes. Fine-tuning the instruction-tuned model on ordinary web text recovered much of the gap. Changing only the output layer did not reproduce their method's results, so the bias sits deeper than a list of suspicious words.

## What our own scans show

The texts are the 596 in this repository with saved Pangram 4.2 reports. TinyLlama 1.1B supplied the token statistics and hidden states. AUC is 0.5 for guessing and 1.0 for perfect separation.

| Test | Result |
|---|---:|
| Low perplexity, AI-written text vs all human text | AUC 0.55 |
| Eight token-probability statistics combined, human answer vs its AI edit | AUC 0.74 |
| Linear probe on hidden states, same pairs | AUC 0.999 |
| The same probe design using only the first 16 / 64 / 128 tokens | AUC 0.82 / 0.97 / 0.99 |
| AI edits with lower entropy than their own human original | 95% of 245 pairs |

**Token probability is part of the story, not the tell.** Within a matched pair the AI version is nearly always more predictable. Across different texts, topic and genre swamp that difference. Wikipedia is more predictable than Astra.

**The signal accumulates.** Sixteen tokens are ambiguous and 128 are nearly decisive. Fixing a few phrases leaves the rest of the evidence in place.

**Human variety matters as much as AI examples.** A probe trained only on forum answers wrongly flagged 41% of human-written Dolly answers and 54% of Wikipedia passages. Adding 140 of those human texts as negatives cut false alarms to 3–6%. It still flagged 28 of 30 drafts written from briefs, all four Astra drafts and all 16 longer Astra rewrites, with no text of those kinds in its training data.

### Limits

- The AI edits were asked to be wordier, which makes the paired test easier than real detection.
- The probe flagged only 14% of the 80-word Astra passages. Pangram flagged 21 of 22.
- It barely predicts which light edits Pangram lets through (AUC 0.58, interval 0.47–0.71, 22 passing edits). It imitates the general approach and is not a copy of Pangram.

## How Pangram classifies

Pangram has published most of this in its [Pangram 4 report](https://www.alphaxiv.org/abs/2607.pangram-4) and [4.2 model card](https://www.pangram.com/research/model-card/pangram-4-2). Version 4.2 keeps the architecture and refreshes the training data.

1. The backbone is an open-weight mixture-of-experts language model adapted with LoRA. They do not name it.
2. It reads windows of up to 512 tokens with 50% overlap. Each window is fed in twice, so every token is judged with the full window in view.
3. One head labels each token human, AI-assisted or AI-generated. Another scores the whole window in 15 steps. A third looks for mixed authorship and a fourth for humanizers.
4. A smoothing step (a conditional random field) joins the scores. Each sentence takes its majority label and short runs merge into their neighbors.
5. Training pairs each human document with an AI "mirror" on the same topic. Human texts that fool the model are mined, mirrored and added before retraining.

Three consequences follow for this project.

- **Topic and tone are weak levers.** Mirrors are built to cancel them.
- **Local edits get outvoted** by the window score, the sentence vote and the smoothing.
- **The score gives almost no direction.** In [Palmer's EcoHuman study](https://github.com/kbdevs/research/tree/HEAD/papers/humanizer-detection-coevolution), 94% of 1,344 Pangram 4.1 scores were below 0.05 or above 0.95. All 34 of our scanned Astra revisions came back 0% human, so Astra had nothing to climb.

[REA](https://rea.tools/get-started/) analyzes files on disk and pages in a local browser. Pangram's classifier runs on its servers, so REA would only show the web client. Pangram's [terms](https://www.pangram.com/terms-of-service) also bar circumventing features of the service. The useful form of reverse engineering here is a local stand-in trained on labeled text.

## Why the first Inkling run could not work

| | Our v1 | CMU method (HIP) | EcoHuman-1 first stage |
|---|---:|---:|---:|
| Training pairs | 200 | about 10,600–11,800 | 1,997 |
| Optimizer steps | 13 | about 660–735 (estimated) | 113 |
| Sampling temperature | 0.45 | 1.0 | 0.98 |
| Passes at inference | 1 | up to 10 | 1 |

The v1 pairs were not lazy copies. Their median four-word overlap was 0.09, under the 0.16 cutoff Palmer used to stop copying. The dose was tiny and the low temperature sharpened the output further. Palmer reports a 39-point swing in GPTZero pass rate from decoding settings alone on frozen weights.

## Proposed plan through January 7

**The original idea survives with a different teacher.** Iterate until a draft passes, then teach one model to do it in a single pass. Astra cannot be the teacher because it keeps sampling from its own narrowed distribution. A version of Inkling pulled back toward human text might be.

| Stage | Work | Continue only if |
|---|---|---|
| 1 · Dec 29–30 | Fine-tune Inkling on the [released CMU pairs](https://huggingface.co/datasets/YixuanEvenXu/HIP-training-and-evaluation-data), AI paraphrase in and human original out. Filter for meaning, length and overlap. About 660 steps, saving checkpoints. Sample at 1.0 and compare with 0.45. | At least 1 of 4 rewrites of the existing Astra pilot drafts scores 100% human on 4.2 with meaning intact |
| 2 · Dec 31–Jan 2 | Run that model for several passes on fresh AI drafts. Keep outputs that pass a local detector and a claim check. Train the original draft directly to the final version. | One pass beats stage 1 on held-out drafts, with facts preserved |
| 3 · Jan 3–5 | Reinforcement learning with free in-session rollouts. Reward the local detector's continuous score only when claims, length and format pass. Penalize drift from stage 2. | Spot checks on Pangram agree with the local score |
| 4 · Jan 6–7 | Freeze. Generate Original30 once while the free session is active. Scan and review blind. | |

The local detector would be [EcoSlop-9B](https://huggingface.co/ecogpt/dualdet-v3-9b), which has a Mac build and a head trained to predict Pangram 4.1. Its reported AUC on unseen generators and prompts is 0.86, so it can rank candidates but cannot declare success.

### What could sink it

- **Pangram 4.2 may have closed the gap.** The CMU paper predates Pangram 4, and EcoHuman-1's 86% was on 4.1. I found no published result on 4.2. Stage 1 tests this first.
- **Inkling may resist.** I found no base checkpoint for Inkling 2 Small. The CMU method worked on instruction-tuned Llama and Qwen and failed on GPT-4.1-nano through OpenAI's tuning service. Pangram 4 missed only 0.19% of text from the original Inkling.
- **Facts may slip.** Palmer's mixture-of-experts models with 3–12B active parameters stalled near 60% factual accuracy, against 87.5% for a 122.6B dense model. Inkling has 17B active.
- **One pass is harder than several.** In the CMU examples I read, round one was still flagged and round two passed.
- **Credits are tight.** 104 remain and Original30 needs about 90. The stage 1 gate costs about 12, leaving 92. Later spot checks need a renewed allowance.

If zero of four pass, the chance of missing a method that truly works half the time is about 6%. That would be reason to stop and rethink before using more credits.

## Reproduce

The labeled texts and cached model outputs stay in ignored folders. The scripts read TinyLlama, SmolLM2 and Dolly from the local Hugging Face cache and make no network requests.

```sh
mkdir -p runs/signal && cd runs/signal
python3 ../../scripts/signal/data.py
python3 ../../scripts/signal/lm.py TinyLlama/TinyLlama-1.1B-Chat-v1.0 tiny
python3 ../../scripts/signal/lm.py HuggingFaceTB/SmolLM2-135M-Instruct smol
python3 ../../scripts/signal/prefix.py
python3 ../../scripts/signal/features.py
python3 ../../scripts/signal/probe.py
python3 ../../scripts/signal/control.py
```
