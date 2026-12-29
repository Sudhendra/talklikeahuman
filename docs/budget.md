# Budget and stop rules

> Historical v1 work. The [active protocol](original-idea.md) supersedes the proposed next steps here.

Estimates in USD at December 28, 2026. These are marginal usage estimates, excluding labor, electricity, tax and any required account top-up. No provider balance or account eligibility is assumed. No jobs have been launched.

**Recommendation. Start with a $0 API budget.** Use local models to create drafts, review a stratified sample by hand and use the eligible Fireworks training sampler. If local data is too noisy, consider a $2 inference limit for the pilot. Keep commercial detector spending at zero until the model wins a blind comparison. These amounts are proposals, not spending authorization.

## Scenarios

Each row is an alternative. The second and third include a 25% allowance for additional inference usage, rounded up to cents. Counts refer to attempted source documents before filtering.

| Scenario | Paid usage | Estimated usage cost |
|---|---|---:|
| Local pilot | Local generation, manual checks, free-tier training and eligible checkpoint evaluation | $0 |
| Hosted pilot | 500 sources, two GLM drafts each, 1,000 GLM screening calls, 100 Inkling baseline requests | $1.35 |
| Hosted expansion | 5,000 sources, two GLM drafts each, 10,000 GLM screening calls, 100 Inkling baseline requests | $12.15 |
| Optional Pangram snapshot | 50 outputs × 518 words at the linear rate, one model | $12.95 |
| Optional paired Pangram comparison | Same 50 inputs for two models at 518 output words each | $25.90 |

A paired detector check on **20 preselected 200-word texts × two arms costs about $4** at the linear rate. Pangram lists a $5 minimum prepaid credit purchase plus applicable tax. Actual word counts and billing granularity matter. Check existing included API credits before buying any. Use these small samples for diagnostics only.

## Assumptions you can change

- [GLM-5.3-Flash](https://fireworks.ai/models/fireworks/glm-5p3-flash) standard inference costs $0.15 input and $0.50 output per million tokens. Allow 800 input and 900 total billable output tokens per draft, plus 1,600 input and 300 output per screening call. Screening is triage. A model judging its own work is insufficient for the final evaluation.
- [Inkling 2 Small](https://fireworks.ai/models/fireworks/inkling-2-small) standard inference costs $0.30 input and $1.00 output per million tokens. Budget 800 input and 900 output per baseline example. This assumes standard inference endpoint billing, separate from training sampler prices.
- [Pangram API](https://www.pangram.com/solutions/api) lists $0.05 per 100 words. The [December HumanizerEval inputs](https://www.humanizereval.com/methodology/) average 518 words. Replace this proxy with measured output lengths. The estimate excludes any other detectors.
- For the hosted pilot, GLM drafting costs $0.570, screening $0.390 and Inkling $0.114. Multiply $1.074 by 1.25 to get $1.3425. A 25% reserve cannot guarantee the bill. Count reasoning, retries and rejections. At 50% source acceptance, 500 accepted sources require about 1,000 attempts. Measure yield on 25 sources before scaling.
- Local options include already downloaded Ollama Llama 3.2 3B weights and a cached MLX Qwen3 4B Instruct 4-bit snapshot. Runtime compatibility and speed still need a smoke test. Use only data and model outputs cleared for the intended training and release. A local rules-only fixture path needs neither model.
- No hosted EcoHuman inference, GPU rentals, paid human ratings, paid teacher subscriptions, external judge panel, or official leaderboard submission is included. [HumanizerEval submission](https://www.humanizereval.com/submit/) involves 350 detector scans and 150 judge calls per 50-output entry. Price that separately before submission. Do not extrapolate from Pangram alone.

Run these commands from the project root. The script uses the Python standard library and makes no requests.

```sh
python3 scripts/estimate_cost.py
python3 scripts/estimate_cost.py --sources 500 --checks 1000 --baseline 100
python3 scripts/estimate_cost.py --sources 5000 --checks 10000 --baseline 100
python3 scripts/estimate_cost.py --scans 50 --words 518
python3 scripts/estimate_cost.py --scans 40 --words 200
```

## Keep the free path free

[Fireworks announced free training through January 7, 2027](https://fireworks.ai/blog/train-inkling-2-small-and-glm-5.3-flash-for-free). Its [free-tier documentation](https://docs.fireworks.ai/fine-tuning/training-api/free-training) covers trainer tokens and sampling from that run's checkpoints while active. One free run per model per account, lower priority, subject to account quota. There is no published token cap. Base sampling without a run checkpoint and sampling expired sessions are paid. Serving and standalone data generation are outside this offer.

1. Default to offline mode. Require explicit free mode to create a session. Check offer, model, SDK and account quota before each run. Stop if the free tier cannot be confirmed. Recheck eligibility after January 6 or on any pricing change.
2. Set `training_tier="free"` on every training client. Take a step-zero snapshot. Verify that it is unchanged from initialization and eligible for free checkpoint sampling. If unavailable, omit that baseline or budget for standard inference separately. Never silently use a bare base sampler.
3. Generate and cache planned predictions before closing the active session. Keep state, sampler path, prompt revision, completion text and usage locally. Close in a finally block. Exclude dedicated deployments, SMI fallback, automatic promotion and unlimited retries.
4. For a later authorized paid run, cap at the lower of the approved project and provider limits. Atomically reserve the maximum cost of each request including output cap and all in-flight calls. Reconcile actual usage with [Fireworks usage reports](https://docs.fireworks.ai/accounts/exporting-usage-and-costs). Treat unknown usage as spent until resolved. Halt on stale prices, missing rate, expired session or exhausted balance. Never auto-reload.
5. The offline calculator is an estimator. Runtime enforcement and tests belong in the first harness milestone.
