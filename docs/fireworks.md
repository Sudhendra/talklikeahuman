# Inkling training integration

[Research audit](../reports/preflight/README.md) · [Frozen preflight](../reports/preflight/inkling.json) · [Training data](../reports/scale/full/README.md) · [Adaptation credits](../third_party/infer-climb/README.md)

## Eligibility and boundaries

Fireworks [announced free training through January 7](https://fireworks.ai/blog/train-inkling-2-small-and-glm-5.3-flash-for-free). The [free tier documentation](https://docs.fireworks.ai/fine-tuning/training-api/free-training) lists Inkling 2 Small and GLM 5.3 Flash, one active free run per model per account, with spare-capacity scheduling. The read-only check on December 28, 2026 found a ready account, 0/32 serverless training slots used and no active Inkling session. The separate serverless adapter quota was 3/3. No model was promoted, deleted or deployed. A read-only check cannot guarantee admission.

This integration targets Inkling only. The session factory passes training_tier="free" explicitly. There is no paid fallback, sampler call, auto-promotion, deployment, or detector client. The local date gate stops new runs after January 7, 2027 UTC. Recheck provider terms before live use. The displayed quota concerns concurrency, not dollars. The service decides availability.

[Serverless training](https://docs.fireworks.ai/fine-tuning/training-api/free-training) covers trainer tokens and in-session checkpoint rollouts on the free tier. Standalone base sampling and rollouts after session expiration or deletion can cost money. The engine only scores supplied candidate tokens and saves checkpoints. Free-form generation for final human or detector evaluation remains separate. To leverage included rollout sampling, that evaluation must run from an active session's own checkpoints before cleanup. Do not point infer-climb's standalone sampler at expired runs.

## Offline path

Use Python 3.11+ and install the optional train dependencies with `python -m pip install -e '.[train,dev]'` in an isolated environment. The SDK is pinned to the tested infer-climb version 1.2.44. The codec checks hashes of the cached tokenizer and chat template from [Inkling revision 885d78b](https://huggingface.co/thinkingmachines/Inkling-2-Small/tree/885d78bfca61a7e9a498e33cfa7ad35850533b8c). No local model weights are required. Use the repository root and the private data cache produced by the [builder](../reports/scale/full/methods.md). A fresh clone contains no licensed article corpus.

```sh
export PYTHONPATH=src
.venv/bin/python -m talklikeahuman.train plan
.venv/bin/python -m talklikeahuman.train rehearse --out runs/my-rehearsal
python3 -m pytest -q
```

The default is offline. Rehearsal uses real SDK data structures and PyTorch gradients against synthetic log probabilities. It does not instantiate a service client. On the complete preview, 63 simulated updates succeeded. Both preference arms restored the same simulated checkpoint, had an initial loss near ln(2), and used 606 unique fixed reference scores. The mock has no predictive value. Live API compatibility and quality are untested.

## Run design

- Seed 42. Rank and alpha 32. Train attention and MLP adapters with a frozen output head. Use Inkling's no-thinking template, assistant-only next-token targets and EOS. Fail on a template mismatch, changed data, an overlong sequence or a zero-token validation set. The original infer-climb run once reported zero validation tokens. This version computes weighted NLL from per-token scores directly.
- Two supervised and two preference families per community are reserved as development data. No original row is deleted. Train on 161 supervised sources for one epoch, 11 steps at up to 16 rows and 32k tokens. Cosine LR decays from 1e-4 to 1e-5 after one warmup step. Maximum encoded sequence was 1,622 tokens against an 8,192 cap.
- Cache assistant log-probability sums for both arms from the same supervised checkpoint. Weight-only restore resets optimizer state before each arm. DPO uses beta 0.1, LR 1e-5 and 26 updates over 101 families per arm. Both use Adam, weight decay 0.01 and gradient clipping at 1. Pack four complete families at most, respecting the larger of the two token costs. The control and reversal arms have 308,930 and 308,942 total sequence tokens. Both have 143,322 assistant tokens.
- Evaluate base, supervised, control and reversal on both the 20 held-out reversal families and 12 balanced probes. Log events, state paths, sampler snapshot paths and local reference scores in the new run directory. The trainer cleans up only the session it created. A hard interruption can leave a session active. Check the dashboard before retrying. There is no automatic resume.

## Explicit network actions

A read-only check uses `PYTHONPATH=src .venv/bin/python -m talklikeahuman.train.account --env-file ../infer-climb/env`. Only the named API key is read. Alternatively set FIREWORKS_API_KEY in the environment. Never commit the key.

These are live modes, none executed for the preflight. Choose a fresh ignored output directory. Each uses one serverless session and requires `--execute-free`. For example, the one-update synthetic smoke test is `PYTHONPATH=src .venv/bin/python -m talklikeahuman.train smoke --execute-free --env-file ../infer-climb/env --out runs/inkling-smoke`. It validates a small synthetic example, updates once and saves and reloads its state.

The `sft` and `compare` commands additionally require `--data-cleared` to attest that corpus permissions and quality were checked. Use `compare` directly for the controlled study. It includes SFT and both DPO branches, in sequence, in one session. Running `sft` first is unnecessary. Before substantive training, address the shortcut and provenance issues in the research audit and regenerate the manifest for any approved data changes.
