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


def test_unused_skips_pieces_any_batch_has_drafted_from(tmp_path):
    n.save(tmp_path / "docs.jsonl", [dict(id="a")])
    n.save(tmp_path / "later" / "docs.jsonl", [dict(id="b")])
    rows = [dict(id=i, keep=True, kind="advice") for i in "abc"] + [dict(id="d", keep=False, kind="advice"), dict(id="e", keep=True, kind="news")]
    assert [r["id"] for r in n.unused(rows, tmp_path)] == ["c"]


def test_kept_needs_the_same_points_and_low_overlap(tmp_path, monkeypatch):
    human = " ".join(f"w{i}" for i in range(80))
    monkeypatch.setattr(n, "DATA", tmp_path)
    n.save(tmp_path / "docs.jsonl", [dict(id="d", kind="advice", human=human)])
    fresh = " ".join(f"x{i}" for i in range(80))
    n.save(tmp_path / "drafts.jsonl", [dict(id=i, doc="d", model="codex", draft=t) for i, t in (("copy", human), ("own", fresh), ("bad", fresh))])
    none = dict(missing_from_b=[], added_in_b=[], changed_in_b=[])
    monkeypatch.setattr(n, "compare", lambda tasks, *_: {t["id"]: dict(none, added_in_b=["x"]) if t["id"] == "bad" else none for t in tasks})
    monkeypatch.setattr(n, "ask", lambda *a, **k: None)
    n.check(None)
    assert [p["id"] for p in n.read(tmp_path / "pairs.jsonl")] == ["own"]


def test_scale_stops_on_missing_unchecked_or_poor_batches(tmp_path):
    from native_scale import health

    def batch(kept, checked, total):
        n.save(tmp_path / "checked.jsonl", [dict(kept=i < kept, first={"x": []} if i < checked else None) for i in range(total)])
        return health(tmp_path, 10)

    assert batch(12, 20, 20) is None
    assert "came back" in batch(12, 15, 15)
    assert "never checked" in batch(12, 15, 20)
    assert "kept" in batch(8, 20, 20)


def test_scale_stops_before_a_plan_limit_can_spill_into_credits():
    from native_scale import low

    def report(five, week):
        return dict(command=dict(data=dict(groups=[dict(buckets=[dict(id="gemini-5h", remaining_fraction=five), dict(id="gemini-weekly", remaining_fraction=week)])])))

    assert low(report(1, 1)) is None
    assert "5h" in low(report(0.2, 1))
    assert "weekly" in low(report(1, 0.07))
