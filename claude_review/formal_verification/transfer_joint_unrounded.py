"""Unrounded endpoints for "evaluation minus development" at the development B90 budgets (2026-12-08, post hoc).

The frozen column (verification/final_results/test/transfer.csv) combines two separate bootstraps as if the splits were
independent: SE = sqrt(SE_dev^2 + SE_eval^2), interval = difference +/- 1.96 SE. Development and test share 93 filings
and 78 companies, so this script resamples the clusters of both splits together (a shared cluster gets the same weight
in both splits; PCG64 seed 508, 100,000 draws, batches of 512) and prints, without rounding:
  the frozen upper endpoint; the joint percentile interval; difference + 1.96 x joint SE; a cluster-level linearisation
  (no random numbers); the upper endpoint for ten other seeds; and the share of draws with a difference >= 0.
NOT part of the frozen analysis. Reads only the two frozen ranking archives, the settings and the formal results.
Usage, from the project root (about two minutes): python claude_review/formal_verification/transfer_joint_unrounded.py
"""
import json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "final_analysis"))
import final_analysis as fa

S = json.loads(Path("verification/freeze_settings.json").read_text())
dev, _, _ = fa.load("verification/final_runs/dev/rankings.jsonl.gz", S["hybrid"]["descending_scores"])
test, _, _ = fa.load("verification/final_runs/test/rankings.jsonl.gz", S["hybrid"]["descending_scores"])
T = json.loads(Path("verification/final_results/test/results.json").read_text())
targets = [str(t) for t in S["coverage_targets_pct"]]


def dev_budget(n, u, t):
    b = S["development_budgets_pct"][n][u]
    return b[t] if isinstance(b, dict) else b[targets.index(t)]


keys = [(n, u, "90") for n in fa.METHOD_ORDER for u in fa.UNITS]
for level in ("filing", "company"):
    lt, ld = [q[level] for q in test], [q[level] for q in dev]
    names = sorted(set(lt) | set(ld))
    pos = {c: i for i, c in enumerate(names)}
    k = len(names)
    it, idd = np.array([pos[c] for c in lt]), np.array([pos[c] for c in ld])
    St, Sd = np.zeros((k, len(keys))), np.zeros((k, len(keys)))
    for j, (n, u, t) in enumerate(keys):
        b = dev_budget(n, u, t)
        np.add.at(St[:, j], it, (fa.minima(test, n, u) <= b).astype(float))
        np.add.at(Sd[:, j], idd, (fa.minima(dev, n, u) <= b).astype(float))
    Nt, Nd = np.bincount(it, minlength=k).astype(float), np.bincount(idd, minlength=k).astype(float)

    def run(seed):
        rng, p = np.random.Generator(np.random.PCG64(seed)), np.full(k, 1 / k)
        ct, cd = [], []
        for s in range(0, S["bootstrap"]["draws"], 512):
            w = rng.multinomial(k, p, size=min(512, S["bootstrap"]["draws"] - s)).astype(float)
            ct.append((w @ St) / (w @ Nt)[:, None]); cd.append((w @ Sd) / (w @ Nd)[:, None])
        return 100 * np.concatenate(ct) - 100 * np.concatenate(cd)

    main = run(S["bootstrap"]["seed"])
    others = [run(s) for s in range(2000, 2010)]
    Rt, Rd = St.sum(0) / Nt.sum(), Sd.sum(0) / Nd.sum()
    et, ed = 100 * (St - Rt * Nt[:, None]) / Nt.sum(), 100 * (Sd - Rd * Nd[:, None]) / Nd.sum()
    lin = np.sqrt(k / (k - 1) * ((et - ed) ** 2).sum(0))
    print(f"== clusters = {level}: {k} clusters in the union of the two splits")
    for j, (n, u, t) in enumerate(keys):
        f = T["transfer"][f"{n}|{u}|{t}"]
        d = f["difference"]
        lo, hi = np.percentile(main[:, j], [2.5, 97.5])
        se = main[:, j].std(ddof=1)
        his = [float(np.percentile(o[:, j], 97.5)) for o in others]
        print(f"{n} {u} at {dev_budget(n, u, t)}%: difference {d!r}")
        print(f"    frozen (zero covariance): SE {f['difference_se_' + level]!r}, interval [{f['difference_low_' + level]!r}, {f['difference_high_' + level]!r}]")
        print(f"    joint, seed 508: percentile [{float(lo)!r}, {float(hi)!r}], SE {float(se)!r}, difference + 1.96 SE = {float(d + fa.Z * se)!r}")
        print(f"    linearised: SE {float(lin[j])!r}, difference + 1.96 SE = {float(d + fa.Z * lin[j])!r}")
        print(f"    joint upper endpoint, seeds 2000-2009: {min(his)!r} .. {max(his)!r}; share of seed-508 draws with difference >= 0: {float(np.mean(main[:, j] >= 0))!r}")
