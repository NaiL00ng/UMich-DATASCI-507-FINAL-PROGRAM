"""Reviewer's own comparison of an independent recomputation with the formal test results (2026-12-08).

Compares <mine>/results.json, transfer.csv, shared_budgets.csv and audit_sample.csv, written by
claude_review/final_analysis/final_analysis.py, with the files in verification/final_results/test/.
Integers, strings and case IDs must be identical; continuous values must agree as text with two decimals (the rule
requested for this review). The largest absolute difference is reported as well, so that a rounding-boundary artefact
could be told apart from a real difference. Both directions are walked: fields that exist on one side only are listed
instead of being skipped. The two paired randomised-tie columns of the unpatched script (ties|minus_minilm|*,
ties|hybrid_minus|*) are outside the approved scope and are left out.

Usage, from the project root:
  python claude_review/formal_verification/compare_formal.py <directory with my outputs> verification/final_results/test
"""
import csv, hashlib, json, sys
from collections import Counter
from pathlib import Path

OUT_OF_SCOPE = ("ties/ties|minus_minilm|", "ties/ties|hybrid_minus|")
INTERVAL = ("low_filing", "high_filing", "se_filing", "low_company", "high_company", "se_company")
DIFFERENCE = ("difference", "difference_se_filing", "difference_low_filing", "difference_high_filing",
              "difference_se_company", "difference_low_company", "difference_high_company")


def leaves(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from leaves(v, path + (str(k),))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from leaves(v, path + (f"[{i}]",))
    else:
        yield path, node


def same(a, b):
    """-> (equal?, kind, absolute difference)"""
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b, "other", 0.0
    if isinstance(a, int) and isinstance(b, int):
        return a == b, "integer", 0.0
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return f"{a:.2f}" == f"{b:.2f}", "continuous", abs(a - b)
    return a == b, "text", 0.0


def number(x):
    for cast in (int, float):
        try:
            return cast(x)
        except ValueError:
            pass
    return x


def main(mine_dir, formal_dir):
    mine_dir, formal_dir = Path(mine_dir), Path(formal_dir)
    problems = []
    mine = dict(leaves(json.loads((mine_dir / "results.json").read_text(encoding="utf-8"))))
    formal = dict(leaves(json.loads((formal_dir / "results.json").read_text(encoding="utf-8"))))
    left_out = [p for p in mine if "/".join(p).startswith(OUT_OF_SCOPE)]
    for p in left_out:
        del mine[p]
    kinds, worst, groups = Counter(), (0.0, ""), Counter()
    for p in sorted(set(mine) & set(formal)):
        ok, kind, d = same(mine[p], formal[p])
        kinds[kind] += 1
        if d > worst[0]:
            worst = (d, "/".join(p))
        if not ok:
            problems.append(("results.json " + "/".join(p), mine[p], formal[p]))
        if p[0] == "budget_intervals":
            groups["B90 integer endpoints and points (budget_intervals)"] += 1
        elif p[0] in ("transfer", "shared") and p[-1] in INTERVAL:
            groups[f"{p[0]}: filing- and company-level intervals and SE"] += 1
        elif p[0] == "transfer" and p[-1] in DIFFERENCE:
            groups["transfer: evaluation minus development (difference, SE, interval; two levels)"] += 1
        elif p[0] == "audit" and p[1] == "ids":
            groups["audit: case IDs in order"] += 1
    only_mine, only_formal = sorted(set(mine) - set(formal)), sorted(set(formal) - set(mine))
    print("results.json")
    print(f"  my leaves {len(mine)} (after leaving out {len(left_out)} out-of-scope leaves), formal leaves {len(formal)}, shared {len(set(mine) & set(formal))}")
    print(f"  shared leaves by kind: {dict(kinds)}; largest absolute difference among continuous leaves {worst[0]:.2e} ({worst[1]})")
    for g, n in groups.items():
        print(f"  {g}: {n} leaves")
    print(f"  only in mine: {len(only_mine)}; only in the formal file: {len(only_formal)} {dict(Counter(p[0] for p in only_formal))}")

    for name, key in (("transfer.csv", ("method", "unit", "target")), ("shared_budgets.csv", ("kind", "first", "second", "unit", "budget"))):
        a = list(csv.DictReader((mine_dir / name).open(newline="", encoding="utf-8")))
        b = list(csv.DictReader((formal_dir / name).open(newline="", encoding="utf-8")))
        ka, kb = {tuple(r[k] for k in key): r for r in a}, {tuple(r[k] for k in key): r for r in b}
        if set(ka) != set(kb) or len(ka) != len(a) or len(kb) != len(b):
            problems.append((name + " row keys", len(ka), len(kb)))
        common = [c for c in a[0] if c in b[0]]
        kinds, worst = Counter(), 0.0
        for k in set(ka) & set(kb):
            for c in common:
                ok, kind, d = same(number(ka[k][c]), number(kb[k][c]))
                kinds[kind] += 1
                worst = max(worst, d)
                if not ok:
                    problems.append((f"{name} {' '.join(k)} {c}", ka[k][c], kb[k][c]))
        print(f"{name}\n  rows {len(a)} / {len(b)}, matched by {key}; cells compared {dict(kinds)}; largest absolute difference {worst:.2e}")
        print(f"  same row order: {list(ka) == list(kb)} (mine starts with {' '.join(next(iter(ka)))!r}, the formal file with {' '.join(next(iter(kb)))!r})")
        print(f"  columns only in the formal file: {[c for c in b[0] if c not in a[0]]}; only in mine: {[c for c in a[0] if c not in b[0]]}")

    a, b = (mine_dir / "audit_sample.csv").read_bytes(), (formal_dir / "audit_sample.csv").read_bytes()
    ra, rb = list(csv.DictReader(a.decode("utf-8").splitlines())), list(csv.DictReader(b.decode("utf-8").splitlines()))
    ids_a, ids_b = [r["id"] for r in ra], [r["id"] for r in rb]
    if ids_a != ids_b:
        problems.append(("audit_sample.csv id sequence", ids_a, ids_b))
    if ra != rb:
        problems.append(("audit_sample.csv rows", len(ra), len(rb)))
    print(f"audit_sample.csv\n  cases {len(ids_a)} / {len(ids_b)}; same IDs in the same order: {ids_a == ids_b}; all 7 columns equal: {ra == rb}; byte-identical: {a == b} "
          f"(sha256 {hashlib.sha256(a).hexdigest()[:16]} / {hashlib.sha256(b).hexdigest()[:16]})")
    print(f"  strata {dict(Counter(r['stratum'][0] for r in rb))}; distinct filings {len({r['filing'] for r in rb})}; distinct companies {len({r['filing'].split('/')[0] for r in rb})}")

    print(f"\nDISAGREEMENTS: {len(problems)}")
    for label, x, y in problems[:60]:
        print(f"  {label}: mine {x!r}, formal {y!r}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
