"""Validate saved rankings and derive the minimum strict-ID budget per question."""
from bisect import bisect_right
from itertools import accumulate

import numpy as np


def prefix_costs(row, method):
    return list(accumulate((row["tokens"][i] for i in row["order"][method]), initial=0))


def kept_share(prefix, unit, budget):
    """Realized token percentage for the longest affordable complete prefix."""
    if unit == "item":
        k = (len(prefix) - 1) * budget // 100
    elif unit == "token":
        k = bisect_right(prefix, prefix[-1] * budget // 100) - 1
    else:
        raise ValueError(unit)
    return 100 * prefix[k] / prefix[-1]


def measure(row, hybrid_scores=("tfidf", "minilm")):
    qid = row["id"]
    keys, costs, scores = row["keys"], row["tokens"], row["scores"]
    n, total = len(keys), sum(costs)
    gold = set(row["gold"])
    if (len(set(keys)) != n or len(costs) != n or total <= 0 or min(costs) < 0
            or not gold or len(gold) != len(row["gold"]) or not gold <= set(range(n))):
        raise ValueError(f"Invalid candidate list, costs or gold IDs: {qid}")
    row.update(n=n, m=len(gold))
    result = {key: row[key] for key in ("id", "page", "filing", "n", "m")}
    result["page_tokens"] = total
    for method, values in scores.items():
        if len(values) != n or not np.isfinite(values).all():
            raise ValueError(f"Invalid {method} scores: {qid}")
        tie = keys if method == "reference" else range(n)
        expected = sorted(range(n), key=lambda i: (-values[i], tie[i]))
        if row["order"][method] != expected:
            raise ValueError(f"Invalid {method} order: {qid}")

    # Independently validate new rankings and reconstruct older files without a hybrid order.
    primary, secondary = hybrid_scores
    hybrid = sorted(range(n), key=lambda i: (-scores[primary][i], -scores[secondary][i], i))
    if row["order"].setdefault("hybrid", hybrid) != hybrid:
        raise ValueError(f"Invalid hybrid order: {qid}")
    for method, order in row["order"].items():
        rank = max(pos for pos, item in enumerate(order, 1) if item in gold)
        cost = prefix_costs(row, method)[rank]
        result.update({
            method + "_last_gold_rank": rank,
            method + "_tokens_through_last_gold": cost,
            method + "_min_item_budget": (100 * rank + n - 1) // n,
            method + "_min_token_budget": (100 * cost + total - 1) // total,
        })
    result["hybrid_check_order"] = " ".join(map(str, row["order"]["hybrid"]))
    return result
