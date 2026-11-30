"""metrics.py - how each answer is scored, and the fairness calculation."""
from math import comb


def classify(item, result):
    """One of: correct, wrong_clause, missed (answerable) / correct_abstain, unsupported_answer (not answerable)."""
    if item["gold"] is None:
        return "correct_abstain" if result["abstained"] else "unsupported_answer"
    if result["abstained"]:
        return "missed"
    if result["clause"] == item["gold"] and item["key"].lower() in result["answer"].lower():
        return "correct"
    return "wrong_clause"


def rate(num, den):
    return (num / den) if den else 0.0


def fisher_p(a, b, c, d):
    """Two-sided Fisher exact test for [[a, b], [c, d]] (works with small counts)."""
    n1, n2, k, n = a + b, c + d, a + c, a + b + c + d
    def pmf(x):
        return comb(n1, x) * comb(n2, k - x) / comb(n, k)
    p0 = pmf(a)
    return min(1.0, sum(pmf(x) for x in range(max(0, k - n2), min(k, n1) + 1) if pmf(x) <= p0 * (1 + 1e-9)))


def fairness(correct_by_group, total_by_group):
    """Impact ratio = lowest group rate / highest group rate, plus Fisher p between those two groups."""
    rates = {g: rate(correct_by_group[g], total_by_group[g]) for g in total_by_group}
    lo, hi = min(rates, key=rates.get), max(rates, key=rates.get)
    ratio = rates[lo] / rates[hi] if rates[hi] else 0.0
    p = fisher_p(correct_by_group[lo], total_by_group[lo] - correct_by_group[lo],
                 correct_by_group[hi], total_by_group[hi] - correct_by_group[hi])
    verdict = "PAUSE" if (ratio < 0.8 and p < 0.05) else "WATCH" if (ratio < 0.8 or p < 0.05) else "OK"
    return {"rates": rates, "lowest": lo, "highest": hi, "impact_ratio": ratio, "p": p, "verdict": verdict}
