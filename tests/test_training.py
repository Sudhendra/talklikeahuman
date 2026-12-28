import pytest
from talklikeahuman.train.plan import binding_rows, overlap_vote, reserve
from talklikeahuman.train.codec import Encoded, batches, cosine_lr
from talklikeahuman.train.account import key


def test_binding_has_no_word_overlap_winner():
    rows = binding_rows()
    assert len(rows) == 24
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        assert overlap_vote(a) == overlap_vote(b) == "tie"
        assert (a["chosen"], a["rejected"]) == (b["rejected"], b["chosen"])


def test_fixed_domain_holdout():
    meta = {f"{i}-{j}": {"domain": i} for i in range(10) for j in range(6)}
    a = reserve(meta, meta)
    assert len(a) == 20 and a == reserve(reversed(meta), meta)


def test_packing():
    groups = list(batches([12000] * 5, 4, int))
    assert list(map(len, groups)) == [2, 2, 1]
    with pytest.raises(ValueError):
        list(batches([32001], 4, int))
    assert cosine_lr(1, 11, 1e-4, 1e-5, 1) == 1e-4
    assert cosine_lr(11, 11, 1e-4, 1e-5, 1) == 1e-5
    assert Encoded((1, 2, 3, 4), 2).response == 2


def test_read_key_only(tmp_path):
    p = tmp_path / "env"
    p.write_text('export FIREWORKS_API_KEY="test"\nOTHER=x\nexit 5\n')
    assert key(p) == "test"
