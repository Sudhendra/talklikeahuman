"""Write, check, patch: one answer whose hidden thinking holds a first rewrite and a list of its slips.

The voice is taught on the first rewrite with its wrong words left out. Facts are taught on the slip list, on the patched words,
and by a contrast between the wrong and the right words at the same spot. No human-sounding rewrite is penalized as a whole."""

import difflib
import re
from dataclasses import dataclass

from ..data import instruction

EFFORT = "low"  # thinking on: write, check, patch. "none": the one-shot rewrite
CLEAN = "No slips."
WEIGHTS = dict(voice=1.0, turn=5.0, slips=1.0, patched=3.0, copied=0.3)
TURN = "\n\nCheck:\n"  # after three updates the model wrote a first try and stopped here, so this turn gets extra weight
TAIL = 2  # shared words after a change, so that a pure insertion or deletion can still be compared


def words(text):
    return [(m[0], m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def changes(old, new, near=2):
    """Changed stretches as word ranges (old_from, old_to, new_from, new_to). Those close together are one change."""
    a, b = [w for w, *_ in words(old)], [w for w, *_ in words(new)]
    out = []
    for tag, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if out and i - out[-1][1] <= near:
            out[-1] = (out[-1][0], j, out[-1][2], m)
        else:
            out.append((i, j, k, m))
    return out


def spans(text, ranges):
    """Character spans of word ranges. An empty range has no span."""
    w = words(text)
    return [(w[i][1], w[j - 1][2]) for i, j in ranges if j > i]


def slip_list(slips):
    """What the draft says and what the rewrite made of it, one line each."""
    lines = [f"- Draft: {' '.join(s['draft'].split())} Rewrite: {' '.join(s['rewrite'].split())}" for s in slips]
    return "\n".join(lines) or CLEAN


def thinking(first, slips):
    return first + TURN + slip_list(slips)


def parts(hidden):
    """The first try and the slip list. No list if the model skipped the check."""
    first, turn, found = hidden.partition(TURN)
    return first, found if turn else None


@dataclass(frozen=True)
class Weighted:
    """Token ids with a weight for each. Only the answer side has weight."""

    ids: tuple[int, ...]
    weights: tuple[float, ...]

    def __len__(self):
        return len(self.ids)

    def datum(self, sdk):
        import numpy as np

        tensor = sdk.TensorData.from_numpy
        return sdk.Datum(
            model_input=sdk.ModelInput.from_ints(list(self.ids[:-1])),
            loss_fn_inputs=dict(
                target_tokens=tensor(np.asarray(self.ids[1:], dtype=np.int64)),
                weights=tensor(np.asarray(self.weights[1:], dtype=np.float32)),
            ),
        )


def render(codec, messages, generation, effort):
    return codec.template.render(messages=messages, add_generation_prompt=generation, reasoning_effort=effort)


def weigh(codec, full, prompt, marks):
    """marks are (from, to, weight) in characters. Later marks win. A token takes the weight of its last character."""
    got = codec.tok.encode(full, add_special_tokens=False)
    out = []
    for a, b in got.offsets:
        w = 0.0
        if b > prompt:
            for lo, hi, value in marks:
                if lo < b <= hi:
                    w = value
        out.append(w)
    if len(got.ids) > 8192 or not any(out):
        raise ValueError("over 8192 tokens, or nothing to learn from")
    return Weighted(tuple(got.ids), tuple(out))


def trajectory(codec, draft, first, slips, final, weights=WEIGHTS):
    """The whole answer: first rewrite and slips in hidden thinking, then the patched rewrite."""
    if "<|" in draft + first + final + slip_list(slips):
        raise ValueError("control token in the text")
    ask = instruction(draft)
    prompt = render(codec, ask, True, EFFORT)
    full = render(codec, [*ask, dict(role="assistant", reasoning_content=thinking(first, slips), content=final)], False, EFFORT)
    if not full.startswith(prompt):
        raise ValueError("template prefix drift")
    think = full.index(first, len(prompt))
    answer = full.rindex(final)
    moved = changes(first, final)
    marks = [(len(prompt), len(full), 1.0), (think, think + len(first), weights["voice"])]
    marks += [(think + a, think + b, 0.0) for a, b in spans(first, [(i, j) for i, j, _, _ in moved])]
    turn = think + len(first)
    marks += [(turn, answer - 1, weights["slips"]), (turn, turn + len(TURN), weights["turn"]), (answer, answer + len(final), weights["copied"])]
    marks += [(answer + a, answer + b, weights["patched"]) for a, b in spans(final, [(k, m) for _, _, k, m in moved])]
    return weigh(codec, full, len(prompt), marks)


def contrasts(codec, draft, first, final):
    """For each change, the same text up to that spot followed by the right words, and by the wrong ones. One-shot mode, so the first try improves too."""
    ask = instruction(draft)
    prompt = render(codec, ask, True, "none")
    a, b, out = words(first), words(final), []
    for i, j, k, m in changes(first, final):
        before = final[: b[k - 1][2]] if k else ""
        good, bad = final[len(before) : b[min(m + TAIL, len(b)) - 1][2]], first[a[i - 1][2] if i else 0 : a[min(j + TAIL, len(a)) - 1][2]]
        if not good.strip() or not bad.strip() or good == bad:
            continue
        pair = []
        for end in (good, bad):
            full = render(codec, [*ask, dict(role="assistant", content=before + end)], False, "none")
            at = full.rindex(before + end) if before + end in full else None
            if at is None:
                break
            pair.append(weigh(codec, full, len(prompt), [(at + len(before), at + len(before) + len(end), 1.0)]))
        if len(pair) == 2:
            out.append(tuple(pair))
    return out


def contrast_loss(logps, items, reference, beta=0.4, guard=5.0, limit=40.0):
    """Prefer the right words over the wrong ones relative to the starting copy. The guard stops the right words from becoming less likely.

    items alternate right, wrong. Summed log-probabilities, since a mean would drown a change of one to three words."""
    import torch

    if not items or len(items) % 2:
        raise ValueError("unpaired contrast")
    moved = []
    for lp, item, ref in zip(logps, items, reference, strict=True):
        w = torch.as_tensor(item.weights[1:], dtype=lp.dtype)
        if lp.numel() != len(w):
            raise ValueError("target shape mismatch")
        moved.append((lp.reshape(-1) * w).sum() - ref)
    moved = torch.stack(moved)
    right, wrong = moved[::2], moved[1::2]
    margin = beta * (right - wrong - guard * torch.relu(-right)).clamp(-limit, limit)
    loss = torch.nn.functional.softplus(-margin).mean()
    if not torch.isfinite(loss):
        raise ValueError("nonfinite contrast loss")
    return loss, dict(contrast=loss.item(), right=right.mean().item(), wrong=wrong.mean().item())


def answer(raw):
    """The final message and the hidden thinking. Empty if the answer is missing or cut off."""
    parts = re.findall(r"<\|content_(thinking|text)\|>(.*?)<\|end_message\|>", raw, re.S)
    final = [t for k, t in parts if k == "text"]
    text = final[-1].strip() if final else ""
    return ("" if "<|" in text else text), "\n".join(t for k, t in parts if k == "thinking")


def swaps(reply):
    """The (find, replace) pairs in a reply, an empty list if it says nothing is wrong, None if it is neither."""
    found = re.findall(r"^FIND:[ ]*(.+?)\n+REPLACE:[ ]*(.*?)(?=\n+FIND:|\Z)", reply.strip(), re.S | re.M)
    if found:
        return [(a.strip(), b.strip()) for a, b in found]
    return [] if reply.strip().rstrip(".") == CLEAN.rstrip(".") else None


PLAIN = str.maketrans("\u2018\u2019\u201c\u201d\u00a0", "''\"\" ")


def swapped(text, pairs):
    """The text with every swap that can be placed: its words are there exactly once and no earlier swap touches them. Also how many were placed."""
    flat, spots = text.translate(PLAIN), []
    for find, new in pairs:
        find = find.translate(PLAIN)
        if flat.count(find) != 1 and len(find) > 2 and find[0] == find[-1] == '"':  # the reply put its own quotes around the words
            find, new = find[1:-1], new.strip('"\u201c\u201d')
        a = flat.find(find)
        b = a + len(find)
        if find and flat.count(find) == 1 and all(b <= x or a >= y for x, y, _ in spots):
            if not new and flat[a - 1 : a] == " " and flat[b : b + 1] in tuple(" ,.;:?!\n"):
                a -= 1  # a removed phrase takes one space with it
            spots.append((a, b, new))
    for a, b, new in sorted(spots, reverse=True):
        text = text[:a] + new + text[b:]
    return text, len(spots)


# One answer that really checks: first try, reasoning, swaps, the corrected text, a second look, then the final text.
REAL = dict(voice=1.0, turn=5.0, reason=0.2, slips=1.0, patched=3.0, copied=0.3)
SWAPS, NOW, AGAIN = "\n\nSwaps:\n", "\n\nCorrected:\n", "\n\nCheck again:\n"


def checked(codec, draft, first, replies, final, weights=REAL):
    """One training row from two real checks. Each reply has the reasoning and the swaps. The swaps have to lead to the final text."""
    (why, fix), (why2, fix2) = ((r["thinking"].strip(), r["swaps"].strip()) for r in replies)
    middle = swapped(first, swaps(fix))[0]
    if swapped(middle, swaps(fix2))[0] != final:
        raise ValueError("The swaps do not lead to the final text")
    pieces = [(first, "voice"), (TURN, "turn"), (why, "reason"), (SWAPS, "turn"), (fix, "slips"), (NOW, "turn"), (middle, "copied"), (AGAIN, "turn"), (why2, "reason"), (SWAPS, "turn"), (fix2, "slips")]
    hidden, ask = "".join(t for t, _ in pieces), instruction(draft)
    if "<|" in draft + hidden + final:
        raise ValueError("control token in the text")
    prompt = render(codec, ask, True, EFFORT)
    full = render(codec, [*ask, dict(role="assistant", reasoning_content=hidden, content=final)], False, EFFORT)
    if not full.startswith(prompt) or hidden not in full:
        raise ValueError("template drift")
    at, answer = full.index(hidden, len(prompt)), full.rindex(final)
    marks = [(len(prompt), len(full), 1.0)]
    for text, kind in pieces:
        marks.append((at, at + len(text), weights[kind]))
        if kind == "voice":  # the words that turn out wrong are not taught
            marks += [(at + a, at + b, 0.0) for a, b in spans(first, [(i, j) for i, j, _, _ in changes(first, final)])]
        if kind == "copied":
            marks += [(at + a, at + b, weights["patched"]) for a, b in spans(middle, [(k, m) for _, _, k, m in changes(first, middle)])]
        at += len(text)
    marks += [(answer, answer + len(final), weights["copied"])]
    marks += [(answer + a, answer + b, weights["patched"]) for a, b in spans(final, [(k, m) for _, _, k, m in changes(first, final)])]
    return weigh(codec, full, len(prompt), marks)


def opening(codec, draft, text, weights=REAL):
    """A human-written text in the place of the first try, and nothing after it. It keeps the voice where the model now writes first."""
    if "<|" in draft + text:
        raise ValueError("control token in the text")
    ask = instruction(draft)
    prompt = render(codec, ask, True, EFFORT)
    full = render(codec, [*ask, dict(role="assistant", reasoning_content=text + TURN, content="x")], False, EFFORT)
    at = full.index(text, len(prompt))
    return weigh(codec, full[: at + len(text)], len(prompt), [(at, at + len(text), weights["voice"])])
