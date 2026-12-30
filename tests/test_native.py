import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import native_pairs as n  # noqa: E402

PARA = "The river rose slowly over the week and nobody in the village thought much of it at first. " * 3


def test_clean_keeps_prose_and_drops_title():
    page = "\n".join(["A Short Title", PARA, PARA, PARA])
    body = n.clean(page)
    assert body.count("\n\n") == 2 and "Short Title" not in body


def test_clean_rejects_boilerplate_fragments_and_short_pages():
    assert n.clean("\n".join([PARA, PARA, PARA + "Click here to subscribe."])) is None
    assert n.clean("\n".join([PARA, PARA, PARA + " and then the"])) is None
    assert n.clean(PARA) is None


def test_plan_gives_each_piece_two_families():
    tasks = n.plan([dict(id=f"d{i}") for i in range(100)])
    assert Counter(t["model"] for t in tasks) == dict(gemini=80, codex=80, qwen=40)
    by_doc = {}
    for t in tasks:
        by_doc.setdefault(t["doc"], set()).add(t["model"])
    assert all(len(v) == 2 for v in by_doc.values())
    assert len({t["id"] for t in tasks}) == 200


def test_no_family_judges_its_own_draft():
    assert all(n.judge_for(m) != m for m in n.FAMILIES)


def test_overlap():
    assert n.overlap("a b c d e", "a b c d e") == 1
    assert n.overlap("a b c d e", "v w x y z") == 0


def test_request_never_contains_the_human_text():
    d = dict(human="secret original words here", about="a note", points=["one", "two"])
    assert "secret" not in str(n.request(d, n.STYLES[0]))


def test_copied_flags_phrasing_but_not_names_amounts_or_quotes():
    human = "The army was handing out medals like popcorn to anyone. Dr Ann Lee of the Ohio State University Center for Race paid 40 dollars. She said \u201cwe never saw it coming at all\u201d."
    assert n.copied(["handing out medals like popcorn"], human) == ["handing out medals like popcorn"]
    assert n.copied(["Ann Lee of the Ohio State University Center for Race"], human) == []
    assert n.copied(["quote: \u201cwe never saw it coming at all\u201d"], human) == []
    assert n.copied(["medals given out freely"], human) == []
