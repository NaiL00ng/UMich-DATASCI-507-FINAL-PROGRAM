"""Check the numbers and the reference list of the report against the formal test results (reviewer check).

Each entry gives the text as printed in the report, the value recomputed from
verification/final_results/test/{results.json, expected_item_curves.csv}, the frozen ranking archives and the audit
worksheet, and the number of decimals shown in the report. Checks for sentences that a version does not contain are
skipped. The reference list is checked for structure: every citation has an entry, every entry is cited, and the
entries are in order of first citation. Nothing is rescored; test.json is not opened.
Usage, from the project root:
  python claude_review/submission_check/report_numbers_check.py [path to the .tex, default final_program.tex]
"""
import csv, gzip, json, re, sys
from pathlib import Path

ROOT = Path(".")
T = json.loads((ROOT / "verification/final_results/test/results.json").read_text())
S = json.loads((ROOT / "verification/freeze_settings.json").read_text())
EXP = {int(r["item_budget_pct"]): r for r in csv.DictReader((ROOT / "verification/final_results/test/expected_item_curves.csv").open())}
TEX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "final_program.tex"
tex = TEX.read_text(encoding="utf-8")
checks, bad = [], []


def chk(label, printed, value, decimals=None):
    """printed: the number as it appears in the report (string); value: recomputed value."""
    p = printed.replace(",", "").replace("+", "").replace("−", "-")
    if decimals is None:
        ok = int(p) == int(value) and float(value) == int(value)
        shown = str(int(value)) if float(value) == int(value) else repr(value)
    else:
        shown = f"{value:.{decimals}f}"
        ok = f"{float(p):.{decimals}f}" == shown or (float(shown) == 0 and float(p) == 0)
    in_tex = printed.replace("−", "-") in tex.replace("$", "").replace("\\%", "%").replace("{,}", ",")
    checks.append((label, printed, shown, ok, in_tex))
    if not ok or not in_tex:
        bad.append((label, printed, shown, "value differs" if not ok else "string not found in the tex"))


A = T["archives"]
sh, tr, tg, bi = T["shared"], T["transfer"], T["targets"], T["budget_intervals"]
# data description
chk("test questions", "1,147", A["evaluation"]["questions"])
chk("test pages", "380", A["evaluation"]["pages"])
chk("test annual reports", "278", A["evaluation"]["filings"])
chk("test companies", "100", A["evaluation"]["companies"])
chk("development questions", "883", A["dev"]["questions"])
# shared annual reports and companies, and the union, recomputed from the two archives
def read(p):
    return [json.loads(l) for l in gzip.open(p, "rt")]
dev, test = read(ROOT / "verification/final_runs/dev/rankings.jsonl.gz"), read(ROOT / "verification/final_runs/test/rankings.jsonl.gz")
fd, ft = {r["filing"] for r in dev}, {r["filing"] for r in test}
cd_, ct_ = {f.split("/")[0] for f in fd}, {f.split("/")[0] for f in ft}
chk("annual reports shared by development and test", "93", len(fd & ft))
chk("annual reports in the union of the two splits", "409", len(fd | ft))
chk("companies shared by development and test", "78", len(cd_ & ct_))
chk("pages shared by development and test (must be 0)", "0", len({r["page"] for r in dev} & {r["page"] for r in test}))

# abstract, Table I and conclusion: budgets needed
names = {"TF-IDF": "tfidf", "Frozen MiniLM": "minilm", "Hybrid": "hybrid", "Archived retriever": "reference", "Page centroid": "centroid"}
table1 = {"TF-IDF": (35, 62, 84, 72), "Frozen MiniLM": (38, 58, 73, 65), "Hybrid": (34, 55, 73, 62), "Archived retriever": (16, 34, 56, 41), "Page centroid": (65, 77, 86, 85)}
for label, row in table1.items():
    n = names[label]
    for t, printed in zip((80, 90, 95), row[:3]):
        chk(f"Table I {label} item budget for {t}%", str(printed), tg[f"{n}|item|{t}"]["budget"])
    chk(f"Table I {label} token budget for 90%", str(row[3]), tg[f"{n}|token|90"]["budget"])
for t, printed in zip(("80", "90", "95"), (90, 96, 100)):
    chk(f"Table I uniform random {t}%", str(printed), T["uniform"][t])
g = bi["minilm_minus_tfidf|item|filing"]
chk("budget difference, items: point", "-4", g["point"]); chk("budget difference, items: low", "-10", g["low"]); chk("budget difference, items: high", "+4", g["high"])
g = bi["minilm_minus_tfidf|token|filing"]
chk("budget difference, tokens: point", "-7", g["point"]); chk("budget difference, tokens: low", "-12", g["low"]); chk("budget difference, tokens: high", "+2", g["high"])

# fixed budgets
for b, cov_t, cov_m, d, lo, hi in ((25, "75.0", "72.0", "+3.0", "+0.3", "+5.6"), (50, None, None, "-0.3", "-2.5", "+2.0"), (75, "93.5", "95.5", "-1.9", "-3.7", "-0.2")):
    if cov_t:
        chk(f"TF-IDF coverage at {b}%", cov_t, sh[f"single|tfidf|item|{b}"]["value"], 1)
        chk(f"MiniLM coverage at {b}%", cov_m, sh[f"single|minilm|item|{b}"]["value"], 1)
    p = sh[f"paired|tfidf|minilm|item|{b}"]
    chk(f"TF-IDF minus MiniLM at {b}%: difference", d, p["value"], 1)
    chk(f"TF-IDF minus MiniLM at {b}%: low", lo, p["low_filing"], 1)
    chk(f"TF-IDF minus MiniLM at {b}%: high", hi, p["high_filing"], 1)
co = [sh[f"paired|tfidf|minilm|item|{b}"] for b in (25, 50, 75)]
company_claim = co[0]["low_company"] > 0 and co[1]["low_company"] < 0 < co[1]["high_company"] and co[2]["high_company"] < 0
checks.append(("company-level: 25% above 0, 50% spans 0, 75% below 0", "(sentence)", str(company_claim), company_claim, True))
if not company_claim:
    bad.append(("company-level direction sentence", "", "", "false"))
chk("hybrid coverage at 75%", "95.7", sh["single|hybrid|item|75"]["value"], 1)
chk("TF-IDF random-tie expected coverage at 75%", "94.5", float(EXP[75]["tfidf_random_tie_coverage_pct"]), 1)
chk("random-tie budget for 90%", "59", T["ties"]["item|random order, exact expectation"][1])
chk("ties: marked items first, budget for 90%", "48", T["ties"]["item|gold first inside ties"][1])
chk("ties: marked items last, budget for 90%", "68", T["ties"]["item|gold last inside ties"][1])

# Table II and the transfer paragraph
table2 = {"tfidf": ("50", "86.9", "-3.2", "-6.6", "+0.1", "-7.3", "+0.8"), "minilm": ("56", "89.1", "-1.0", "-4.4", "+2.3", "-4.6", "+2.5"),
          "hybrid": ("48", "87.1", "-3.2", "-6.6", "+0.3", "-7.2", "+0.9"), "reference": ("28", "88.6", "-1.7", "-5.0", "+1.6", "-5.0", "+1.7"),
          "centroid": ("77", "90.1", "-0.2", "-3.6", "+3.2", "-4.2", "+3.8")}
for n, (b, cov, d, lf, hf, lc, hc) in table2.items():
    r = tr[f"{n}|item|90"]
    chk(f"Table II {n} budget", b, r["development_budget"])
    chk(f"Table II {n} test coverage", cov, r["coverage"], 1)
    chk(f"Table II {n} test minus development", d, r["difference"], 1)
    chk(f"Table II {n} annual-report low", lf, r["difference_low_filing"], 1); chk(f"Table II {n} annual-report high", hf, r["difference_high_filing"], 1)
    chk(f"Table II {n} company low", lc, r["difference_low_company"], 1); chk(f"Table II {n} company high", hc, r["difference_high_company"], 1)
chk("TF-IDF development coverage at 50%", "90.1", tr["tfidf|item|90"]["development_coverage"], 1)
chk("TF-IDF mean share of page tokens kept at 50% of items", "55.4", T["kept_tokens"]["tfidf|item"]["mean_share"], 1)

# evidence-count groups and misses
eg_t, eg_m = T["evidence_groups"]["tfidf|50"], T["evidence_groups"]["minilm|50"]
for grp, (a, b, pct) in {"1": ("559", "568", "98.4"), "2": ("370", "454", "81.5"), "3+": ("68", "125", "54.4")}.items():
    chk(f"TF-IDF group {grp} complete", a, eg_t["cells"][grp][0]); chk(f"group {grp} size", b, eg_t["cells"][grp][1])
    chk(f"TF-IDF group {grp} coverage", pct, 100 * eg_t["cells"][grp][0] / eg_t["cells"][grp][1], 1)
for grp, a in {"1": "556", "2": "375", "3+": "69"}.items():
    chk(f"MiniLM group {grp} complete", a, eg_m["cells"][grp][0])
chk("annual reports contributing 3+ questions", "78", eg_t["filings"]["3+"])
chk("abstract: about 98% (TF-IDF single-item)", "98", 100 * eg_t["cells"]["1"][0] / 568, 0)
chk("abstract: about 98% (MiniLM single-item)", "98", 100 * eg_m["cells"]["1"][0] / 568, 0)
chk("abstract: 54 (TF-IDF 3+)", "54", 100 * eg_t["cells"]["3+"][0] / 125, 0)
chk("abstract: 55 (MiniLM 3+)", "55", 100 * eg_m["cells"]["3+"][0] / 125, 0)
m = T["misses"]["tfidf"]
chk("incomplete TF-IDF questions at 50%", "150", m["questions_incomplete"]); chk("of which exactly one item outside", "115", m["exactly_one_left_out"])
chk("omitted marked items", "198", m["gold_items_left_out"]); chk("of which table rows", "132", m["table_rows"]); chk("of which TF-IDF score zero", "134", m["tfidf_score_zero"])
chk("questions where at least one method missed at 50%", "211", sum(T["audit"]["frame"].values()))
chk("audit sample size", "20", sum(T["audit"]["sample"].values()))

# ---- sentences that only some versions contain ----
plain = re.sub(r"\s+", " ", tex.replace("$", "").replace("\\%", "%"))
skipped = []


def optional(marker_text, name):
    present = marker_text in plain
    if not present:
        skipped.append(name)
    return present


if optional("Token budgets gave the same pattern", "token-budget sensitivity sentence"):
    for b, d, lo, hi in ((25, "+3.4", "+0.7", "+6.2"), (50, "+0.7", "-1.7", "+3.1"), (75, "-2.1", "-3.9", "-0.3")):
        p = sh[f"paired|tfidf|minilm|token|{b}"]
        chk(f"token budget {b}%: TF-IDF minus MiniLM", d, p["value"], 1)
        chk(f"token budget {b}%: low", lo, p["low_filing"], 1); chk(f"token budget {b}%: high", hi, p["high_filing"], 1)
if optional("development mix", "development-mix sentence"):
    chk("TF-IDF test coverage at 50% with the development mix", "86.1", eg_t["with_development_mix"], 1)
in_abstract = optional("Neither ranking was better throughout", "abstract: fixed-budget comparison")
in_conclusion = optional("TF-IDF led by 3.0", "conclusion: fixed-budget comparison")
if in_abstract or in_conclusion:
    p25, p75 = sh["paired|tfidf|minilm|item|25"], sh["paired|tfidf|minilm|item|75"]
    chk("TF-IDF lead at 25%", "3.0", p25["value"], 1)
    chk("MiniLM lead at 75%", "1.9", -p75["value"], 1)
    if "(0.2 to 3.7)" in plain:
        chk("TF-IDF lead at 25%: low", "0.3", p25["low_filing"], 1); chk("TF-IDF lead at 25%: high", "5.6", p25["high_filing"], 1)
        chk("MiniLM lead at 75%: low", "0.2", -p75["high_filing"], 1); chk("MiniLM lead at 75%: high", "3.7", -p75["low_filing"], 1)
if optional("Within groups, 90% coverage", "per-group budgets sentence"):
    need = {}
    for r in test:
        n, gold = len(r["keys"]), set(r["gold"])
        g = min(len(gold), 3)
        for m in ("tfidf", "minilm"):
            last = max(rank for rank, item in enumerate(r["order"][m], 1) if item in gold)
            need.setdefault((m, g), []).append(-(-100 * last // n))
    def group_budget(m, g):
        values = sorted(need[m, g])
        return values[-(-90 * len(values) // 100) - 1]
    chk("single-item questions: TF-IDF budget for 90%", "21", group_budget("tfidf", 1))
    chk("single-item questions: MiniLM budget for 90%", "17", group_budget("minilm", 1))
    chk("3+ item questions: TF-IDF budget for 90%", "100", group_budget("tfidf", 3))
    chk("3+ item questions: MiniLM budget for 90%", "86", group_budget("minilm", 3))

# manual audit: counts from the worksheet
sheet = (ROOT / "audit/CASE_REVIEW.md").read_text(encoding="utf-8")
table = sheet[sheet.index("## Primary findings"):sheet.index("## Contents")]
primary = [int(line.rstrip("|").split("|")[-1]) for line in table.splitlines() if line.startswith("| ") and line.rstrip("| ").split("|")[-1].strip().isdigit()]
if optional("alternative information supplied the", "audit: primary findings sentence") and len(primary) == 4:
    for label, printed, value in zip(("alternative information", "missing input", "annotation problems", "indeterminate as worded"), ("5", "7", "5", "3"), primary):
        chk(f"audit primary finding: {label}", printed, value)
    checks.append(("audit primary findings sum to 20", "20", str(sum(primary)), sum(primary) == 20, True))
verdicts = {"usable": 0, "not": 0}
per_method = {"TF-IDF": 0, "MiniLM": 0}
for body in re.split(r"\n## \d\d · [A-D] · ", sheet)[1:]:
    record = re.search(r"\*\*Manual audit notes\*\*\s*\n(.*?)\n\s*<details>", body, flags=re.S).group(1)
    for method in per_method:
        line = re.search(r"- \*\*" + method + r"\*\*[ \t]+(.*)", record).group(1)
        if "**Automatic score**" in line:
            per_method[method] += 1
            verdict = line.split("**Manual audit**")[1].strip().lstrip("*").strip()
            verdicts["usable" if verdict.startswith("Sufficient") else "not"] += 1
if "16 of the 30" in plain or "16 of 30" in plain or optional("16 of the 30", "audit: per-excerpt count"):
    chk("audit: incomplete excerpts", "30", verdicts["usable"] + verdicts["not"])
    chk("audit: incomplete excerpts that still supported the calculation", "16", verdicts["usable"])
    if "14 lacked" in plain:
        chk("audit: incomplete excerpts lacking a required number", "14", verdicts["not"])
    if "15 per method" in plain:
        chk("audit: incomplete excerpts with TF-IDF", "15", per_method["TF-IDF"]); chk("audit: incomplete excerpts with MiniLM", "15", per_method["MiniLM"])
if optional("1,777", "1,777 shared values"):
    chk("fields compared between the two implementations", "1,777", json.loads((ROOT / "verification/final_results/test_manifest.json").read_text())["comparison"]["checked_leaves"])

# reference list: structure
body_text, _, bib_text = tex.partition("\\begin{thebibliography}")
cited = []
for group in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]*)\}", body_text + "".join(re.findall(r"\\bibitem\{[^}]*\}(.*?)(?=\\bibitem|\\end\{thebibliography\})", bib_text, flags=re.S))):
    for key in group.split(","):
        if key.strip() not in cited:
            cited.append(key.strip())
first_cited = []
for group in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]*)\}", body_text):
    for key in group.split(","):
        if key.strip() not in first_cited:
            first_cited.append(key.strip())
entries = re.findall(r"\\bibitem\{([^}]*)\}", bib_text)
declared = int(re.match(r"\{(\d+)\}", bib_text).group(1))
structure = [("every cited key has an entry", not [k for k in cited if k not in entries]),
             ("every entry is cited in the text", not [k for k in entries if k not in first_cited]),
             ("entries are in order of first citation", entries == first_cited),
             (f"thebibliography argument has the width of the last label ({declared} for {len(entries)} entries)", len(str(declared)) == len(str(len(entries))))]
for label, ok in structure:
    checks.append((f"references: {label}"[:57], "", str(ok), ok, True))
    if not ok:
        bad.append((f"references: {label}", "", f"entries {entries}", f"first cited {first_cited}"))

print(f"{'check':<58}{'report':>10}{'recomputed':>12}  ok  in tex")
for label, printed, shown, ok, in_tex in checks:
    print(f"{label:<58}{printed:>10}{shown:>12}  {'yes' if ok else 'NO ':<3} {'yes' if in_tex else 'NO'}")
print(f"\n{TEX}: checks: {len(checks)}; problems: {len(bad)}; sentences not present in this version: {skipped if skipped else 'none'}")
for b in bad:
    print("  ", b)
