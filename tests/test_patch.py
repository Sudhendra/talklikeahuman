import pytest

from talklikeahuman.train import patch
from talklikeahuman.train.codec import CACHE, Codec

DRAFT = "There were hardly any potatoes left by noon. The cook bought two sacks on Friday."
FIRST = "By noon the potatoes had run out. The cook got two sacks on Friday."
FINAL = "By noon the potatoes had almost run out. The cook got two sacks on Friday."
SLIPS = [dict(draft="Hardly any potatoes were left.", rewrite="They had run out.")]
needs_tokenizer = pytest.mark.skipif(not CACHE.exists(), reason="Inkling tokenizer is not on this machine")


def text(codec, item, keep):
    return codec.tok.decode([i for i, w in zip(item.ids, item.weights) if keep(w)], skip_special_tokens=False)


def test_changes_join_close_edits_and_ignore_equal_text():
    assert patch.changes(FIRST, FIRST) == []
    assert patch.changes("a b c d e f", "a X c Y e f") == [(1, 4, 1, 4)]
    assert patch.changes(FIRST, FINAL) == [(5, 5, 5, 6)]


def test_parts_tell_a_skipped_check_from_a_clean_one():
    assert patch.parts(patch.thinking("Try.", [])) == ("Try.", patch.CLEAN)
    assert patch.parts("Try.") == ("Try.", None)


def test_answer_needs_a_finished_message():
    raw = "<|message_model|><|content_thinking|>try<|end_message|><|message_model|><|content_text|>Done.<|end_message|>"
    assert patch.answer(raw) == ("Done.", "try")
    assert patch.answer(raw.removesuffix("<|end_message|>")) == ("", "try")
    assert patch.answer("<|content_thinking|>try") == ("", "")


@needs_tokenizer
def test_wrong_words_carry_no_weight_and_patched_ones_the_most():
    codec, first = Codec(), "By noon the potatoes had vanished entirely. The cook got two sacks on Friday."
    item = patch.trajectory(codec, DRAFT, first, SLIPS, FINAL)
    silent, heavy = text(codec, item, lambda w: w == 0), text(codec, item, lambda w: w == patch.WEIGHTS["patched"])
    assert "vanished entirely." in silent and DRAFT in silent
    assert heavy.strip() == "almost run out."
    learned = text(codec, item, lambda w: w == 1)
    assert "- Draft: Hardly any potatoes were left. Rewrite: They had run out." in learned and "By noon the potatoes" in learned
    assert "Check:" in text(codec, item, lambda w: w == patch.WEIGHTS["turn"])
    assert "By noon the potatoes" in text(codec, item, lambda w: w == patch.WEIGHTS["copied"])
    assert item.weights[-1] == 1.0  # the end of the answer is taught


@needs_tokenizer
def test_clean_rewrite_says_so_and_changes_nothing():
    codec = Codec()
    item = patch.trajectory(codec, DRAFT, FINAL, [], FINAL)
    assert patch.CLEAN in text(codec, item, lambda w: w == 1) and patch.contrasts(codec, DRAFT, FINAL, FINAL) == []


@needs_tokenizer
def test_contrast_compares_the_same_spot():
    codec = Codec()
    ((right, wrong),) = patch.contrasts(codec, DRAFT, FIRST, FINAL)
    assert text(codec, right, bool) == " almost run out." and text(codec, wrong, bool) == " run out."
    same = right.weights.index(1.0)
    assert right.ids[:same] == wrong.ids[:same]


def test_contrast_loss_rewards_right_words_and_guards_them():
    torch = pytest.importorskip("torch")
    items = [patch.Weighted((1, 2, 3), (0.0, 0.0, 1.0))] * 2

    def loss(right, wrong):
        return patch.contrast_loss([torch.tensor([0.0, right]), torch.tensor([0.0, wrong])], items, [-2.0, -2.0])[0].item()

    assert loss(-2.0, -2.0) == pytest.approx(0.6931, abs=1e-3)
    assert loss(-1.0, -3.0) < loss(-2.0, -2.0) < loss(-3.0, -5.0)  # the gap grew in both, but in the last the right words fell


def test_swaps_change_only_the_words_they_name():
    text = "She\u2019d call it a trap, really. Some of us would pay. Some would not."
    reply = 'FIND: She\'d call\nREPLACE: She might call\n\nFIND: , really\nREPLACE:\n\nFIND: Some\nREPLACE: Most\n\nFIND: "would pay"\nREPLACE: "might pay"'
    pairs = patch.swaps(reply)
    assert len(pairs) == 4
    # "Some" is there twice, so that swap is skipped.
    assert patch.swapped(text, pairs) == ("She might call it a trap. Some of us might pay. Some would not.", 3)


def test_swaps_that_overlap_or_say_nothing():
    assert patch.swapped("one two three", [("one two", "1 2"), ("two three", "2 3")]) == ("1 2 three", 1)
    assert patch.swapped("cut this word out", [("this word", "")]) == ("cut out", 1)
    assert patch.swaps("No slips.") == [] and patch.swaps("Here is the corrected text.") is None


REPLIES = [dict(thinking="Hardly any left is not run out.", swaps="FIND: had run out\nREPLACE: had almost run out"), dict(thinking="All fine now.", swaps="No slips.")]


@needs_tokenizer
def test_checked_row_holds_both_checks_and_weighs_each_part():
    codec = Codec()
    item = patch.checked(codec, DRAFT, FIRST, REPLIES, FINAL)
    whole = codec.tok.decode(list(item.ids), skip_special_tokens=False)
    order = [whole.index(x) for x in (FIRST, patch.TURN, REPLIES[0]["thinking"], patch.SWAPS, patch.NOW, patch.AGAIN, REPLIES[1]["thinking"])]
    assert order == sorted(order) and whole.count(FINAL) == 2
    assert "almost" in text(codec, item, lambda w: w == patch.REAL["patched"])
    assert "Hardly any left is not run out." in text(codec, item, lambda w: w == patch.REAL["reason"])
    assert DRAFT not in text(codec, item, bool) and item.weights[-1] == 1.0
    assert patch.parts(patch.answer(whole)[1])[0] == FIRST
    with pytest.raises(ValueError):
        patch.checked(codec, DRAFT, FIRST, REPLIES, FIRST)


@needs_tokenizer
def test_opening_teaches_only_the_text():
    codec = Codec()
    assert text(codec, patch.opening(codec, DRAFT, FINAL), bool) == FINAL

