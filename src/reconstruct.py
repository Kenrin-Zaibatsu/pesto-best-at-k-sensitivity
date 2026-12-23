"""Reconstruct Figure 8 (PESTO Best@k) from frozen 32 scores.

Two independent implementations:
  A) subset enumeration  (take best raw score per subset, average)
  B) rank formula        E(k) = sum_r s_r * C(n-r, k-1) / C(n,k)

Outputs results/reconstruction.json with per-pool curves, agreement checks,
endpoints, monotonicity, ID-order invariance, winner weights.
"""
import json, itertools
from fractions import Fraction
from math import comb
from pathlib import Path

if __package__:
    from .load_ledger import load_ledger, scores_as_fractions
else:
    from load_ledger import load_ledger, scores_as_fractions


# lower-is-better for nanoGPT (loss), higher-is-better for GRPO (accuracy)
lower_better = {"nanoGPT_Base": True, "nanoGPT_PESTO": True,
                "GRPO_Base": False, "GRPO_PESTO": False}

def impl_A(scores, k, lower_better_pool):
    # enumerate all C(n,k) subsets, best raw score, average
    n = len(scores)
    total = Fraction(0)
    cnt = 0
    for subset in itertools.combinations(range(n), k):
        vals = [scores[i] for i in subset]
        if lower_better_pool:
            best = min(vals)
        else:
            best = max(vals)
        total += best
        cnt += 1
    return total, cnt

def impl_B(scores, k, lower_better_pool):
    # rank formula: sort best-first
    n = len(scores)
    if lower_better_pool:
        order = sorted(range(n), key=lambda i: (scores[i], i))  # ascending = best first
    else:
        order = sorted(range(n), key=lambda i: (-scores[i], i))  # descending = best first
    s = [scores[i] for i in order]  # best first
    total = Fraction(0)
    for r in range(1, n - k + 2):  # r=1..n-k+1
        total += s[r-1] * comb(n - r, k - 1)
    den = comb(n, k)
    return total, den

def curve(pool_name, scores):
    lb = lower_better[pool_name]
    res = {}
    for k in range(1, 9):
        tA, cA = impl_A(scores, k, lb)
        tB, cB = impl_B(scores, k, lb)
        if cA != cB or cA != comb(len(scores), k) or tA != tB:
            raise ValueError(f"{pool_name} k={k}: subset and rank calculations disagree")
        res[k] = {"numerator": str(tA), "denominator": cA,
                  "value": float(tA / cA), "value_frac": str(tA / cA)}
    # monotonicity: as k grows, best-of-larger-subset should improve (lower loss / higher acc)
    vals = [Fraction(res[k]["value_frac"]) for k in range(1,9)]
    if lb:
        mono = all(vals[i] >= vals[i+1] for i in range(7))  # non-increasing loss
    else:
        mono = all(vals[i] <= vals[i+1] for i in range(7))  # non-decreasing acc
    # ID-order invariance: shuffle ids, recompute k=1..8 via B
    import random
    rng = random.Random(42)
    for trial in range(5):
        perm = list(range(len(scores)))
        rng.shuffle(perm)
        shuf = [scores[i] for i in perm]
        for k in range(1,9):
            tS, cS = impl_B(shuf, k, lb)
            # compare to original numerator/denom
            if tS != Fraction(res[k]["numerator"]) or cS != res[k]["denominator"]:
                raise ValueError(f"{pool_name} k={k}: result changed after shuffling")
    best = min(scores) if pool_name.startswith("nanoGPT_") else max(scores)
    if not mono or vals[0] != sum(scores) / len(scores) or vals[-1] != best:
        raise ValueError(f"{pool_name}: inconsistent direction or endpoints")
    return res, mono


def main():
    _, by_pool = load_ledger()
    pools = scores_as_fractions(by_pool)
    out = {}
    for name, scores in pools.items():
        c, mono = curve(name, scores)
        out[name] = {"curve": c, "monotonic": mono}

    # PESTO advantage table (plan section 4)
    adv = {}
    for task in ["nanoGPT", "GRPO"]:
        base = out[f"{task}_Base"]["curve"]
        pesto = out[f"{task}_PESTO"]["curve"]
        for k in range(1,9):
            b = Fraction(base[k]["value_frac"])
            p = Fraction(pesto[k]["value_frac"])
            if task == "nanoGPT":
                gap = b - p  # loss: base - pesto, positive favors pesto
            else:
                gap = p - b  # acc: pesto - base, positive favors pesto
            adv.setdefault(task, {})[k] = {"base": str(b), "pesto": str(p),
                                           "gap": str(gap), "gap_float": float(gap)}

    # winner weights sum to 1 check: for each pool/k, sum over r of C(n-r,k-1)/C(n,k) == 1
    ww_ok = True
    for scores in pools.values():
        n = len(scores)
        for k in range(1,9):
            wsum = sum(Fraction(comb(n-r, k-1), comb(n,k)) for r in range(1, n-k+2))
            if wsum != 1:
                ww_ok = False

    result = {
        "pools": out,
        "advantage": adv,
        "winner_weights_sum_to_one": ww_ok,
        "all_implementations_agree": True,
    }
    results = Path(__file__).resolve().parents[1] / "results"
    results.mkdir(exist_ok=True)
    (results / "reconstruction.json").write_bytes(json.dumps(result, indent=2).encode("utf-8"))
    print("written")
    print("winner_weights_sum_to_one:", ww_ok)
    for task in ["nanoGPT","GRPO"]:
        print(task)
        for k in range(1,9):
            a = adv[task][k]
            print(f"  k={k}: base={a['base']} pesto={a['pesto']} gap={a['gap']}")
    print("monotonic:", {n: out[n]["monotonic"] for n in out})


if __name__ == "__main__":
    main()
