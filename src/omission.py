"""Section 5 omission comparisons and section 7 win/tie/loss counts."""
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb
from pathlib import Path

if __package__:
    from .load_ledger import load_ledger, scores_as_fractions
else:
    from load_ledger import load_ledger, scores_as_fractions


TASKS = ("nanoGPT", "GRPO")
IDS = range(8)
BUDGETS = range(1, 8)


def ek(scores, k, *, lower_better):
    """Expected best of k draws without replacement, using winning-rank weights."""
    n = len(scores)
    if not 1 <= k <= n:
        raise ValueError(f"Budget {k} outside 1..{n}")
    ranked = sorted(scores, reverse=not lower_better)
    total = sum(x * comb(n - i - 1, k - 1) for i, x in enumerate(ranked))
    return total / comb(n, k)


def without(scores, idx):
    return [score for i, score in enumerate(scores) if i != idx]


def checked_curve(task, scores):
    """Compare the exact rank expectation with direct subset enumeration."""
    best = min if task == "nanoGPT" else max
    curve = {}
    for k in range(1, len(scores) + 1):
        value = ek(scores, k, lower_better=task == "nanoGPT")
        winners = [best(group) for group in combinations(scores, k)]
        if value != sum(winners) / len(winners):
            raise ValueError(f"{task} k={k}: subset and rank calculations disagree")
        curve[k] = value
    return curve


def comparison(task, k, base, pesto, **omitted):
    gap = base - pesto if task == "nanoGPT" else pesto - base
    return {
        "task": task, **omitted, "k": k, "gap": str(gap), "gap_float": float(gap),
        "pesto_wins": gap > 0, "tie": gap == 0,
    }


def pair_counts(task, base, pesto, k):
    best = min if task == "nanoGPT" else max
    b = [best(group) for group in combinations(base, k)]
    p = [best(group) for group in combinations(pesto, k)]
    wins = ties = 0
    for bv, pv in product(b, p):
        if bv == pv:
            ties += 1
        elif best(bv, pv) == pv:
            wins += 1
    total = len(b) * len(p)
    return {"wins": wins, "ties": ties, "losses": total - wins - ties, "denom": total}


def grpo_questions(full, reduced):
    b = full["GRPO_Base"]
    p = full["GRPO_PESTO"]
    no_p4 = reduced["GRPO_PESTO"][4][7]
    no_b7 = reduced["GRPO_Base"][7][7]

    def row(pesto, base):
        return {"pesto": str(pesto), "base": str(base), "gap_pp": str((pesto - base) * 100)}

    return {
        "8vs8_k8": row(p[8], b[8]),
        "remove_P4_bestavail_7vs8": row(no_p4, b[8]),
        "remove_P4_both_7": row(no_p4, b[7]),
        "remove_P4_and_B7_both_7": row(no_p4, no_b7),
    }


def summarize(records):
    return {
        "n_comparisons": len(records),
        "pesto_wins": sum(c["pesto_wins"] for c in records),
        "ties": sum(c["tie"] for c in records),
    }


def build_results(pools):
    full, reduced, avg_check = {}, {}, {}
    for name, scores in pools.items():
        task = name.split("_")[0]
        full[name] = checked_curve(task, scores)
        reduced[name] = {i: checked_curve(task, without(scores, i)) for i in IDS}
        # Each k-subset survives precisely 8-k deletions.
        avg_check[name] = all(
            sum(reduced[name][i][k] for i in IDS) / len(IDS) == full[name][k]
            for k in BUDGETS
        )
        if not avg_check[name]:
            raise ValueError(f"{name}: leave-one-out mean differs from intact curve")

    singles, simultaneous = [], []
    matrices, minima, pairs = {}, {}, {}
    for task in TASKS:
        b, p = f"{task}_Base", f"{task}_PESTO"
        for side in ("Base", "PESTO"):
            for i, k in product(IDS, BUDGETS):
                bv = reduced[b][i][k] if side == "Base" else full[b][k]
                pv = reduced[p][i][k] if side == "PESTO" else full[p][k]
                singles.append(comparison(task, k, bv, pv, side_omitted=side, omitted_id=i))

        for db, dp, k in product(IDS, IDS, BUDGETS):
            simultaneous.append(comparison(
                task, k, reduced[b][db][k], reduced[p][dp][k], omit_base=db, omit_pesto=dp
            ))

        for k in BUDGETS:
            name = f"{task}_k{k}"
            cells = [c for c in simultaneous if c["task"] == task and c["k"] == k]
            # Export coordinates in Base,PESTO order, preserving exact fractions.
            matrices[name] = {f"{c['omit_base']},{c['omit_pesto']}": c["gap"] for c in cells}
            minimum = min(Fraction(c["gap"]) for c in cells)
            tied = [
                {field: c[field] for field in ("omit_base", "omit_pesto", "gap")}
                for c in cells if Fraction(c["gap"]) == minimum
            ]
            minima[name] = {"min_gap": str(minimum), "n_tied": len(tied), "cells": tied}

        for k in range(1, 9):
            pairs[f"{task}_k{k}"] = pair_counts(task, pools[b], pools[p], k)

    reversals = [c for c in simultaneous if not c["pesto_wins"] and not c["tie"]]
    # The three reversals share the same top five Base scores. Check all three.
    triple_counts = [
        pair_counts("nanoGPT", without(pools["nanoGPT_Base"], i),
                    without(pools["nanoGPT_PESTO"], 7), 3)
        for i in (1, 5, 6)
    ]
    triple = triple_counts[0]
    if any(count != triple for count in triple_counts):
        raise ValueError("Reversal triple-pair distributions disagree")

    return {
        "single_omission": {
            **summarize(singles), "avg_equals_original": avg_check, "records": singles,
        },
        "simultaneous_omission": {
            **summarize(simultaneous), "losses": len(reversals), "n_reversals": len(reversals),
            "reversals": reversals, "min_cells": minima, "matrices": matrices,
        },
        "grpo_three_questions": grpo_questions(full, reduced),
        "reversal_triple_pairs": {
            "pesto_wins": triple["wins"], "ties": triple["ties"], "base_wins": triple["losses"],
            "total": triple["denom"], "pesto_win_pct": triple["wins"] / triple["denom"] * 100,
        },
        "pair_counts": pairs,
    }


def main():
    _, by_pool = load_ledger()
    out = build_results(scores_as_fractions(by_pool))
    results = Path(__file__).resolve().parents[1] / "results"
    results.mkdir(exist_ok=True)
    (results / "omission.json").write_bytes(json.dumps(out, indent=2).encode("utf-8"))
    for name in ("single_omission", "simultaneous_omission"):
        group = out[name]
        print(name, "comparisons:", group["n_comparisons"], "wins:", group["pesto_wins"],
              "ties:", group["ties"])
    for cell in out["simultaneous_omission"]["reversals"]:
        print("reversal:", cell)


if __name__ == "__main__":
    main()
