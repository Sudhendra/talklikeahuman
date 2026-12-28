"""Fireworks LoRA training. SFT loop adapted from infer-climb (Apache-2.0)."""

import json
import math
from datetime import date, datetime, timezone
from contextlib import contextmanager
from importlib.metadata import version
from .account import URL, BASE, confirm_run, inspect_account
from .codec import cosine_lr
from ..core import digest


def free_gate(account, today):
    if today > date(2027, 1, 7):
        raise RuntimeError("Recheck free offer before running")
    quota = account["quotas"]["serverless-training-concurrent-runs"]
    if account["state"] != "READY" or not 0 <= quota["used"] < quota["limit"]:
        raise RuntimeError("No confirmed training capacity")
    if any(
        n and state not in {"EXPIRED", "DELETED"}
        for state, n in account["inkling_sessions"].items()
    ):
        raise RuntimeError("Unresolved Inkling session")


@contextmanager
def session(sdk, token, account, today):
    free_gate(account, today)
    service = sdk.FiretitanServiceClient(api_key=token, base_url=URL)
    try:
        trainer = service.create_lora_training_client(
            base_model=BASE,
            rank=32,
            alpha=32,
            train_mlp=True,
            train_attn=True,
            train_unembed=False,
            seed=42,
            training_tier="free",
        )
        yield service, trainer
    finally:
        try:
            if service.training_session_id:
                service.delete_training_session()
        finally:
            service.close()


def scores(out, batch):
    result = []
    for item, seq in zip(out.loss_fn_outputs, batch, strict=True):
        logp = item["logprobs"].to_numpy().reshape(-1)
        if len(logp) != len(seq.ids) - 1 or seq.response <= 0:
            raise ValueError("missing target log probabilities")
        selected = logp[seq.prompt - 1 :]
        if not all(math.isfinite(x) and x <= 1e-5 for x in selected):
            raise ValueError("invalid log probabilities")
        result.append(math.fsum(selected))
    return result


def preference_loss(logp, seqs, reference, beta=0.1):
    import torch

    if not seqs or len(seqs) % 2:
        raise ValueError("unpaired DPO")
    sums = []
    for lp, seq, ref in zip(logp, seqs, reference, strict=True):
        if lp.numel() != len(seq.ids) - 1:
            raise ValueError("target shape mismatch")
        sums.append(lp.reshape(-1)[seq.prompt - 1 :].sum() - ref)
    rewards = torch.stack(sums)
    margin = beta * (rewards[::2] - rewards[1::2])
    loss = torch.nn.functional.softplus(-margin).mean()
    if not torch.isfinite(loss):
        raise ValueError("nonfinite DPO loss")
    return loss, {"dpo_loss": loss.item(), "margin": margin.mean().item()}


def arm_batches(paired, i):
    return [[seq for family in batch for seq in family[i]] for batch in paired]


def fingerprint(seq):
    return digest([seq.prompt, seq.ids])


class Loop:
    def __init__(self, trainer, sdk, out):
        self.trainer, self.sdk, self.out = trainer, sdk, out

    def log(self, event, **data):
        with (self.out / "events.jsonl").open("a") as f:
            print(json.dumps(dict(event=event, **data), allow_nan=False), file=f)

    def datums(self, seqs):
        return [s.datum(self.sdk) for s in seqs]

    def forward(self, batch):
        return scores(
            self.trainer.forward(self.datums(batch), "cross_entropy").result(), batch
        )

    def validation(self, batches):
        total, tokens = 0.0, 0
        pending = [
            self.trainer.forward(self.datums(b), "cross_entropy") for b in batches
        ]
        for batch, future in zip(batches, pending, strict=True):
            total -= sum(scores(future.result(), batch))
            tokens += sum(x.response for x in batch)
        if tokens <= 0 or not total > 0:
            raise ValueError("empty or invalid validation")
        return dict(nll=total / tokens, response_tokens=tokens)

    def submit_step(self, lr):
        return self.trainer.optim_step(
            self.sdk.AdamParams(learning_rate=lr, weight_decay=0.01, grad_clip_norm=1.0)
        )

    def sft(self, batches, val):
        self.log("base", **self.validation(val))
        # The SDK assigns consecutive training sequence IDs at submission.
        # Enqueue the fixed schedule in order without a new queue wait per RPC.
        pending = []
        for i, batch in enumerate(batches, 1):
            lr = cosine_lr(
                i, len(batches), 1e-4, 1e-5, max(1, round(0.05 * len(batches)))
            )
            backward = self.trainer.forward_backward(
                self.datums(batch), "cross_entropy"
            )
            pending.append(
                (lr, sum(x.response for x in batch), backward, self.submit_step(lr))
            )
        for i, (lr, tokens, backward, step) in enumerate(pending, 1):
            backward.result()
            step.result()
            self.log("sft", step=i, lr=lr, response_tokens=tokens)
        self.log("sft_validation", **self.validation(val))

    def save(self, name):
        path = self.trainer.save_state(name).result().path
        if not path:
            raise ValueError("missing checkpoint path")
        self.log("state", name=name, path=path)
        sampler = self.trainer.save_weights_for_sampler(name + "-eval").result().path
        if not sampler:
            raise ValueError("missing sampler checkpoint path")
        self.log("snapshot", name=name, path=sampler)
        return path, sampler

    def diagnostic(self, label, batches):
        deltas = []
        for batch in batches:
            lp = self.forward(batch)
            deltas.extend(a - b for a, b in zip(lp[::2], lp[1::2], strict=True))
        both = sum(
            a > 0 and b > 0 for a, b in zip(deltas[::2], deltas[1::2], strict=True)
        )
        self.log(
            "forced_choice",
            label=label,
            pairs=len(deltas),
            correct=sum(d > 0 for d in deltas),
            families_both=both,
            ties=deltas.count(0),
            margins=deltas,
        )

    def reference(self, plan, path):
        # Freeze once before any preference update. Shared prompts use a single entry.
        refs = {}
        for i in range(2):
            for batch in arm_batches(plan.paired, i):
                pending = {
                    fingerprint(s): s for s in batch if fingerprint(s) not in refs
                }
                if pending:
                    refs.update(
                        zip(pending, self.forward(list(pending.values())), strict=True)
                    )
        payload = dict(checkpoint=path, plan=digest(plan.report), scores=refs)
        (self.out / "reference.json").write_text(json.dumps(payload, allow_nan=False))
        self.log("frozen", sequences=len(refs), digest=digest(payload))
        return refs

    def dpo(self, label, batches, refs):
        for step, batch in enumerate(batches, 1):
            ref = [refs[fingerprint(s)] for s in batch]
            metrics = {}

            def custom(data, logps):
                loss, m = preference_loss(logps, batch, ref)
                metrics.update(m)
                return loss, m

            self.trainer.forward_backward_custom(self.datums(batch), custom).result()
            if not metrics:
                raise ValueError("custom loss was not executed")
            if step == 1 and abs(metrics["dpo_loss"] - math.log(2)) > 0.02:
                raise ValueError("reference mismatch at initialization")
            self.submit_step(1e-5).result()
            self.log(label, step=step, **metrics)

    def run(self, plan, stage, rollout=None):
        if stage not in ("sft", "compare", "smoke"):
            raise ValueError("unknown stage")
        probes = arm_batches(plan.probes, 1)
        standalone = stage == "sft" and "pangram_sft_digest" in plan.report
        if stage != "smoke" and not standalone:
            self.diagnostic("base-reversal", probes)
            self.diagnostic("base-binding", plan.binding)
        self.sft(plan.sft, plan.validation)
        path, snapshot = self.save("sft")
        if rollout:
            rows = rollout(snapshot)
            count = sum(x["status"] == "ok" for x in rows)
            self.log("rollouts", complete=count, attempted=len(rows))
            if stage == "smoke" and count != 1:
                raise RuntimeError("Invalid smoke response")
        if stage == "smoke":
            self.trainer.load_state(path).result()
            self.log("reload", **self.validation(plan.validation))
            return
        if standalone:
            return
        self.diagnostic("sft-reversal", probes)
        self.diagnostic("sft-binding", plan.binding)
        if stage == "sft":
            return
        refs = self.reference(plan, path)
        for i, label in enumerate(("control", "reversal")):
            # Weight-only restore resets Adam moments for BOTH arms.
            self.trainer.load_state(path).result()
            self.dpo(label, arm_batches(plan.paired, i), refs)
            self.log(label + "_validation", **self.validation(plan.validation))
            self.diagnostic(label + "-reversal", probes)
            self.diagnostic(label + "-binding", plan.binding)
            self.save(label)


def live(plan, stage, token, out):
    if version("fireworks-ai") != "1.2.44":
        raise RuntimeError("unverified SDK version")
    import fireworks.training.sdk as sdk

    import httpx
    from .rollout import generate
    from ..eval import original30

    rows = None
    if stage == "smoke":
        rows = [
            dict(
                id="smoke",
                draft="The museum will commence operations at ten on Saturday.",
            )
        ]
    elif stage == "sft" and "pangram_sft_digest" in plan.report:
        rows = original30()
    account = inspect_account(token)
    with session(sdk, token, account, datetime.now(timezone.utc).date()) as (
        service,
        trainer,
    ):
        loop = Loop(trainer, sdk, out)
        loop.log(
            "session",
            tier="free",
            model=BASE,
            run=trainer.run_id,
            plan=digest(plan.report),
        )
        with httpx.Client(
            base_url="https://api.fireworks.ai/v1/",
            headers={"Authorization": "Bearer " + token},
            timeout=20,
            trust_env=False,
        ) as client:
            confirm_run(client, service.training_session_name, trainer.run_id)

            def rollout(snapshot):
                return generate(service, trainer, client, sdk, snapshot, rows, out)

            loop.run(plan, stage, rollout if rows else None)
