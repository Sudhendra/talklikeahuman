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
    assert found[2][0] == pytest.approx(red.PRICE * (red.lifted(text, DRAFT)[0] - red.FREE))
    assert len(found) == 3


def test_rewards_add_up_to_zero_and_blame_the_marked_words():
    tokens = {0: (0, 4), 1: (4, 8), 2: (8, 12)}
    good = dict(size=4, offsets=tokens, pull=[0.0] * 4, found=[])
    bad = dict(size=4, offsets=tokens, pull=[0.0] * 4, found=[(1.0, [(5, 7)])])
    a, b = red.rewards([good, bad])
    assert sum(a) + sum(b) == pytest.approx(0)
    assert sum(a) > 0 > sum(b)
    assert b[1] == min(b) and b[0] == b[2] == a[0] > 0


def test_a_broken_try_is_the_worst():
    tokens = {0: (0, 4)}
    a, b = red.rewards([dict(size=2, offsets=tokens, pull=[0.0] * 2, found=[(1.0, [(0, 4)])] * 3), dict(size=2, offsets=tokens, pull=[0.0] * 2, found=None)])
    assert sum(b) < sum(a)
    assert red.broken("", DRAFT) and red.broken("Too short.", DRAFT) and not red.broken(DRAFT, DRAFT)


def test_more_copying_always_costs_more():
    draft = "we sat near the old stove while rain came down hard and nobody wanted to walk home before the soup was done"
    words = draft.split()  # no names, which are free and would lower the share again
    cost = [red.costs(" ".join(words[:n]) + " then some other things happened later that evening", draft, [])[0][0] for n in (6, 11, 16, 21)]
    assert cost == sorted(cost) and len(set(cost)) == 4


def test_one_sentence_paragraphs_are_counted():
    assert red.choppy("One. Two.\n\nThree.\n\nFour? Five!\n\nSix") == 0.5


def test_a_word_the_starting_copy_found_unlikely_is_blamed():
    tokens = {0: (0, 4), 1: (4, 5), 2: (5, 9)}
    comma = dict(size=3, offsets=tokens, pull=red.pulls([-1.0, -0.5, -1.0], [-1.0, -6.5, -1.0]), found=[])
    plain = dict(size=3, offsets=tokens, pull=red.pulls([-1.0] * 3, [-1.0] * 3), found=[])
    a, b = red.rewards([comma, plain])
    assert sum(a) + sum(b) == pytest.approx(0)
    assert a[1] == pytest.approx(min(a)) and a[1] < 0 < a[0] == a[2] == b[1]
    assert red.pulls([0.0], [-99.0]) == [red.PULL * red.FAR]


def test_padding_costs_and_normal_length_does_not():
    draft = "one two three four five six seven eight nine ten " * 10
    words = ["word"] * 200
    assert red.costs(" ".join(words[:110]), draft, []) == []
    ((cost, where),) = red.costs(" ".join(words[:120]), draft, [])
    assert cost == pytest.approx(0.5) and where == []
    assert red.commas("Well, yes, it is.") == 50


def test_easily_guessed_texts_cost_up_to_the_line_only():
    easy, line = [-0.1] * 8 + [-2.0] * 2, [-0.1] * 5 + [-2.0] * 5
    ((cost, where),) = red.dull(easy)
    assert red.hard(easy) == pytest.approx(0.2) and cost == pytest.approx(2.2) and where == []
    assert red.dull(line) == [] == red.dull([-9.0] * 10)
