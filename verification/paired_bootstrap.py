"""Question-weighted coverage and budget intervals with paired filing resampling."""

import numpy as np


def _filing_groups(filings, draws):
    labels = np.asarray(filings)
    if labels.ndim != 1 or any(not isinstance(label, str) or not label.strip() for label in labels):
        raise ValueError("Provide one nonempty filing ID per question.")
    if not isinstance(draws, (int, np.integer)) or draws < 2:
        raise ValueError("At least two bootstrap draws are required.")
    # Sorted filing IDs keep draws independent of question order.
    names, index, sizes = np.unique(labels, return_inverse=True, return_counts=True)
    if len(names) < 2:
        raise ValueError("At least two filings are required.")
    return index, sizes


def _draw_weights(k, draws, seed):
    if isinstance(seed, (np.random.Generator, np.random.BitGenerator, np.random.RandomState)):
        rng = np.random.default_rng(seed)
    else:
        rng = np.random.Generator(np.random.PCG64(seed))
    probabilities = np.full(k, 1 / k)
    for start in range(0, draws, 512):
        stop = min(start + 512, draws)
        yield slice(start, stop), rng.multinomial(k, probabilities, size=stop - start)


def paired_bootstrap(filings, first, second, *, draws, seed):
    """Compare two aligned binary arrays of shape (questions,) or (questions, points).

    Each row belongs to one filing. A replicate draws K of the K distinct
    filings with replacement, sharing multiplicities across methods and points.
    Return one dict per point with first minus second, 95% percentile limits
    and the bootstrap standard error, all in percentage points.
    """
    index, sizes = _filing_groups(filings, draws)
    first = np.asarray(first)
    second = np.asarray(second)
    if first.shape != second.shape or first.ndim not in (1, 2) or not first.size:
        raise ValueError("Expected nonempty paired arrays of equal shape.")
    if index.size != first.shape[0]:
        raise ValueError("Provide one filing ID per question.")
    if not all(np.all((x == 0) | (x == 1)) for x in (first, second)):
        raise ValueError("Coverage indicators must be binary.")
    delta = (first.astype(float) - second).reshape(index.size, -1)
    totals = np.zeros((len(sizes), delta.shape[1]))
    np.add.at(totals, index, delta)

    replicates = np.empty((draws, delta.shape[1]))
    # Filings have different sizes, so each draw has its own question count.
    for batch, weights in _draw_weights(len(sizes), draws, seed):
        replicates[batch] = 100 * (weights @ totals) / (weights @ sizes)[:, None]

    point = 100 * delta.mean(axis=0)
    low, high = np.percentile(replicates, [2.5, 97.5], axis=0)
    se = replicates.std(axis=0, ddof=1)
    return [
        {"difference_pp": float(d), "low_pp": float(lo), "high_pp": float(hi), "se_pp": float(s)}
        for d, lo, hi, s in zip(point, low, high, se)
    ]


def coverage_bootstrap(clusters, indicators, *, draws, seed):
    """Coverage (%) of each binary column, at its original fixed budget."""
    columns = np.asarray(indicators)
    paired = paired_bootstrap(clusters, columns, np.zeros_like(columns), draws=draws, seed=seed)
    return [
        {"coverage": r["difference_pp"], "low": r["low_pp"], "high": r["high_pp"], "se": r["se_pp"]}
        for r in paired
    ]


def budget_bootstrap(filings, minima, *, target, draws, seed):
    """Estimate each method's first budget at the target and MiniLM minus TF-IDF.

    Minima are integer percentages for individual questions, aligned with
    filings. Each draw recomputes the threshold from the resampled questions.
    The 95% bounds use empirical quantiles on the integer grid.
    """
    index, sizes = _filing_groups(filings, draws)
    if not isinstance(target, (int, np.integer)) or not 0 <= target <= 100:
        raise ValueError("Target must be an integer percentage from 0 to 100.")
    if not {"tfidf", "minilm"} <= minima.keys() or "minilm_minus_tfidf" in minima:
        raise ValueError("Supply tfidf and minilm minima and leave the paired gap to be computed.")

    # Each column counts questions covered at one budget, grouped by filing.
    hits, point, replicates = {}, {}, {}
    target = int(target)
    required = (target * index.size + 99) // 100
    for name, values in minima.items():
        values = np.asarray(values)
        if (values.shape != index.shape or not np.issubdtype(values.dtype, np.integer)
                or np.any(values < 0) or np.any(values > 100)):
            raise ValueError(f"Expected one integer budget from 0 to 100 per question for {name}.")
        counts = np.zeros((len(sizes), 101))
        np.add.at(counts, (index, values), 1)
        hits[name] = counts.cumsum(axis=1)
        point[name] = int(np.argmax(hits[name].sum(axis=0) >= required))
        replicates[name] = np.empty(draws, dtype=int)

    for batch, weights in _draw_weights(len(sizes), draws, seed):
        required = (target * (weights @ sizes) + 99) // 100
        for name, curve in hits.items():
            replicates[name][batch] = np.argmax(weights @ curve >= required[:, None], axis=1)

    point["minilm_minus_tfidf"] = point["minilm"] - point["tfidf"]
    replicates["minilm_minus_tfidf"] = replicates["minilm"] - replicates["tfidf"]
    result = {}
    for name, values in replicates.items():
        low, high = np.percentile(values, [2.5, 97.5], method="inverted_cdf")
        result[name] = {"point": point[name], "low": int(low), "high": int(high)}
    return result
