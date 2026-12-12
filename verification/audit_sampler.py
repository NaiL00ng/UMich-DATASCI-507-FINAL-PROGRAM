"""Deterministic, filing-disjoint sampling of retrieval errors."""
from hashlib import sha256


LABELS = {
    "A": "A both miss, multi-item, partly retrieved",
    "B": "B only TF-IDF complete",
    "C": "C only MiniLM complete",
    "D": "D both miss, other",
}


def audit_frame(rows, *, budget):
    """Classify questions directly from saved rankings and annotated positions."""
    if not isinstance(budget, int) or not 0 <= budget <= 100:
        raise ValueError("Expected an integer item budget from 0 to 100.")
    frame = []
    for row in rows:
        n = len(row["keys"])
        gold = set(row["gold"])
        k = n * budget // 100
        lexical = len(gold.intersection(row["order"]["tfidf"][:k]))
        semantic = len(gold.intersection(row["order"]["minilm"][:k]))
        if lexical == semantic == len(gold):
            continue
        if lexical == len(gold):
            group = "B"
        elif semantic == len(gold):
            group = "C"
        elif len(gold) >= 2 and lexical + semantic > 0:
            group = "A"
        else:
            group = "D"
        frame.append({
            "stratum": LABELS[group], "id": row["id"], "filing": row["filing"],
            "evidence_items": len(gold), "page_items": n,
            "gold_kept_tfidf": lexical, "gold_kept_minilm": semantic,
        })
    return frame


def audit_sample(frame, *, quotas, stratum_order, hash_seed):
    """Honor quotas, then fill any shortfall in the same explicit stratum order."""
    if sorted(stratum_order) != sorted(LABELS) or set(quotas) != set(LABELS):
        raise ValueError("Supply all four strata exactly once.")
    if any(not isinstance(q, int) or q < 0 for q in quotas.values()):
        raise ValueError("Quotas must be nonnegative integers.")

    def priority(row):
        return sha256(f"{hash_seed}|{row['id']}".encode("utf-8")).digest()

    pools = {letter: [] for letter in stratum_order}
    for row in sorted(frame, key=priority):
        pools[row["stratum"][0]].append(row)
    remaining = {letter: iter(pool) for letter, pool in pools.items()}
    sample = []
    seen = set()
    target = sum(quotas.values())
    for refill in (False, True):
        for letter in stratum_order:
            limit = target if refill else len(sample) + quotas[letter]
            while len(sample) < limit:
                candidate = next(remaining[letter], None)
                if candidate is None:
                    break
                if candidate["filing"] not in seen:
                    seen.add(candidate["filing"])
                    sample.append(candidate)
    return sample
