import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import native_eval as e  # noqa: E402
import native_train as t  # noqa: E402


def test_split_never_shares_a_piece():
    rows = t.split([dict(id=f"p{i}-{m}") for i in range(100) for m in "gc"], 40, 42)
    held, kept = ({r["id"][:-2] for r in rows if r["split"] == s} for s in ("validation", "train"))
    assert len(held) == 40 and len(kept) == 60 and not held & kept


def world(before, after):
    ids = [f"n{i:02}" for i in range(40)]
    items = e.codes([dict(condition=a, id=i, text="x", status="ok") for a in e.ARMS for i in ids])
    wins = {c for c, v in items.items() if ids.index(v["id"]) in (before if v["arm"] == "before" else after)}
    return items, wins, {i: f"g{n % 10}" for n, i in enumerate(ids)}


def test_codes_cover_both_models_once():
    items, _, _ = world([], [])
    assert len(items) == 80 and Counter(v["arm"] for v in items.values()) == dict(before=40, after=40)


def test_score_needs_both_checks_and_applies_the_frozen_rule():
    items, wins, genres = world(range(7), range(18))
    got = e.score(items, wins, wins, genres)
    assert got["wins"] == dict(before=7, after=18) and got["verdict"] == "gate passed" and got["lost"] == 0
    assert e.score(items, wins, set(), genres)["wins"]["after"] == 0
    items, wins, genres = world(range(7), range(13))
    assert e.score(items, wins, wins, genres)["verdict"] == "helps"
    items, wins, genres = world(range(7), range(12))
    assert e.score(items, wins, wins, genres)["verdict"] == "not enough"


def test_gate_fails_when_three_genres_never_win():
    after = [i for i in range(40) if i % 10 < 7][:20]
    items, wins, genres = world(range(18), after)
    assert e.score(items, wins, wins, genres)["verdict"] == "not enough"


def test_tightened_pair_needs_no_clear_shift_and_two_slight_at_most():
    import native_tighten as n

    slight, clear = dict(a="", b="", fix="", size="slight"), dict(a="", b="", fix="", size="clear")
    assert n.passes([]) and n.passes([slight] * 2)
    assert not n.passes([slight] * 3) and not n.passes([clear]) and not n.passes(None)
    assert n.shaped([slight]) and not n.shaped([dict(slight, size="big")])
