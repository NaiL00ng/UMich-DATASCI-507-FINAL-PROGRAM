"""Independent recomputation of every pre-specified result from saved rankings.

Design: EXPERIMENT_DESIGN.md and verification/freeze_settings.json, with the three additions accepted on 2026-12-08
(company-level intervals for single-method results, evaluation-minus-development coverage for the transfer result,
and a rehearsed fixed-budget bootstrap).

Inputs are two ranking archives written by verification/rank_items.py:
  --dev   the development archive (the budgets were chosen there)
  --eval  the evaluation archive: the test archive after the single formal run; training or development for a rehearsal
test.json is never opened. Requires numpy only. About one to three minutes.

Usage, from the project root:
  python claude_review/final_analysis/final_analysis.py --dev verification/pre_freeze/dev/rankings.jsonl.gz \\
      --eval <run directory>/test/rankings.jsonl.gz --settings verification/freeze_settings.json --out reproduced/final_analysis_test
"""
import argparse
import csv
import gzip
import hashlib
import json
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

UNITS = ("item", "token")
METHOD_ORDER = ("reference", "tfidf", "minilm", "hybrid", "centroid")
Z = 1.959963984540054
STRATA = {"A": "both miss, multi-item, partly retrieved", "B": "only TF-IDF complete", "C": "only MiniLM complete", "D": "both miss, other"}


# ---------------------------------------------------------------- reading an archive
def load(path, hybrid_keys):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    first, second = hybrid_keys
    rows, disagree = [], 0
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        r = json.loads(line)
        n, s, keys = len(r["keys"]), r["scores"], r["keys"]
        order = {name: sorted(range(n), key=(lambda i, v=values: (-v[i], keys[i])) if name == "reference" else (lambda i, v=values: (-v[i], i)))
                 for name, values in s.items()}
        order["hybrid"] = sorted(range(n), key=lambda i: (-s[first][i], -s[second][i], i))
        disagree += sum(saved != order[name] for name, saved in r["order"].items() if name in order)
        gold, tokens = list(r["gold"]), np.array(r["tokens"])
        q = dict(id=r["id"], filing=r["filing"], company=r["filing"].split("/")[0], page=r["page"], n=n, m=len(gold), keys=keys,
                 gold=gold, tokens=tokens, total=int(tokens.sum()), tfidf_scores=np.array(s["tfidf"]), order=order, min={})
        for name, o in order.items():
            position = {item: k for k, item in enumerate(o, 1)}
            rank = max(position[g] for g in gold)
            cost = int(tokens[o[:rank]].sum())
            q["min"][name] = {"item": -(-100 * rank // n), "token": -(-100 * cost // q["total"])}
        rows.append(q)
    return rows, digest, disagree


def minima(rows, name, unit):
    return np.array([q["min"][name][unit] for q in rows])


def first_reach(minimum, target):
    need = -(-target * len(minimum) // 100)
    counts = np.bincount(minimum, minlength=101).cumsum()
    b = int(np.argmax(counts >= need))
    return b, need, int(counts[b - 1]) if b else 0, int(counts[b])


# ---------------------------------------------------------------- the frozen resampling scheme
class Stream:
    """Sorted cluster IDs, PCG64(seed), multinomial(K, 1/K) weights in batches of 512; statistics are question-weighted."""

    def __init__(self, labels, draws, seed):
        self.names, self.index, sizes = np.unique(np.asarray(labels), return_inverse=True, return_counts=True)
        self.k, self.sizes, self.draws, self.seed = len(self.names), sizes.astype(np.int64), draws, seed

    def sums(self, x):
        x = np.asarray(x, float)
        out = np.zeros((self.k,) + x.shape[1:])
        np.add.at(out, self.index, x)
        return out

    def run(self, columns, budgets, target):
        """One pass over the weights. columns: name -> per-question values (replicate means returned).
        budgets: name -> per-question integer minimum budgets (replicate first budgets at the target returned)."""
        cn, bn = list(columns), list(budgets)
        M = self.sums(np.stack([np.asarray(columns[c], float) for c in cn], 1)) if cn else None
        H = np.concatenate([np.cumsum(self.sums(np.eye(101)[np.asarray(budgets[b])]), 1) for b in bn], 1) if bn else None
        rng, p = np.random.Generator(np.random.PCG64(self.seed)), np.full(self.k, 1 / self.k)
        means, firsts = [], []
        for start in range(0, self.draws, 512):
            w = rng.multinomial(self.k, p, size=min(512, self.draws - start))
            den = w @ self.sizes
            if cn:
                means.append((w @ M) / den[:, None])
            if bn:
                need = (target * den + 99) // 100
                firsts.append(np.argmax((w @ H).reshape(len(w), len(bn), 101) >= need[:, None, None], axis=2))
        means = np.concatenate(means) if cn else np.zeros((self.draws, 0))
        firsts = np.concatenate(firsts) if bn else np.zeros((self.draws, 0), int)
        return {c: means[:, i] for i, c in enumerate(cn)}, {b: firsts[:, i] for i, b in enumerate(bn)}


def interval(rep):
    """95% percentile interval (linear) and bootstrap SE, in percentage points."""
    low, high = np.percentile(100 * rep, [2.5, 97.5])
    return float(low), float(high), float((100 * rep).std(ddof=1))


def grid_interval(rep):
    low, high = np.percentile(rep, [2.5, 97.5], method="inverted_cdf")
    return int(low), int(high)


# ---------------------------------------------------------------- pieces that need no resampling
def uniform_expected(rows):
    """Expected number of complete questions at each item budget when k items are drawn at random: exact rationals."""
    return [sum(Fraction(comb(q["n"] * b // 100, q["m"]), comb(q["n"], q["m"])) for q in rows) for b in range(101)]


def tie_sensitivity(rows):
    """TF-IDF only. Gold placed first or last inside every block of equal scores, and the exact expectation under a random order."""
    best_i, worst_i, best_t, worst_t = [], [], [], []
    expected = [Fraction(0)] * 101
    for q in rows:
        s, g, cost = q["tfidf_scores"], np.array(q["gold"]), q["tokens"]
        weakest = s[g].min()
        above, tied, gold_tied = int((s > weakest).sum()), int((s == weakest).sum()), int((s[g] == weakest).sum())
        best_i.append(-(-100 * (above + gold_tied) // q["n"]))
        worst_i.append(-(-100 * (above + tied) // q["n"]))
        best_t.append(-(-100 * int(cost[s > weakest].sum() + cost[g][s[g] == weakest].sum()) // q["total"]))
        worst_t.append(-(-100 * int(cost[s >= weakest].sum()) // q["total"]))
        for b in range(101):
            k = q["n"] * b // 100
            if k >= above + tied:
                expected[b] += 1
            elif k >= above + gold_tied:
                expected[b] += Fraction(comb(k - above, gold_tied), comb(tied, gold_tied))
    return dict(best_item=np.array(best_i), worst_item=np.array(worst_i), best_token=np.array(best_t), worst_token=np.array(worst_t), expected=expected)


def tie_probability(rows, budget):
    """Per question: probability that a random order inside equal TF-IDF scores keeps every gold item at this item budget."""
    out = []
    for q in rows:
        s, g = q["tfidf_scores"], np.array(q["gold"])
        weakest = s[g].min()
        above, tied, gold_tied, k = int((s > weakest).sum()), int((s == weakest).sum()), int((s[g] == weakest).sum()), q["n"] * budget // 100
        out.append(1.0 if k >= above + tied else comb(k - above, gold_tied) / comb(tied, gold_tied) if k >= above + gold_tied else 0.0)
    return np.array(out)


def kept_share(q, name, unit, budget):
    """Share of the page's tokens actually kept under an item rule or a token rule."""
    cumulative = np.cumsum(q["tokens"][q["order"][name]])
    if unit == "item":
        k = q["n"] * budget // 100
        return (cumulative[k - 1] if k else 0) / q["total"]
    return cumulative[100 * cumulative <= budget * q["total"]].max(initial=0) / q["total"]


def audit_frame(rows, budget):
    frame = []
    for q in rows:
        k, gold = q["n"] * budget // 100, set(q["gold"])
        lexical, semantic = len(gold & set(q["order"]["tfidf"][:k])), len(gold & set(q["order"]["minilm"][:k]))
        if lexical == semantic == q["m"]:
            continue
        stratum = "B" if lexical == q["m"] else "C" if semantic == q["m"] else "A" if q["m"] >= 2 and lexical + semantic > 0 else "D"
        frame.append(dict(stratum=stratum, id=q["id"], filing=q["filing"], evidence_items=q["m"], page_items=q["n"],
                          gold_kept_tfidf=lexical, gold_kept_minilm=semantic))
    return frame


def audit_sample(frame, quotas, stratum_order, hash_seed):
    """First round and refill both in the stated stratum order; inside a stratum by SHA-256 of 'seed|id'; one question per filing."""
    pools = {s: sorted((x for x in frame if x["stratum"] == s), key=lambda x: hashlib.sha256(f"{hash_seed}|{x['id']}".encode("utf-8")).hexdigest())
             for s in stratum_order}
    chosen, filings = [], set()

    def take(stratum, places):
        for x in pools[stratum]:
            if places and x["filing"] not in filings:
                chosen.append(x)
                filings.add(x["filing"])
                places -= 1
        return places

    spare = sum(take(s, quotas[s]) for s in stratum_order)
    for s in stratum_order:
        spare = take(s, spare)
    return chosen


def miss_table(rows, budget, methods):
    out = {}
    for name in methods:
        misses = left = zero = one = single = table = 0
        for q in rows:
            if q["min"][name]["item"] <= budget:
                continue
            outside = [g for g in q["gold"] if g not in set(q["order"][name][:q["n"] * budget // 100])]
            misses, single, left, one = misses + 1, single + (q["m"] == 1), left + len(outside), one + (len(outside) == 1)
            zero += sum(q["tfidf_scores"][g] == 0 for g in outside)
            table += sum(q["keys"][g].startswith("table_") for g in outside)
        out[name] = dict(questions_incomplete=misses, of_which_single_evidence=single, gold_items_left_out=left, table_rows=table,
                         text_spans=left - table, tfidf_score_zero=int(zero), exactly_one_left_out=one)
    return out


# ---------------------------------------------------------------- the report
def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--dev", required=True)
    cli.add_argument("--eval", required=True)
    cli.add_argument("--settings", required=True)
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--label", default="evaluation")
    args = cli.parse_args()
    S = json.loads(Path(args.settings).read_text(encoding="utf-8"))
    draws, seed, primary = S["bootstrap"]["draws"], S["bootstrap"]["seed"], S["primary_target_pct"]
    targets, shared, dev_budgets = S["coverage_targets_pct"], S["shared_budgets_pct"], S["development_budgets_pct"]
    levels = [S["bootstrap"]["cluster"], S["bootstrap"].get("sensitivity_cluster", "company")]
    args.out.mkdir(parents=True, exist_ok=True)
    R = dict(label=args.label, settings_sha256=hashlib.sha256(Path(args.settings).read_bytes()).hexdigest())

    dev, dev_digest, dev_disagree = load(args.dev, S["hybrid"]["descending_scores"])
    ev, ev_digest, ev_disagree = load(args.eval, S["hybrid"]["descending_scores"])
    methods = [m for m in METHOD_ORDER if m in ev[0]["order"]]
    G = len(ev)
    R["archives"] = dict(dev=dict(sha256=dev_digest, questions=len(dev)), evaluation=dict(sha256=ev_digest, questions=G,
                         filings=len({q["filing"] for q in ev}), companies=len({q["company"] for q in ev}), pages=len({q["page"] for q in ev})))
    print(f"development archive sha256 {dev_digest[:16]}: {len(dev)} questions")
    print(f"{args.label} archive sha256 {ev_digest[:16]}: {G} questions, {R['archives']['evaluation']['pages']} pages, "
          f"{R['archives']['evaluation']['filings']} filings, {R['archives']['evaluation']['companies']} companies; methods {methods}")
    print(f"saved orders that differ from my own sort of the saved scores: development {dev_disagree}, {args.label} {ev_disagree}")
    m = np.array([q["m"] for q in ev])
    groups = {"1": m == 1, "2": m == 2, "3+": m >= 3}
    print("questions with 1 / 2 / 3+ evidence items: " + " / ".join(str(int(g.sum())) for g in groups.values())
          + f" | development: {sum(q['m'] == 1 for q in dev)} / {sum(q['m'] == 2 for q in dev)} / {sum(q['m'] >= 3 for q in dev)}")

    # 0. the development budgets in the settings file, recomputed from the development archive
    wrong, exp_dev = [], uniform_expected(dev)
    for name in dev_budgets:
        for unit, by_target in dev_budgets[name].items():
            for t, b in by_target.items():
                if name == "uniform_expected":
                    mine = next(x for x in range(101) if exp_dev[x] * 100 >= int(t) * len(dev))
                else:
                    mine = first_reach(minima(dev, name, unit), int(t))[0]
                if mine != b:
                    wrong.append((name, unit, t, b, mine))
    print(f"\n0. development budgets in the settings file that I cannot reproduce from the development archive: {wrong if wrong else 'none (33 checked)'}")

    # 1. targets on the evaluation split
    print(f"\n1. FIRST BUDGET REACHING EACH TARGET ON THE {args.label.upper()} SPLIT (descriptive)")
    R["targets"] = {}
    for name in methods:
        for unit in UNITS:
            cells = []
            for t in targets:
                b, need, before, at = first_reach(minima(ev, name, unit), t)
                R["targets"][f"{name}|{unit}|{t}"] = dict(budget=b, need=need, complete_one_step_earlier=before, complete=at)
                cells.append(f"B{t} = {b} ({before} -> {at}, need {need})")
            print(f"  {name:9s} {unit:5s} " + " | ".join(cells))
    exp_ev = uniform_expected(ev)
    R["uniform"] = {str(t): next(b for b in range(101) if exp_ev[b] * 100 >= t * G) for t in targets}
    print(f"  uniform   item  expected-coverage budgets B80 / B90 / B95 = {list(R['uniform'].values())}; expected coverage at the development budgets "
          + ", ".join(f"{b}%: {100 * float(exp_ev[b]) / G:.2f}%" for b in dev_budgets["uniform_expected"]["item"].values()))

    # resampling: one pass per cluster level on each archive
    def ind(rows, name, unit, budget):
        return (minima(rows, name, unit) <= budget).astype(float)

    columns = {}
    for name in methods:
        for unit in UNITS:
            for t in targets:
                columns[f"transfer|{name}|{unit}|{t}"] = ind(ev, name, unit, dev_budgets[name][unit][str(t)])
            for b in shared[unit]:
                columns[f"single|{name}|{unit}|{b}"] = ind(ev, name, unit, b)
    pairs = [("tfidf", "minilm"), ("hybrid", "tfidf"), ("hybrid", "minilm")]
    for a, b2 in pairs:
        for unit in UNITS:
            for b in shared[unit]:
                columns[f"paired|{a}|{b2}|{unit}|{b}"] = ind(ev, a, unit, b) - ind(ev, b2, unit, b)
    for b in shared["item"]:                                     # TF-IDF with a random order inside ties, instead of the frozen text-first rule
        chance = tie_probability(ev, b)
        columns[f"ties|coverage|{b}"] = chance
        columns[f"ties|minus_minilm|{b}"] = chance - ind(ev, "minilm", "item", b)
        columns[f"ties|hybrid_minus|{b}"] = ind(ev, "hybrid", "item", b) - chance
    budgets = {f"{name}|{unit}": minima(ev, name, unit) for name in methods for unit in UNITS}
    dev_columns = {f"transfer|{name}|{unit}|{t}": ind(dev, name, unit, dev_budgets[name][unit][str(t)])
                   for name in methods if name in dev[0]["order"] for unit in UNITS for t in targets}
    rep, first, dev_rep = {}, {}, {}
    for level in levels:
        rep[level], first[level] = Stream([q[level] for q in ev], draws, seed).run(columns, budgets, primary)
        dev_rep[level], _ = Stream([q[level] for q in dev], draws, seed).run(dev_columns, {}, primary)
    k_ev = {level: len({q[level] for q in ev}) for level in levels}
    print(f"\nresampling: {draws} draws, PCG64 seed {seed}; clusters on the {args.label} split: " + ", ".join(f"{k_ev[l]} by {l}" for l in levels))

    # 2. re-solved B(primary) and the paired gap
    print(f"\n2. B{primary} RE-SOLVED IN EVERY DRAW, AND MiniLM MINUS TF-IDF (integer endpoints, inverted CDF)")
    R["budget_intervals"] = {}
    for unit in UNITS:
        for level in levels:
            cells = []
            for name in methods:
                point = R["targets"][f"{name}|{unit}|{primary}"]["budget"]
                low, high = grid_interval(first[level][f"{name}|{unit}"])
                R["budget_intervals"][f"{name}|{unit}|{level}"] = dict(point=point, low=low, high=high)
                cells.append(f"{name} {point} [{low}, {high}]")
            gap = first[level][f"minilm|{unit}"] - first[level][f"tfidf|{unit}"]
            point = R["targets"][f"minilm|{unit}|{primary}"]["budget"] - R["targets"][f"tfidf|{unit}|{primary}"]["budget"]
            low, high = grid_interval(gap)
            R["budget_intervals"][f"minilm_minus_tfidf|{unit}|{level}"] = dict(point=point, low=low, high=high)
            print(f"  {unit:5s} by {level:7s}: " + " | ".join(cells) + f" | MiniLM minus TF-IDF {point:+d} [{low:+d}, {high:+d}]")

    # 3. transfer of the development budgets
    print(f"\n3. DEVELOPMENT BUDGETS ON THE {args.label.upper()} SPLIT, BUDGET HELD FIXED IN EVERY DRAW")
    print("   coverage, minus target, 95% interval and SE by each cluster level; then this split minus development with the two SEs combined")
    R["transfer"], table = {}, []
    for name in methods:
        for unit in UNITS:
            for t in targets:
                key, b = f"transfer|{name}|{unit}|{t}", dev_budgets[name][unit][str(t)]
                x = columns[key]
                row = dict(method=name, unit=unit, target=t, development_budget=b, complete=int(x.sum()), questions=G, coverage=100 * x.mean(), minus_target=100 * x.mean() - t)
                line = f"  {name:9s} {unit:5s} B{t} = {b:3d}%: {int(x.sum())}/{G} = {100 * x.mean():.2f}% ({100 * x.mean() - t:+.2f})"
                for level in levels:
                    low, high, se = interval(rep[level][key])
                    row.update({f"low_{level}": low, f"high_{level}": high, f"se_{level}": se})
                    line += f" | {level} [{low:.2f}, {high:.2f}] SE {se:.2f}"
                if key in dev_columns:
                    d = dev_columns[key]
                    row.update(development_complete=int(d.sum()), development_questions=len(dev), development_coverage=100 * d.mean(), difference=100 * (x.mean() - d.mean()))
                    line += f" | minus development {100 * (x.mean() - d.mean()):+.2f}"
                    for level in levels:
                        se = float(np.hypot(interval(rep[level][key])[2], interval(dev_rep[level][key])[2]))
                        lo, hi = row["difference"] - Z * se, row["difference"] + Z * se
                        row.update({f"difference_se_{level}": se, f"difference_low_{level}": lo, f"difference_high_{level}": hi})
                        line += f", {level} SE {se:.2f} [{lo:+.2f}, {hi:+.2f}]"
                R["transfer"][f"{name}|{unit}|{t}"] = row
                table.append(row)
                if t == primary:
                    print(line)
    write_csv(args.out / "transfer.csv", table)

    # 4. shared budgets
    print("\n4. SHARED BUDGETS: coverage of each method, and paired differences in percentage points")
    R["shared"], table = {}, []
    for unit in UNITS:
        for b in shared[unit]:
            cells = []
            for name in methods:
                key = f"single|{name}|{unit}|{b}"
                x = columns[key]
                row = dict(kind="coverage", first=name, second="", unit=unit, budget=b, complete=int(x.sum()), questions=G, value=100 * x.mean())
                for level in levels:
                    low, high, se = interval(rep[level][key])
                    row.update({f"low_{level}": low, f"high_{level}": high, f"se_{level}": se})
                R["shared"][key] = row
                table.append(row)
                cells.append(f"{name} {int(x.sum())} ({100 * x.mean():.1f}%)")
            print(f"  {unit:5s} {b}%: " + " | ".join(cells))
    for a, b2 in pairs:
        if a not in methods or b2 not in methods:
            continue
        for unit in UNITS:
            for b in shared[unit]:
                key = f"paired|{a}|{b2}|{unit}|{b}"
                d = columns[key]
                row = dict(kind="difference", first=a, second=b2, unit=unit, budget=b, complete=int((d > 0).sum()), questions=G, value=100 * d.mean(), only_second=int((d < 0).sum()))
                line = f"  {a} minus {b2:6s} {unit:5s} {b}%: {100 * d.mean():+.2f} (only {a} {int((d > 0).sum())}, only {b2} {int((d < 0).sum())})"
                for level in levels:
                    low, high, se = interval(rep[level][key])
                    row.update({f"low_{level}": low, f"high_{level}": high, f"se_{level}": se})
                    line += f" | {level} [{low:+.2f}, {high:+.2f}] SE {se:.2f}"
                R["shared"][key] = row
                table.append(row)
                print(line)
    write_csv(args.out / "shared_budgets.csv", table)

    # 5. evidence-count groups
    audit_budget = S["audit"]["item_budget_pct"]
    print(f"\n5. BY NUMBER OF EVIDENCE ITEMS (complete / questions), item budgets")
    R["evidence_groups"] = {}
    dev_m = np.array([q["m"] for q in dev])
    dev_share = {"1": (dev_m == 1).mean(), "2": (dev_m == 2).mean(), "3+": (dev_m >= 3).mean()}
    for name in methods:
        for label, b in ((f"shared {audit_budget}%", audit_budget), (f"development B{primary}", dev_budgets[name]["item"][str(primary)])):
            ok = minima(ev, name, "item") <= b
            cells = {g: (int(ok[mask].sum()), int(mask.sum())) for g, mask in groups.items()}
            standard = sum(dev_share[g] * (c / n if n else 0) for g, (c, n) in cells.items())
            R["evidence_groups"][f"{name}|{b}"] = dict(cells={g: list(v) for g, v in cells.items()}, coverage=100 * ok.mean(), with_development_mix=100 * standard)
            print(f"  {name:9s} at {b:3d}% ({label}): " + " | ".join(f"{g}: {c}/{n} = {100 * c / n:.1f}%" for g, (c, n) in cells.items())
                  + f" | all {100 * ok.mean():.2f}% | with the development mix of groups {100 * standard:.2f}%")

    # 6. TF-IDF ties
    ties = tie_sensitivity(ev)
    print("\n6. TF-IDF TIES: budgets for 80 / 90 / 95%")
    R["ties"] = {}
    for label, v in (("text-first rule (frozen)", minima(ev, "tfidf", "item")), ("gold first inside ties", ties["best_item"]), ("gold last inside ties", ties["worst_item"])):
        R["ties"][f"item|{label}"] = [first_reach(v, t)[0] for t in targets]
        print(f"  item  {label:26s} {R['ties'][f'item|{label}']} | complete at {shared['item']}: {[int((v <= b).sum()) for b in shared['item']]}")
    R["ties"]["item|random order, exact expectation"] = [next(b for b in range(101) if ties["expected"][b] * 100 >= t * G) for t in targets]
    print(f"  item  {'random order, exact':26s} {R['ties']['item|random order, exact expectation']} | expected complete at {shared['item']}: {[round(float(ties['expected'][b]), 2) for b in shared['item']]}")
    for label, v in (("text-first rule (frozen)", minima(ev, "tfidf", "token")), ("gold first inside ties", ties["best_token"]), ("gold last inside ties", ties["worst_token"])):
        R["ties"][f"token|{label}"] = [first_reach(v, t)[0] for t in targets]
        print(f"  token {label:26s} {R['ties'][f'token|{label}']}")

    print("  the three shared item budgets again with TF-IDF scored as the expectation over random orders inside ties (frozen rule in brackets):")
    for b in shared["item"]:
        line = f"    {b}%: TF-IDF expected coverage {100 * columns[f'ties|coverage|{b}'].mean():.2f}% [{100 * columns[f'single|tfidf|item|{b}'].mean():.2f}%]"
        for key, label, frozen in ((f"ties|minus_minilm|{b}", "TF-IDF minus MiniLM", f"paired|tfidf|minilm|item|{b}"), (f"ties|hybrid_minus|{b}", "hybrid minus TF-IDF", f"paired|hybrid|tfidf|item|{b}")):
            cells = []
            for level in levels:
                low, high, se = interval(rep[level][key])
                cells.append(f"{level} [{low:+.2f}, {high:+.2f}]")
                R["ties"][f"{key}|{level}"] = dict(value=100 * columns[key].mean(), low=low, high=high, se=se)
            line += f" | {label} {100 * columns[key].mean():+.2f} [{100 * columns[frozen].mean():+.2f}] " + " ".join(cells)
        print(line)

    # 7. tokens actually kept
    print(f"\n7. SHARE OF PAGE TOKENS ACTUALLY KEPT AT THE DEVELOPMENT B{primary} (mean over questions)")
    R["kept_tokens"] = {}
    for name in methods:
        cells = []
        for unit in UNITS:
            b = dev_budgets[name][unit][str(primary)]
            share = 100 * float(np.mean([kept_share(q, name, unit, b) for q in ev]))
            R["kept_tokens"][f"{name}|{unit}"] = dict(budget=b, mean_share=share)
            cells.append(f"{unit} budget {b}% keeps {share:.1f}%")
        print(f"  {name:9s} " + " | ".join(cells))

    # 8. audit sample and the table of all misses
    frame = audit_frame(ev, audit_budget)
    sample = audit_sample(frame, S["audit"]["quotas"], S["audit"]["stratum_order"], S["audit"]["hash_seed"])
    R["audit"] = dict(frame={s: sum(x["stratum"] == s for x in frame) for s in STRATA}, sample={s: sum(x["stratum"] == s for x in sample) for s in STRATA},
                      filings=len({x["filing"] for x in sample}), ids=[x["id"] for x in sample])
    print(f"\n8. AUDIT at {audit_budget}% of items: frame {len(frame)} of {G} questions; by stratum {R['audit']['frame']}; "
          f"drawn {len(sample)} from {R['audit']['filings']} filings {R['audit']['sample']}")
    write_csv(args.out / "audit_sample.csv", [dict(x, stratum=f"{x['stratum']} {STRATA[x['stratum']]}") for x in sample])
    R["misses"] = miss_table(ev, audit_budget, [n for n in ("tfidf", "minilm", "hybrid") if n in methods])
    for name, v in R["misses"].items():
        print(f"  all {name} misses: {v['questions_incomplete']} questions ({v['of_which_single_evidence']} with one evidence item); {v['gold_items_left_out']} gold items left out "
              f"({v['table_rows']} table rows, {v['text_spans']} text spans; TF-IDF score 0 for {v['tfidf_score_zero']}); exactly one left out in {v['exactly_one_left_out']} questions")

    (args.out / "results.json").write_text(json.dumps(R, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"\nwritten: {args.out}/results.json, transfer.csv, shared_budgets.csv, audit_sample.csv")


def write_csv(path, records):
    fields = []
    for r in records:
        fields += [k for k in r if k not in fields]
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
