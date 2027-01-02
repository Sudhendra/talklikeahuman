import pytest

from talklikeahuman.train import red

DRAFT = "The clinic opens at 9 on Monday. Please bring your old card and a pen with you, because Dr Maria Lopez Garcia cannot lend you one."


def test_lifted_marks_copied_runs_but_not_names():
    text = "Come Monday at 9. Please bring your old card along. Dr Maria Lopez Garcia has no spare pens."
    share, where = red.lifted(text, DRAFT)
    assert [text[a:b] for a, b in where] == ["Please", "bring", "your", "old", "card"]
    assert 0 < share < 0.3
    assert red.lifted("Nothing here was taken from it at all.", DRAFT) == (0.0, [])


def test_quotations_are_free():
    draft = 'She said "we will never sell the old boat" and left.'
    assert red.lifted('Her words were "we will never sell the old boat", then she went.', draft)[0] == 0.0
    assert red.lifted("In short we will never sell the old boat to him.", draft)[0] > 0


def test_place_ignores_quote_style_and_case():
    text = "It\u2019s shut on Sunday."
    assert text[slice(*red.place(text, "it's shut"))] == "It\u2019s shut"
    assert red.place(text, "open") is None


def test_costs_keep_mistakes_and_copying_apart():
    text = "The clinic opens at 9 on Sunday. Take a pen."
    found = red.costs(text, DRAFT, [dict(size="clear", rewrite="Sunday", spot="on Sunday"), dict(size="clear", rewrite="nothing", spot="Take a pen"), dict(size="slight", rewrite="x", spot="Take")])
    assert found[0] == (1.0, [red.place(text, "on Sunday")])
    assert found[1] == (1.0, [])
    assert found[2][0] == pytest.approx(red.RATE * (red.MOST - red.FREE))
    assert len(found) == 3


def test_rewards_add_up_to_zero_and_blame_the_marked_words():
    tokens = {0: (0, 4), 1: (4, 8), 2: (8, 12)}
    good = dict(size=4, offsets=tokens, found=[])
    bad = dict(size=4, offsets=tokens, found=[(1.0, [(5, 7)])])
    a, b = red.rewards([good, bad])
    assert sum(a) + sum(b) == pytest.approx(0)
    assert sum(a) > 0 > sum(b)
    assert b[1] == min(b) and b[0] == b[2] == a[0] > 0


def test_a_broken_try_is_the_worst():
    tokens = {0: (0, 4)}
    a, b = red.rewards([dict(size=2, offsets=tokens, found=[(1.0, [(0, 4)])] * 3), dict(size=2, offsets=tokens, found=None)])
    assert sum(b) < sum(a)
    assert red.broken("", DRAFT) and red.broken("Too short.", DRAFT) and not red.broken(DRAFT, DRAFT)
