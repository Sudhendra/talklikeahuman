# Running the comparison at zero additional spend

Checked December 28, 2026. These checks used public documentation, a read-only Fireworks account query and local hardware information. No model download, training run, rewrite or detector scan was performed for this check.

## Inkling 2 Small

[Fireworks lists free training through January 7](https://fireworks.ai/blog/train-inkling-2-small-and-glm-5.3-flash-for-free). The [free tier](https://docs.fireworks.ai/fine-tuning/training-api/free-training) permits one active free run per eligible model per account with lower scheduling priority. The project pins SDK 1.2.44 and explicitly selects the free tier. The account was ready with unused training capacity and no active Inkling session. This does not guarantee admission.

Generate all 30 rewrites from the chosen checkpoint **while its free session is active**. Fireworks bills standalone base sampling and sampling after the session ends. The current [training runner](fireworks.md) scores supplied tokens, saves checkpoints and cleans up its session. Add checkpoint generation and save the outputs before cleanup if the experiment must remain free. Do not launch yet. The existing data clearance and free tier checks still apply.

## Eco Humanizer

| Option | What the check established |
|---|---|
| [Eco web app](https://eco.ai/) | [Usage limits](https://eco.ai/help/usage-limits) include Humanizer in a shared daily allowance on the free account. It resets at midnight UTC. The documentation does not specify a count of rewrites or identify the checkpoint. Report results as Eco web Humanizer unless the version is confirmed. |
| [EcoHuman-1](https://huggingface.co/ecogpt/humanizer-v195b) by [EcoGPT](https://ecogpt.com) | The 122.6B model is available for noncommercial research under the terms on its model card. The [Apple Silicon guide](https://huggingface.co/ecogpt/humanizer-mini-14b-MLX-4bit) lists a 53.7 GB three-bit version for 64 GB Macs. The local machine has 24 GiB of unified memory and about 20 GiB of disk free. No verified free hosted endpoint for this exact checkpoint was found. |
| [EcoHuman Mini 14B MLX 4-bit](https://huggingface.co/ecogpt/humanizer-mini-14b-MLX-4bit) | The publisher lists this smaller model for 16 GB Macs. Its roughly 8 GB weights should fit here. Use it for a reproducible local comparison under its own name and review the model card's terms and attribution requirements. It is a separate distilled model. |

For a claim about EcoHuman-1 itself, use confirmed access to that checkpoint. Record its revision and quantization. Do not mix the web service and a local model in one set of 30 results.
