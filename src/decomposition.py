"""Section 6 — mean-gain decomposition (rank, median/tail, delete/replace B7)."""
import json
from fractions import Fraction
from pathlib import Path

if __package__:
    from .load_ledger import load_ledger, scores_as_fractions
else:
    from load_ledger import load_ledger, scores_as_fractions


def analyze(name, base, pesto, higher_better):
    # favorable direction: GRPO higher better -> pesto - base; nanoGPT lower better -> base - pesto
    # Keep exact fractions in source units. Only accuracy differences convert to pp.
    unit, scale = ("pp", 100) if higher_better else ("loss", 1)
    # worst->best ordering
    if higher_better:
        b_order = sorted(range(8), key=lambda i: (base[i], i))   # ascending = worst first
        p_order = sorted(range(8), key=lambda i: (pesto[i], i))
        fav = lambda b, p: p - b
    else:
        b_order = sorted(range(8), key=lambda i: (-base[i], i))  # descending = worst first (highest loss worst)
        p_order = sorted(range(8), key=lambda i: (-pesto[i], i))
        fav = lambda b, p: b - p
    bs = [base[i] for i in b_order]
    ps = [pesto[i] for i in p_order]
    # by rank
    rank_contribs = []
    for i in range(8):
        c = fav(bs[i], ps[i]) / 8
        rank_contribs.append({"rank_worst_first": i, "base": str(bs[i]), "pesto": str(ps[i]),
                              "contrib": str(c), f"contrib_{unit}": float(c * scale)})
    mean_adv = sum(fav(bs[i], ps[i]) for i in range(8)) / 8
    # median
    def median(xs):
        xs = sorted(xs)
        return (xs[3] + xs[4]) / 2
    med_b = median(base); med_p = median(pesto)
    med_adv = fav(med_b, med_p)  # favorable
    # center & tails
    worse_tail = Fraction(0); better_tail = Fraction(0)
    for i in range(8):
        dev_b = bs[i] - med_b
        dev_p = ps[i] - med_p
        dev_fav = fav(dev_b, dev_p)  # (pesto dev - base dev) or (base dev - pesto dev) in favorable
        if i < 4:
            worse_tail += dev_fav
        else:
            better_tail += dev_fav
    worse_tail /= 8; better_tail /= 8
    # percentages of total
    total = mean_adv
    rank_pct = [(float(fav(bs[i],ps[i])/8 / total * 100) if total != 0 else 0) for i in range(8)]
    return {
        "mean_advantage": str(mean_adv),
        f"mean_advantage_{unit}": float(mean_adv * scale),
        "median_base": str(med_b), "median_pesto": str(med_p),
        "median_advantage": str(med_adv),
        f"median_advantage_{unit}": float(med_adv * scale),
        "rank_contributions": rank_contribs,
        "rank_contributions_pct_of_total": rank_pct,
        "worse_tail": str(worse_tail), "better_tail": str(better_tail),
        "tail_sum_check": str(worse_tail + better_tail + med_adv),
    }


def b7_sensitivity(base, pesto):
    """Remove proposal ID 7, or replace its score with the lowest retained score."""
    retained = [score for idx, score in enumerate(base) if idx != 7]
    replacement = min(retained)
    deleted_mean = sum(retained) / len(retained)
    replaced_mean = (sum(retained) + replacement) / len(base)
    pesto_mean = sum(pesto) / len(pesto)
    replacement_pct = f"{float(replacement * 100):g}"
    return {
        "delete_B7_advantage": str(pesto_mean - deleted_mean),
        "replace_B7_advantage": str(pesto_mean - replaced_mean),
        "delete_B7_advantage_pp": float((pesto_mean - deleted_mean) * 100),
        f"replace_B7_by_{replacement_pct}_advantage_pp": float((pesto_mean - replaced_mean) * 100),
        "base_mean_after_delete": str(deleted_mean),
        "base_mean_after_replace": str(replaced_mean),
    }


def main():
    _, by_pool = load_ledger()
    scores = scores_as_fractions(by_pool)
    base_gr, pesto_gr = scores["GRPO_Base"], scores["GRPO_PESTO"]
    res = {
        "nanoGPT": analyze("nanoGPT", scores["nanoGPT_Base"], scores["nanoGPT_PESTO"], False),
        "GRPO": analyze("GRPO", base_gr, pesto_gr, True),
        "GRPO_delete_replace_B7": b7_sensitivity(base_gr, pesto_gr),
    }
    results = Path(__file__).resolve().parents[1] / "results"
    results.mkdir(exist_ok=True)
    (results / "decomposition.json").write_bytes(json.dumps(res, indent=2).encode("utf-8"))
    print("nanoGPT mean advantage:", res["nanoGPT"]["mean_advantage"])
    print("GRPO mean advantage (pp):", res["GRPO"]["mean_advantage_pp"])
    print("GRPO B7 sensitivity:", res["GRPO_delete_replace_B7"])


if __name__ == "__main__":
    main()
