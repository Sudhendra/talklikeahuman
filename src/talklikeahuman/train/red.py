"""Red pen: turns a reading of several tries at one draft into a reward for every token.

A cost sits on the words that caused it. Everything else shares a small credit, so that the rewards of one draft's tries add up to zero.
Words that are never marked would be free, and the second run learned to fill its texts with commas and padding. So every token also pays for
how much likelier it has become than it was for the copy we started from, and a text pays for running long."""

import re

from .patch import PLAIN

WORD = re.compile(r"[a-z0-9']+")
QUOTE = re.compile(r"[\u201c\"][^\u201d\"]{0,400}[\u201d\"]")
FREE = 0.15  # as much copying as our best copy does costs nothing. Our scan of 36 gave no sign that copying less than that sounds more human
PRICE = 25.0  # above it, mistakes per whole text copied, without an upper limit: the first run had one and learned to copy past it. It never moves: in the third run it did, and drowned out the mistakes
SHORT, LONG = 0.6, 1.6  # a try outside this share of the draft's length is broken
ROOM, PAD = 1.10, 5.0  # a text may run this much longer than the draft. Beyond that, each tenth of the draft's length costs half a mistake
GUESS, LINE, DULL = 0.5, 0.42, 10.0  # a word is easy if the untrained model gives it over 61%. With fewer than 42% hard words, each missing 10 points cost one mistake
PULL, FAR = 0.02, 10.0  # cost of one unit of log-probability gained over the starting copy, and the most units that count for one token


def pieces(text):
    """Words as the copying measure sees them, with their place in the text."""
    return [(m[0], m.start(), m.end()) for m in WORD.finditer(text.lower())]


def fixed(text):
    """Names and numbers. They have to be repeated, so they are not copying. A name has no lower-case form in the text."""
    low = {w for t in re.findall(r"(?<![\w'])[a-z][\w']*", text.translate(PLAIN)) for w in WORD.findall(t)}
    return {w for t in re.findall(r"\b[A-Z][\w']*|\b\d[\w,.]*", text.translate(PLAIN)) for w in WORD.findall(t.lower())} - low


def lifted(text, draft, n=4):
    """The share of n-word runs taken from the draft and the places of their words. Quotations and runs that are mostly names or numbers are free."""
    flat, source = text.translate(PLAIN), draft.translate(PLAIN)
    mine, keep = pieces(flat), fixed(source)
    theirs = [w for w, *_ in pieces(source)]
    seen = {tuple(theirs[i : i + n]) for i in range(len(theirs) - n + 1)}
    quotes = [m.span() for m in QUOTE.finditer(flat)]
    hit, count = set(), 0
    for i in range(len(mine) - n + 1):
        run = mine[i : i + n]
        words = tuple(w for w, *_ in run)
        if words not in seen or 2 * sum(w in keep for w in words) >= n or any(a <= run[0][1] and run[-1][2] <= b for a, b in quotes):
            continue
        count += 1
        hit |= set(range(i, i + n))
    return count / max(1, len(mine) - n + 1), [mine[i][1:] for i in sorted(hit)]


def place(text, spot):
    """Where the quoted words are. None if they cannot be found."""
    flat, spot = text.translate(PLAIN), spot.translate(PLAIN).strip().strip(".\u2026 ")
    for a, b in ((flat, spot), (flat.lower(), spot.lower())):
        at = a.find(b) if b else -1
        if at >= 0:
            return at, at + len(b)
    return None


def hard(raw):
    """The share of words that the untrained model does not see coming. On 406 scanned rewrites it ranks a Human text above another 69% of the time, and copying adds nothing to it."""
    return sum(x < -GUESS for x in raw) / max(1, len(raw))


def dull(raw):
    """What an easily guessed text costs, shared by all its words. Nothing above the line: past it the labels hardly improve, and chasing surprise would reward odd writing."""
    short = LINE - hard(raw)
    return [(DULL * short, [])] if short > 0 else []


def choppy(text):
    """The share of paragraphs with a single sentence. 6% in the drafts."""
    parts = [p for p in re.split(r"\n+", text) if p.strip()]
    return sum(len(re.findall(r"[.!?]+[\"'\u2019\u201d)]*(?:\s|$)", p)) <= 1 for p in parts) / max(1, len(parts))


def costs(text, draft, differences):
    """(cost, places) for every clear mistake and for copying. No places means the whole try shares it: something was left out, or the words were not found."""
    out = []
    for d in differences:
        if d["size"] == "clear":
            lost = d["rewrite"].strip().strip(".").lower() in ("nothing", "", "none")
            spot = None if lost else place(text, d["spot"])
            out.append((1.0, [spot] if spot else []))
    share, where = lifted(text, draft)
    if share > FREE:
        out.append((PRICE * (share - FREE), where))
    extra = len(text.split()) / max(1, len(draft.split())) - ROOM
    if extra > 0:
        out.append((PAD * extra, []))
    return out


def pulls(now, start):
    """Cost per token of having moved away from the starting copy. Negative where a word has become less likely than it was."""
    return [PULL * max(-FAR, min(FAR, a - b)) for a, b in zip(now, start, strict=True)]


def commas(text):
    """Commas per 100 words. People's texts have 3 to 7."""
    return 100 * text.count(",") / max(1, len(text.split()))


def broken(text, draft):
    return not text or not SHORT <= len(text.split()) / max(1, len(draft.split())) <= LONG


def spread(size, offsets, found):
    """Cost per token. offsets are the places of the tokens that carry text, as {token: (from, to)}."""
    out = [0.0] * size
    for cost, places in found:
        on = [t for t, (a, b) in offsets.items() if any(a < y and b > x for x, y in places)] or list(range(size))
        for t in on:
            out[t] += cost / len(on)
    return out


def rewards(group):
    """group: one draft's tries as dicts with size, offsets, pull (see pulls) and found, where found is None for a broken try. Returns one reward per token for each try.

    A broken try costs one more than the worst of the others."""
    worst = max((sum(c for c, _ in t["found"]) for t in group if t["found"] is not None), default=0.0)
    marked = [spread(t["size"], t["offsets"], [(worst + 1, [])] if t["found"] is None else t["found"]) for t in group]
    cost = [[a + b for a, b in zip(row, t["pull"], strict=True)] for row, t in zip(marked, group, strict=True)]
    share = sum(map(sum, cost)) / max(1, sum(t["size"] for t in group))
    return [[share - c for c in row] for row in cost]
