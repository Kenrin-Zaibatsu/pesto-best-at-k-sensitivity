"""Verify serialized records independently from the generators and the rank formula."""
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import subprocess
import sys

import pytest

from conftest import GENERATORS, ROOT, copy_project

IDS = range(8)
TASKS = ("nanoGPT", "GRPO")


@pytest.fixture(scope="module")
def expected():
    # Key by printed ID. Never reuse the generator's ordering or metric direction.
    with (ROOT / "data" / "ledger.csv").open(newline="", encoding="utf-8") as f:
        scores = {(r["task"], r["adviser"], int(r["id"])): Fraction(r["score"])
                  for r in csv.DictReader(f)}

    @lru_cache(maxsize=None)
    def best(task, side, k, omitted=None):
        values = [scores[task, side, i] for i in IDS if i != omitted]
        winner = min if task == "nanoGPT" else max
        draws = [winner(group) for group in combinations(values, k)]
        return sum(draws) / len(draws)

    return best


def advantage(task, base, pesto):
    return base - pesto if task == "nanoGPT" else pesto - base


def check_record(record, gap):
    assert Fraction(record["gap"]) == gap
    assert record["gap_float"] == float(gap)
    assert record["pesto_wins"] is (gap > 0)
    assert record["tie"] is (gap == 0)


def test_imports_do_not_write_results(tmp_path):
    folder = copy_project(tmp_path)
    run = subprocess.run(
        [sys.executable, "-B", "-c", "import src.reconstruct, src.omission, src.decomposition"],
        cwd=folder, text=True, capture_output=True, timeout=30,
    )
    assert run.returncode == 0, run.stderr
    assert not (folder / "results").exists()


@pytest.mark.parametrize("filename", GENERATORS.values())
def test_saved_result_matches_isolated_rebuild(rebuilt, filename):
    # This also catches stale or corrupted saved files without first rewriting them.
    assert (ROOT / "results" / filename).read_bytes() == (rebuilt / filename).read_bytes()


def test_intact_curves_and_gaps(exported, expected):
    result = exported["reconstruct"]
    for task, k in product(TASKS, range(1, 9)):
        base, pesto = [expected(task, side, k) for side in ("Base", "PESTO")]
        for side, value in (("Base", base), ("PESTO", pesto)):
            cell = result["pools"][f"{task}_{side}"]["curve"][str(k)]
            assert Fraction(cell["value_frac"]) == value, (task, side, k)
        gap = advantage(task, base, pesto)
        cell = result["advantage"][task][str(k)]
        assert Fraction(cell["gap"]) == gap and cell["gap_float"] == float(gap)


def test_all_single_omissions(exported, expected):
    group = exported["omission"]["single_omission"]
    records = group["records"]
    assert group["n_comparisons"] == group["pesto_wins"] == len(records) == 224
    assert group["ties"] == 0
    keyed = {(r["task"], r["side_omitted"], r["omitted_id"], r["k"]): r for r in records}
    assert set(keyed) == set(product(TASKS, ("Base", "PESTO"), IDS, range(1, 8)))
    for (task, side, i, k), row in keyed.items():
        b = expected(task, "Base", k, i if side == "Base" else None)
        p = expected(task, "PESTO", k, i if side == "PESTO" else None)
        check_record(row, advantage(task, b, p))
    # Original stale-value regression. GRPO is stored as a fraction of one.
    assert Fraction(keyed["GRPO", "PESTO", 4, 7]["gap"]) * 100 == Fraction(1, 4)
    assert Fraction(keyed["nanoGPT", "PESTO", 7, 3]["gap"]) > 0


def test_all_simultaneous_matrices(exported, expected):
    group = exported["omission"]["simultaneous_omission"]
    names = {f"{t}_k{k}" for t, k in product(TASKS, range(1, 8))}
    assert set(group["matrices"]) == set(group["min_cells"]) == names
    reversals = {}
    counts = {"wins": 0, "ties": 0, "losses": 0}
    for task, k in product(TASKS, range(1, 8)):
        name = f"{task}_k{k}"
        matrix = group["matrices"][name]
        assert set(matrix) == {f"{b},{p}" for b, p in product(IDS, repeat=2)}
        gaps = {}
        for b, p in product(IDS, repeat=2):
            # First coordinate omits Base, second omits PESTO. Compare all 896 exact cells.
            gap = advantage(task, expected(task, "Base", k, b), expected(task, "PESTO", k, p))
            assert Fraction(matrix[f"{b},{p}"]) == gap, (task, k, b, p)
            gaps[b, p] = gap
            counts["wins" if gap > 0 else "losses" if gap < 0 else "ties"] += 1
            if gap < 0:
                reversals[task, k, b, p] = gap
        minimum = min(gaps.values())
        tied = {key for key, gap in gaps.items() if gap == minimum}
        saved = group["min_cells"][name]
        assert Fraction(saved["min_gap"]) == minimum
        assert saved["n_tied"] == len(saved["cells"]) == len(tied)
        assert {(r["omit_base"], r["omit_pesto"]) for r in saved["cells"]} == tied
        assert all(Fraction(r["gap"]) == minimum for r in saved["cells"])
        assert ((1, 7) if task == "nanoGPT" else (7, 4)) in tied

    assert group["n_comparisons"] == sum(counts.values()) == 896
    assert group["pesto_wins"] == counts["wins"] == 893
    assert group["ties"] == counts["ties"] == 0
    assert group["losses"] == counts["losses"] == 3
    assert reversals == {("nanoGPT", 3, b, 7): Fraction(-61, 175000) for b in (1, 5, 6)}
    rows = group["reversals"]
    assert len(rows) == group["n_reversals"] == len(reversals)
    for r in rows:
        key = (r["task"], r["k"], r["omit_base"], r["omit_pesto"])
        check_record(r, reversals.pop(key))
