"""Network-free contract test. Synthetic scores, real SDK datums and autograd."""

from types import SimpleNamespace
from .engine import Loop


def done(**kwargs):
    return SimpleNamespace(result=lambda: SimpleNamespace(**kwargs))


class Simulator:
    def __init__(self, sdk):
        self.sdk = sdk
        self.step = 0
        self.checkpoints = {}
        self.updates = 0
        self.restores = []

    def forward(self, batch, loss):
        import numpy as np

        assert loss == "cross_entropy"
        outputs = []
        for d in batch:
            target = d.loss_fn_inputs["target_tokens"].to_numpy()
            weight = d.loss_fn_inputs["weights"].to_numpy()
            assert d.model_input.length == len(target) == len(weight)
            assert np.all(np.diff(weight) >= 0) and weight[0] == 0 and weight[-1] == 1
            assert target[-1] == 200006
            scores = (
                -3.0 - (target % 17) * 0.01 + self.step * (target % 3) * 0.0001
            ).astype("float32")
            outputs.append({"logprobs": self.sdk.TensorData.from_numpy(scores)})
        return done(loss_fn_outputs=outputs)

    def forward_backward(self, batch, loss):
        return self.forward(batch, loss)

    def forward_backward_custom(self, batch, custom):
        import torch

        outs = self.forward(batch, "cross_entropy").result().loss_fn_outputs
        lps = [torch.tensor(x["logprobs"].to_numpy(), requires_grad=True) for x in outs]
        loss, metrics = custom(batch, lps)
        loss.backward()
        for i, (x, d) in enumerate(zip(lps, batch, strict=True)):
            mask = torch.tensor(d.loss_fn_inputs["weights"].to_numpy()) > 0
            if not (
                torch.all(x.grad[~mask] == 0)
                and torch.all(x.grad[mask] * (-1 if i % 2 == 0 else 1) > 0)
            ):
                raise ValueError("unmasked or wrong-sign DPO gradient")
        return done(metrics=metrics)

    def optim_step(self, config):
        assert config.learning_rate > 0
        self.step += 1
        self.updates += 1
        return done()

    def save_state(self, name):
        self.checkpoints[name] = self.step
        return done(path=name)

    def load_state(self, path):
        self.step = self.checkpoints[path]
        self.restores.append(path)
        return done()

    def save_weights_for_sampler(self, name):
        return done(path="mock/" + name)


def run(plan, out):
    import fireworks.training.sdk as sdk

    trainer = Simulator(sdk)
    loop = Loop(trainer, sdk, out)
    loop.log("simulation", synthetic_scores=True)
    loop.run(plan, "compare")
    if trainer.restores != ["sft", "sft"] or trainer.updates != len(plan.sft) + 2 * len(
        plan.paired
    ):
        raise RuntimeError("incomplete rehearsal")
    print(
        "Offline rehearsal passed", trainer.updates, "simulated steps", trainer.restores
    )
