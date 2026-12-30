import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from native_prefer import choose  # noqa: E402

YES = dict(faithful=True, differences=[])
NO = dict(faithful=False, differences=[dict(size="clear")])


def row(code, text, *readings):
    return dict(code=code, id=code.split("~")[0], text=text, readings=[*readings, None][:2])


def test_choose_needs_two_passes_and_a_changed_version():
    source = {i: "one two three four five six seven eight" for i in "abcd"}
    rows = [
        row("a~0", "a quite different way to say it", YES, YES),
        row("a~1", "changed", NO),
        row("b~0", "fine once but not twice here", YES, NO),
        row("b~1", "changed", NO),
        row("c~0", "good but nothing to compare with", YES, YES),
        row("d~0", source["d"], YES, YES),  # a copy of its draft
        row("d~1", "changed", NO),
    ]
    got, spent, available = choose(rows, source, 9, 9)
    assert [r["code"] for r in got] == ["a~0"] and spent == 1 and available == 1
    assert choose(rows, source, 9, 0)[0] == []
    second = [*rows, row("a~2", "one two three four five six and more", YES, YES)]
    assert [r["code"] for r in choose(second, source, 9, 9)[0]] == ["a~0"]  # too close to the draft
    second = [*rows, row("a~2", "one two three four " + "other words " * 9, YES, YES)]
    assert [r["code"] for r in choose(second, source, 9, 9)[0]] == ["a~0", "a~2"]
    assert [r["code"] for r in choose(second, source, 1, 9)[0]] == ["a~0"]
