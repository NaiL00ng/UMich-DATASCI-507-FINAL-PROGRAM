"""Reviewer checks beyond the 1,777 shared fields of the formal test results (2026-12-08).

Part 1 recomputes the 317 fields that exist only in the formal results.json: archive metadata, all-question
denominators, filings per evidence-count group, the tied-score count and the uniform baseline at the development budgets.
Part 2 recounts curves.csv (1,010 rows) and expected_item_curves.csv (101 rows) from the frozen test archive.
Part 3 checks the internal consistency of the test archive itself (shapes, permutations, gold indices, page-level
invariants). It cannot show that the scores are right: that would need the test file, which this review does not open.

Reads only the two frozen ranking archives, their run.json, the frozen settings and the formal result files;
test.json is not opened. Usage, from the project root (a few seconds):
  python claude_review/formal_verification/extra_checks.py .
"""
import csv, gzip, hashlib, json, re, sys
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "final_analysis"))
import final_analysis as fa

ROOT = Path(sys.argv[1])
FORMAL = ROOT / "verification/final_results/test"
settings = json.loads((ROOT / "verification/freeze_settings.json").read_text())
hyb = settings["hybrid"]["descending_scores"]
dev, dev_sha, _ = fa.load(ROOT / "verification/final_runs/dev/rankings.jsonl.gz", hyb)
test, test_sha, _ = fa.load(ROOT / "verification/final_runs/test/rankings.jsonl.gz", hyb)
T = json.loads((FORMAL / "results.json").read_text())
problems = []

def check(label, mine, theirs, tol=0.005):
    ok = (abs(mine - theirs) < tol) if isinstance(mine, float) or isinstance(theirs, float) else (mine == theirs)
    if not ok:
        problems.append((label, mine, theirs))
    return ok

print("PART 1. Fields present only in the formal results")
# 1a archive metadata
n_ok = 0
for split, rows, sha in (("dev", dev, dev_sha), ("evaluation", test, test_sha)):
    a = T["archives"][split]
    run = ROOT / f"verification/final_runs/{'dev' if split == 'dev' else 'test'}/run.json"
    mine = dict(sha256=sha, run_sha256=hashlib.sha256(run.read_bytes()).hexdigest(), questions=len(rows), all_questions=len(rows),
                companies=len({q["company"] for q in rows}), filings=len({q["filing"] for q in rows}), pages=len({q["page"] for q in rows}),
                methods=sorted(rows[0]["order"]))
    for k, v in mine.items():
        n_ok += check(f"archives/{split}/{k}", v, a[k])
    runj = json.loads(run.read_text())
    print(f"  {split}: {mine['questions']} questions, {mine['pages']} pages, {mine['filings']} filings, {mine['companies']} companies; "
          f"run.json split={runj.get('split')} excluded={runj.get('excluded')} | formal: split={a['split']} excluded={a['excluded']} reference={a['reference']}")
    n_ok += check(f"archives/{split}/reference/questions", sum("reference" in q["order"] for q in rows), a["reference"]["questions"])
    n_ok += check(f"archives/{split}/reference/available", all("reference" in q["order"] for q in rows), a["reference"]["available"])
    n_ok += check(f"archives/{split}/split", runj.get("split"), a["split"])
print(f"  archive fields agreeing: {n_ok}")

# 1b all-question denominators: nothing was excluded, so they must repeat the main fields
n_ok = 0
for key, t in T["targets"].items():
    n_ok += check(f"targets/{key}/all_questions", len(test), t["all_questions"])
    n_ok += check(f"targets/{key}/need_all_questions", t["need"], t["need_all_questions"])
    n_ok += check(f"targets/{key}/budget_all_questions", t["budget"], t["budget_all_questions"])
for key, t in T["transfer"].items():
    n_ok += check(f"transfer/{key}/all_questions", len(test), t["all_questions"])
    n_ok += check(f"transfer/{key}/coverage_all_questions", float(t["coverage"]), float(t["coverage_all_questions"]), 1e-9)
for key, t in T["shared"].items():
    n_ok += check(f"shared/{key}/all_questions", len(test), t["all_questions"])
    if t["kind"] == "coverage":
        n_ok += check(f"shared/{key}/coverage_all_questions", float(t["value"]), float(t["coverage_all_questions"]), 1e-9)
    else:
        n_ok += check(f"shared/{key}/difference_all_questions", float(t["value"]), float(t["difference_all_questions"]), 1e-9)
print(f"  all-question fields equal to the main fields (no question was excluded): {n_ok}")

# 1c filings per evidence-count group
label = lambda m: "1" if m == 1 else "2" if m == 2 else "3+"
filings = {g: len({q["filing"] for q in test if label(q["m"]) == g}) for g in ("1", "2", "3+")}
n_ok = sum(check(f"evidence_groups/{key}/filings/{g}", filings[g], t["filings"][g]) for key, t in T["evidence_groups"].items() for g in filings)
print(f"  filings contributing to each evidence-count group {filings}: {n_ok} fields agree")

# 1d left-out gold items whose TF-IDF score is shared with another item of the page (50% of items)
b = settings["audit"]["item_budget_pct"]
for name in ("tfidf", "minilm", "hybrid"):
    tied = zero = left = 0
    for q in test:
        kept = set(q["order"][name][: q["n"] * b // 100])
        s = q["tfidf_scores"]
        for g in q["gold"]:
            if g not in kept:
                left += 1
                zero += int(s[g] == 0)
                tied += int((s == s[g]).sum() > 1)
    check(f"misses/{name}/tfidf_score_tied_with_another_item", tied, T["misses"][name]["tfidf_score_tied_with_another_item"])
    print(f"  {name}: left-out gold items {left}; TF-IDF score 0 for {zero}; tied with another item for {tied} (formal {T['misses'][name]['tfidf_score_tied_with_another_item']})")

# 1e uniform-random baseline at the development budgets, exact rationals
ue_test, ue_dev = fa.uniform_expected(test), fa.uniform_expected(dev)
uniform_item = settings["development_budgets_pct"]["uniform_expected"]["item"]
uniform_item = uniform_item if isinstance(uniform_item, dict) else dict(zip(map(str, settings["coverage_targets_pct"]), uniform_item))
for target, bud in uniform_item.items():
    u = T["uniform_transfer"][str(target)]
    cov, dcov = float(100 * ue_test[bud] / len(test)), float(100 * ue_dev[bud] / len(dev))
    check(f"uniform_transfer/{target}/budget", bud, u["budget"])
    check(f"uniform_transfer/{target}/questions", len(test), u["questions"])
    check(f"uniform_transfer/{target}/expected_complete", float(ue_test[bud]), float(u["expected_complete"]))
    check(f"uniform_transfer/{target}/expected_coverage", cov, float(u["expected_coverage"]))
    check(f"uniform_transfer/{target}/development_expected_coverage", dcov, float(u["development_expected_coverage"]))
    check(f"uniform_transfer/{target}/difference", cov - dcov, float(u["difference"]))
    print(f"  uniform at {bud}% of items: test expected {float(ue_test[bud]):.2f}/{len(test)} = {cov:.2f}%, development {dcov:.2f}%, difference {cov - dcov:+.2f} | formal {u['expected_coverage']:.2f}, {u['development_expected_coverage']:.2f}, {u['difference']:+.2f}")

print("\nPART 2. The two curve files")
rows = list(csv.DictReader((FORMAL / "curves.csv").open(newline="", encoding="utf-8")))
n_cells = n_int = 0
for r in rows:
    mn = fa.minima(test, r["method"], r["unit"])
    complete = int((mn <= int(r["budget"])).sum())
    n_cells += check(f"curves/{r['method']}/{r['unit']}/{r['budget']}/complete", complete, int(r["complete"]))
    n_cells += check(f"curves/{r['method']}/{r['unit']}/{r['budget']}/coverage", 100 * complete / len(test), float(r["coverage"]))
    n_cells += check(f"curves/{r['method']}/{r['unit']}/{r['budget']}/questions", len(test), int(r["questions"]))
    if r["low_filing"]:
        n_int += 1
with_int = Counter((r["method"], r["unit"]) for r in rows if r["low_filing"])
print(f"  curves.csv: {len(rows)} rows; complete/coverage/questions recounted from my per-question minimum budgets: {n_cells} cells agree; rows carrying intervals: {n_int} {dict(with_int) if n_int else ''}")
# interval rows must repeat the shared-budget and transfer intervals already compared
bad = 0
for r in rows:
    if not r["low_filing"]:
        continue
    key = f"single|{r['method']}|{r['unit']}|{r['budget']}"
    src = T["shared"].get(key)
    if src is None:
        cands = [t for t in T["transfer"].values() if t["method"] == r["method"] and t["unit"] == r["unit"] and str(t["development_budget"]) == r["budget"]]
        src = cands[0] if cands else None
    if src is None:
        bad += 1; problems.append((f"curves interval without a source: {r['method']} {r['unit']} {r['budget']}", None, None)); continue
    for f in ("low_filing", "high_filing", "se_filing", "low_company", "high_company", "se_company"):
        if abs(float(r[f]) - float(src[f])) > 1e-9:
            bad += 1; problems.append((f"curves/{key}/{f}", float(src[f]), float(r[f])))
print(f"  interval cells in curves.csv that differ from the already-compared tables: {bad}")

ties = fa.tie_sensitivity(test)
rows = list(csv.DictReader((FORMAL / "expected_item_curves.csv").open(newline="", encoding="utf-8")))
worst_u = worst_t = 0.0
for r in rows:
    bb = int(r["item_budget_pct"])
    u, t = float(100 * ue_test[bb] / len(test)), float(100 * ties["expected"][bb] / len(test))
    worst_u, worst_t = max(worst_u, abs(u - float(r["uniform_coverage_pct"]))), max(worst_t, abs(t - float(r["tfidf_random_tie_coverage_pct"])))
    check(f"expected_item_curves/{bb}/uniform", u, float(r["uniform_coverage_pct"]), 1e-9)
    check(f"expected_item_curves/{bb}/tfidf_random_tie", t, float(r["tfidf_random_tie_coverage_pct"]), 1e-9)
print(f"  expected_item_curves.csv: {len(rows)} rows; largest difference from my exact rationals: uniform {worst_u:.1e}, TF-IDF random ties {worst_t:.1e}")

print("\nPART 3. Internal consistency of the frozen test archive (no raw data involved)")
raw = [json.loads(line) for line in gzip.decompress((ROOT / "verification/final_runs/test/rankings.jsonl.gz").read_bytes()).decode("utf-8").splitlines()]
bad = Counter()
pages = {}
key_pattern = re.compile(r"^(text|table)_\d+$")
for r in raw:
    n = len(r["keys"])
    bad["id not unique"] += 0
    if len(r["tokens"]) != n or any(len(v) != n for v in r["scores"].values()) or any(len(v) != n for v in r["order"].values()):
        bad["lengths differ"] += 1
    if any(sorted(o) != list(range(n)) for o in r["order"].values()):
        bad["order is not a permutation"] += 1
    if not r["gold"] or len(set(r["gold"])) != len(r["gold"]) or min(r["gold"]) < 0 or max(r["gold"]) >= n:
        bad["gold indices invalid"] += 1
    if len(set(r["keys"])) != n or not all(key_pattern.match(k) for k in r["keys"]):
        bad["keys malformed or repeated"] += 1
    if min(r["tokens"]) < 1 or any(int(t) != t for t in r["tokens"]):
        bad["token count below 1 or not an integer"] += 1
    if not r["id"].startswith(r["page"]) or not r["page"].startswith(r["filing"] + "/"):
        bad["id / page / filing do not nest"] += 1
    if not (0 <= min(r["scores"]["tfidf"]) and max(r["scores"]["tfidf"]) <= 1 + 1e-9):
        bad["TF-IDF score outside [0, 1]"] += 1
    if not (-1 - 1e-6 <= min(r["scores"]["minilm"]) and max(r["scores"]["minilm"]) <= 1 + 1e-6):
        bad["MiniLM score outside [-1, 1]"] += 1
    if any(round(x, 12) != x for x in r["scores"]["tfidf"]):
        bad["TF-IDF score not rounded to 12 decimals"] += 1
    first = pages.setdefault(r["page"], r)
    if first is not r:
        if first["keys"] != r["keys"] or first["tokens"] != r["tokens"]:
            bad["questions of one page disagree on items or token counts"] += 1
        if first["scores"]["centroid"] != r["scores"]["centroid"] or first["order"]["centroid"] != r["order"]["centroid"]:
            bad["query-blind centroid differs within a page"] += 1
if len({r["id"] for r in raw}) != len(raw):
    bad["id not unique"] += 1
issues = {k: v for k, v in bad.items() if v}
if issues:
    problems.append(("test archive consistency", issues, None))
multi = sum(1 for r in raw if pages[r["page"]] is not r)
print(f"  {len(raw)} questions on {len(pages)} pages ({multi} questions share a page with an earlier one); {sum(len(r['keys']) for r in pages.values()):,} page items, "
      f"{sum(sum(r['tokens']) for r in pages.values()):,} content tokens; items per page {min(len(r['keys']) for r in pages.values())}..{max(len(r['keys']) for r in pages.values())}")
print(f"  12 kinds of check (lengths, permutations, gold indices, key format, token counts, id nesting, score ranges, rounding, page-level invariants): problems {issues if issues else 0}")


print(f"\nPROBLEMS: {len(problems)}")
for p in problems[:40]:
    print("  ", p)
