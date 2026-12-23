"""Check the rank decomposition, pair counts and published numerical tables."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from itertools import product
from math import comb
from statistics import mean, median

import pytest

from conftest import ROOT

TASKS = ("nanoGPT", "GRPO")
SIDES = ("Base", "PESTO")


@pytest.fixture(scope="module")
def pools():
    with (ROOT / "data" / "ledger.csv").open(newline="", encoding="utf-8") as f:
        scores = {(r["task"], r["adviser"], int(r["id"])): Fraction(r["score"])
                  for r in csv.DictReader(f)}
    return {(t, a): [scores[t, a, i] for i in range(8)] for t, a in product(TASKS, SIDES)}


def formatted(value, digits):
    x = Fraction(value)
    decimal = Decimal(x.numerator) / x.denominator
    rounded = decimal.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    return format(rounded, f".{digits}f").replace("-", "−")


def in_report(name, *cells):
    lines = (ROOT / "results" / f"{name}.md").read_text(encoding="utf-8").splitlines()
    assert "| " + " | ".join(map(str, cells)) + " |" in lines


@pytest.mark.parametrize("task", TASKS)
def test_decomposition_and_rank_tables(exported, pools, task):
    loss = task == "nanoGPT"
    unit, scale = ("loss", 1) if loss else ("pp", 100)
    base, pesto = [sorted(pools[task, side], reverse=loss) for side in SIDES]
    diffs = [(b - p if loss else p - b) for b, p in zip(base, pesto)]
    gap = mean(diffs)
    center = mean(diffs[3:5])
    summary = exported["decomposition"][task]
    assert Fraction(summary["median_base"]) == median(base)
    assert Fraction(summary["median_pesto"]) == median(pesto)
    for name, value in [("mean_advantage", gap), ("median_advantage", center)]:
        assert Fraction(summary[name]) == value
        assert summary[f"{name}_{unit}"] == float(scale * value)
    # Each half has four ranks, each with weight 1/8.
    assert Fraction(summary["worse_tail"]) == (mean(diffs[:4]) - center) / 2
    assert Fraction(summary["better_tail"]) == (mean(diffs[4:]) - center) / 2
    assert Fraction(summary["tail_sum_check"]) == gap
    assert len(summary["rank_contributions"]) == 8
    for i, row in enumerate(summary["rank_contributions"]):
        contribution = diffs[i] / 8
        pct = 100 * contribution / gap
        assert row["rank_worst_first"] == i
        assert Fraction(row["base"]) == base[i] and Fraction(row["pesto"]) == pesto[i]
        assert Fraction(row["contrib"]) == contribution
        assert row[f"contrib_{unit}"] == float(scale * contribution)
        assert summary["rank_contributions_pct_of_total"][i] == float(pct)
        in_report("decomposition", i + 1, formatted(base[i] * scale, 4 if loss else 1),
                  formatted(pesto[i] * scale, 4 if loss else 1),
                  formatted(scale * contribution, 7 if loss else 3), formatted(pct, 2))


def test_grpo_delete_replace_and_budget_examples(exported, pools):
    b, p = [pools["GRPO", side] for side in SIDES]
    retained = b[:7]
    summary = exported["decomposition"]["GRPO_delete_replace_B7"]
    deleted = mean(p) - mean(retained)
    replaced = mean(p) - mean(retained + [min(retained)])
    assert Fraction(summary["delete_B7_advantage"]) == deleted
    assert Fraction(summary["replace_B7_advantage"]) == replaced
    assert summary["delete_B7_advantage_pp"] == float(deleted * 100)
    assert summary["replace_B7_by_36.2_advantage_pp"] == float(replaced * 100)
    p_without = max(p[:4] + p[5:])
    # Base spends seven. Its winner survives seven times, its runner-up wins once.
    b_seven = (7 * max(b) + sorted(b)[-2]) / 8
    cases = {
        "8vs8_k8": (max(p), max(b)),
        "remove_P4_bestavail_7vs8": (p_without, max(b)),
        "remove_P4_both_7": (p_without, b_seven),
        "remove_P4_and_B7_both_7": (p_without, max(retained)),
    }
    questions = exported["omission"]["grpo_three_questions"]
    assert questions.keys() == cases.keys()
    for key, (pv, bv) in cases.items():
        assert Fraction(questions[key]["pesto"]) == pv
        assert Fraction(questions[key]["base"]) == bv
        assert Fraction(questions[key]["gap_pp"]) == (pv - bv) * 100


def pair_totals(task, k, base, pesto):
    """Count by winning ranks, independently of the generator's subset loop."""
    def weights(values):
        for i, value in enumerate(sorted(values, reverse=task == "GRPO")):
            yield value, comb(len(values) - 1 - i, k - 1)
    w = t = l = 0
    for (b, nb), (p, np) in product(weights(base), weights(pesto)):
        if b == p:
            t += nb * np
        elif (p < b) == (task == "nanoGPT"):
            w += nb * np
        else:
            l += nb * np
    return w, t, l


def test_intact_pairs_and_curves_in_reports(exported, pools):
    for k in range(1, 9):
        n = comb(8, k)
        counts, results = [], []
        for task in TASKS:
            pair = exported["omission"]["pair_counts"][f"{task}_k{k}"]
            totals = pair_totals(task, k, *(pools[task, a] for a in SIDES))
            assert totals == (pair["wins"], pair["ties"], pair["losses"])
            assert sum(totals) == pair["denom"] == n ** 2
            counts.append(" / ".join(f"{count:,}" for count in totals))
            intact = exported["reconstruct"]["advantage"][task][str(k)]
            scale, places = (1, 6) if task == "nanoGPT" else (100, 3)
            results.extend(formatted(Fraction(intact[field]) * scale, places)
                           for field in ("base", "pesto", "gap"))
        in_report("omission", k, f"{n ** 2:,}", *counts)
        in_report("reconstruction", k, n, *results)
    reversal = exported["omission"]["reversal_triple_pairs"]
    expected = (reversal["pesto_wins"], reversal["ties"], reversal["base_wins"])
    for i in (1, 5, 6):
        base = pools["nanoGPT", "Base"]
        pesto = pools["nanoGPT", "PESTO"]
        assert pair_totals("nanoGPT", 3, base[:i] + base[i+1:], pesto[:7]) == expected
    assert sum(expected) == reversal["total"] == 1225
    assert reversal["pesto_win_pct"] == expected[0] / 1225 * 100


def test_omission_distributions_and_rounding_bounds(exported):
    singles = exported["omission"]["single_omission"]["records"]
    matrices = exported["omission"]["simultaneous_omission"]["matrices"]
    for k in range(1, 8):
        summaries, minima = [], []
        for task in TASKS:
            scale, places = (1, 6) if task == "nanoGPT" else (100, 3)
            for side in SIDES:
                values = [Fraction(r["gap"]) * scale for r in singles
                          if r["k"] == k and r["task"] == task and r["side_omitted"] == side]
                assert len(values) == 8
                summaries.append(" / ".join(formatted(f(values), places) for f in (min, median, max)))
            gaps = [Fraction(g) for g in matrices[f"{task}_k{k}"].values()]
            assert gaps.count(min(gaps)) == k
            minima.append(formatted(min(gaps) * scale, places))
        in_report("omission", k, *summaries)
        in_report("omission", k, *minima, k)
    for task, smallest in [("nanoGPT", Fraction(107, 350000)), ("GRPO", Fraction(1, 500))]:
        gaps = [r["gap"] for r in singles if r["task"] == task]
        gaps += [r["gap"] for r in exported["reconstruct"]["advantage"][task].values()]
        for k in range(1, 8):
            gaps.extend(matrices[f"{task}_k{k}"].values())
        assert len(gaps) == 568
        assert min(abs(Fraction(g)) for g in gaps) == smallest > Fraction(1, 10000)
