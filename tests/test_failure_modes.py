"""Failure-mode tests for the Best@k reconstruction (PREREGISTRATION §11)."""
from fractions import Fraction
from itertools import combinations, product

import pytest

from conftest import copy_project, run_generator
from load_ledger import load_ledger, scores_as_fractions
from omission import ek


def test_tied_winners_and_constant_pool():
    # Tied scores: rank formula must agree with subset enumeration.
    scores = [Fraction(1), Fraction(2), Fraction(2), Fraction(1)]
    assert ek(scores, 2, lower_better=True) == Fraction(7, 6)
    assert ek(scores, 2, lower_better=False) == Fraction(11, 6)
    # Constant pool: every draw yields the same value.
    for k in range(1, 5):
        assert ek([Fraction(3)] * 4, k, lower_better=True) == 3
        assert ek([Fraction(3)] * 4, k, lower_better=False) == 3


def test_invalid_budgets_raise():
    scores = [Fraction(1), Fraction(2), Fraction(3), Fraction(4)]
    for k in (0, 5, -1):
        with pytest.raises(ValueError, match="Budget"):
            ek(scores, k, lower_better=True)
        with pytest.raises(ValueError, match="Budget"):
            ek(scores, k, lower_better=False)


def test_both_algorithms_agree_on_all_1136_comparisons():
    # Compute each intact or reduced pool once, then compare both methods
    # for the 16 intact, 224 single-omission and 896 two-omission gaps.
    _, by_pool = load_ledger()
    pools = scores_as_fractions(by_pool)
    choices = (None, *range(8))
    count = 0
    for task in ("nanoGPT", "GRPO"):
        lower = task == "nanoGPT"
        best = min if lower else max
        rank, direct = {}, {}
        for side, omitted in product(("Base", "PESTO"), choices):
            scores = [v for i, v in enumerate(pools[f"{task}_{side}"]) if i != omitted]
            for k in range(1, len(scores) + 1):
                key = (side, omitted, k)
                rank[key] = ek(scores, k, lower_better=lower)
                draws = [best(g) for g in combinations(scores, k)]
                direct[key] = sum(draws) / len(draws)
                assert rank[key] == direct[key], (task, key)
        for db, dp in product(choices, repeat=2):
            limit = 8 if db is None and dp is None else 7
            for k in range(1, limit + 1):
                b, p = ("Base", db, k), ("PESTO", dp, k)
                first, second = (b, p) if lower else (p, b)
                assert rank[first] - rank[second] == direct[first] - direct[second]
                count += 1
    assert count == 1136


def test_single_worst_score_change_only_moves_intact_mean():
    # A change to the unique worst score that keeps it last changes only the
    # intact mean on its curve (higher budgets unaffected).
    _, by_pool = load_ledger()
    pools = scores_as_fractions(by_pool)
    base = pools["GRPO_Base"]
    replacement = [*base[:7], min(base[:7])]  # keep B7 last-ish but vary
    # k>=2 must be identical between original and replacement (B7 cannot win).
    for k in range(2, 9):
        assert ek(base, k, lower_better=False) == ek(replacement, k, lower_better=False)
    # k=1 (mean) must differ.
    assert ek(base, 1, lower_better=False) != ek(replacement, 1, lower_better=False)


def test_loader_rejects_duplicate_and_missing_ids(tmp_path):
    import csv
    data = copy_project(tmp_path / "dup") / "data"
    # duplicate id
    with (data / "ledger.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows[0]["id"] = rows[1]["id"]
    with (data / "ledger.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(ValueError, match="duplicate"):
        load_ledger(data)
    # missing id
    data2 = copy_project(tmp_path / "missing") / "data"
    with (data2 / "ledger.csv").open(newline="", encoding="utf-8") as f:
        rows2 = list(csv.DictReader(f))
    rows2.pop()
    with (data2 / "ledger.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows2[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows2)
    with pytest.raises(ValueError, match="missing"):
        load_ledger(data2)


def test_loader_rejects_swapped_direction(tmp_path):
    import csv
    data = copy_project(tmp_path) / "data"
    with (data / "ledger.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # swap a nanoGPT row's direction to "higher better"
    for r in rows:
        if r["task"] == "nanoGPT":
            r["direction"] = "higher better"
            break
    with (data / "ledger.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(ValueError, match="direction"):
        load_ledger(data)


def test_generators_reject_bad_inputs_even_optimized(tmp_path):
    work = copy_project(tmp_path)
    ledger = work / "data" / "ledger.csv"
    import csv
    with ledger.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    b7 = next(r for r in rows if (r["task"], r["adviser"], r["id"]) == ("GRPO", "Base", "7"))
    b7["score"] = "0.5161"
    b7["score_x10000"] = "5161"
    with ledger.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    run = run_generator(work, "omission", optimized=True)
    assert run.returncode != 0
