"""The frozen inputs must be checked before a generator can replace a result."""
import csv
from fractions import Fraction

import pytest

from conftest import GENERATORS, copy_project, run_generator
from decomposition import b7_sensitivity
from load_ledger import load_ledger, scores_as_fractions
from omission import ek


def test_frozen_ledger():
    rows, by_pool = load_ledger()
    assert len(rows) == 32
    scores = scores_as_fractions(by_pool)
    assert scores["GRPO_Base"][7] == Fraction("0.1160")
    assert scores["nanoGPT_PESTO"][7] == Fraction("3.2373")
    assert scores["nanoGPT_Base"][1] == Fraction("4.0317")
    for row in rows:
        assert Fraction(row["score"]) * 10000 == int(row["score_x10000"])
        if row["task"] == "GRPO":
            assert (Fraction(row["score"]) * 500).denominator == 1


def edit_rows(path, edit):
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    edit(rows)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@pytest.mark.parametrize("changes, error", [
    ({"id": "1"}, "duplicate"),
    ({"task": "other"}, "invalid task"),
    ({"score": ""}, "missing field"),
    ({"score": "3.25370"}, "four decimal"),
    ({"score_x10000": "99999"}, "score_x10000"),
    ({"direction": "higher better"}, "direction"),
    ({"unit": "accuracy (500 MATH)"}, "unit"),
    ({"page": "40"}, "page"),
])
def test_bad_row(tmp_path, changes, error):
    data = copy_project(tmp_path) / "data"
    edit_rows(data / "ledger.csv", lambda rows: rows[0].update(changes))
    with pytest.raises(ValueError, match=error):
        load_ledger(data)


def test_missing_id(tmp_path):
    data = copy_project(tmp_path) / "data"
    edit_rows(data / "ledger.csv", lambda rows: rows.pop())
    with pytest.raises(ValueError, match="missing GRPO_PESTO ID 7"):
        load_ledger(data)


def test_reordering_preserves_proposal_ids(tmp_path):
    data = copy_project(tmp_path) / "data"
    edit_rows(data / "ledger.csv", lambda rows: rows.reverse())
    assert scores_as_fractions(load_ledger(data)[1]) == scores_as_fractions(load_ledger()[1])


@pytest.mark.parametrize("name", GENERATORS)
@pytest.mark.parametrize("optimized", [False, True], ids=["normal", "optimized"])
@pytest.mark.parametrize("case, error", [
    ("direction", "direction"),
    ("integer", "score_x10000"),
    ("off_grid", "count out of 500"),
    ("changed_score", "frozen fingerprint"),
    ("fingerprint", "SHA-256 mismatch"),
])
def test_generators_reject_bad_inputs_before_writing(tmp_path, name, optimized, case, error):
    work = copy_project(tmp_path)
    ledger = work / "data" / "ledger.csv"
    if case == "fingerprint":
        (work / "data" / "scores_fingerprint.txt").write_bytes(b"invalid\n")
    else:
        def corrupt(rows):
            b7 = next(r for r in rows if (r["task"], r["adviser"], r["id"]) == ("GRPO", "Base", "7"))
            b7.update({
                "direction": {"direction": "lower better"},
                "integer": {"score_x10000": "99999"},
                "off_grid": {"score": "0.5161", "score_x10000": "5161"},
                "changed_score": {"score": "0.5160", "score_x10000": "5160"},
            }[case])

        edit_rows(ledger, corrupt)

    output = work / "results" / GENERATORS[name]
    output.parent.mkdir()
    output.write_bytes(b"previous result\n")
    run = run_generator(work, name, optimized=optimized)
    assert run.returncode != 0 and error in run.stderr, run.stderr
    assert output.read_bytes() == b"previous result\n"


def test_b7_sensitivity_uses_id_and_retained_scores(exported):
    scores = scores_as_fractions(load_ledger()[1])
    base, pesto = scores["GRPO_Base"], scores["GRPO_PESTO"]
    actual = exported["decomposition"]["GRPO_delete_replace_B7"]
    assert Fraction(actual["base_mean_after_delete"]) == sum(base[:7]) / 7
    assert Fraction(actual["base_mean_after_replace"]) == (sum(base[:7]) + min(base[:7])) / 8
    # Delete by ID even if B7 were the best score. Vary the retained minimum too.
    assert b7_sensitivity(base[:7] + [Fraction(1)], pesto) == actual
    changed = [Fraction("0.2400"), *base[1:]]
    variant = b7_sensitivity(changed, pesto)
    assert Fraction(variant["base_mean_after_replace"]) == (sum(changed[:7]) + changed[0]) / 8
    replacement = [*base[:7], min(base[:7])]
    for k in range(2, 9):
        assert ek(base, k, lower_better=False) == ek(replacement, k, lower_better=False)


@pytest.mark.parametrize("lower", [True, False])
def test_ties_constant_pools_and_invalid_budgets(lower):
    scores = [Fraction(1), Fraction(2), Fraction(2), Fraction(1)]
    assert ek(scores, 2, lower_better=lower) == Fraction(7 if lower else 11, 6)
    for k in range(1, 5):
        assert ek([Fraction(3)] * 4, k, lower_better=lower) == 3
    for k in (0, 5):
        with pytest.raises(ValueError, match="Budget"):
            ek(scores, k, lower_better=lower)
