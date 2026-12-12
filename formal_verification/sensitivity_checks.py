"""Post-hoc reviewer sensitivity checks on the formal test results (2026-12-08). NOT part of the frozen analysis.

A. "Evaluation minus development" at the development budgets. The frozen column combines two separate bootstraps as if
   the splits were independent: SE = sqrt(SE_dev^2 + SE_eval^2), interval = difference +/- 1.96 SE. The two splits share
   filings and companies, so here the clusters of BOTH splits are resampled together (a shared cluster receives the same
   weight in both splits) and the difference is recomputed in every draw. A cluster-level linearisation of the two ratio
   estimators checks the resampling result without any random numbers.
B. Monte Carlo stability of the frozen scheme: the same computation with other seeds (100,000 draws each) for the
   integer B90 intervals, the MiniLM - TF-IDF gap and a few continuous endpoints.

Reads only the two frozen ranking archives, the frozen settings and the formal results; test.json is not opened.
Usage, from the project root (about two minutes):
  python claude_review/formal_verification/sensitivity_checks.py . [number of other seeds, default 20]
"""
import json, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "final_analysis"))
import final_analysis as fa

ROOT = Path(sys.argv[1])
OTHER = int(sys.argv[2]) if len(sys.argv) > 2 else 20
settings = json.loads((ROOT / "verification/freeze_settings.json").read_text())
hyb = settings["hybrid"]["descending_scores"]
dev, dev_sha, _ = fa.load(ROOT / "verification/final_runs/dev/rankings.jsonl.gz", hyb)
test, test_sha, _ = fa.load(ROOT / "verification/final_runs/test/rankings.jsonl.gz", hyb)
T = json.loads((ROOT / "verification/final_results/test/results.json").read_text())
DRAWS, SEED = settings["bootstrap"]["draws"], settings["bootstrap"]["seed"]
budgets = settings["development_budgets_pct"]
targets = [str(t) for t in settings["coverage_targets_pct"]]
print(f"development archive {dev_sha[:16]} ({len(dev)} questions), test archive {test_sha[:16]} ({len(test)} questions); {DRAWS:,} draws")


def dev_budget(name, unit, target):
    b = budgets[name][unit]
    return b[target] if isinstance(b, dict) else b[targets.index(target)]


keys = [(n, u, t) for n in fa.METHOD_ORDER for u in fa.UNITS for t in targets]


def cluster_sums(level):
    lab_t, lab_d = [q[level] for q in test], [q[level] for q in dev]
    names = sorted(set(lab_t) | set(lab_d))
    pos = {c: i for i, c in enumerate(names)}
    it, idd = np.array([pos[c] for c in lab_t]), np.array([pos[c] for c in lab_d])
    k = len(names)
    St, Sd = np.zeros((k, len(keys))), np.zeros((k, len(keys)))
    for j, (n, u, t) in enumerate(keys):
        b = dev_budget(n, u, t)
        np.add.at(St[:, j], it, (fa.minima(test, n, u) <= b).astype(float))
        np.add.at(Sd[:, j], idd, (fa.minima(dev, n, u) <= b).astype(float))
    Nt, Nd = np.bincount(it, minlength=k).astype(float), np.bincount(idd, minlength=k).astype(float)
    return lab_t, lab_d, k, St, Sd, Nt, Nd


def joint(k, St, Sd, Nt, Nd, seed):
    rng, p = np.random.Generator(np.random.PCG64(seed)), np.full(k, 1 / k)
    ct, cd = [], []
    for start in range(0, DRAWS, 512):
        w = rng.multinomial(k, p, size=min(512, DRAWS - start)).astype(float)
        ct.append((w @ St) / (w @ Nt)[:, None]); cd.append((w @ Sd) / (w @ Nd)[:, None])
    return 100 * np.concatenate(ct), 100 * np.concatenate(cd)


print("\nA. EVALUATION MINUS DEVELOPMENT WITH BOTH SPLITS RESAMPLED TOGETHER (percentage points)")
for level in ("filing", "company"):
    lab_t, lab_d, k, St, Sd, Nt, Nd = cluster_sums(level)
    both = set(lab_t) & set(lab_d)
    print(f"\n  clusters = {level}: {len(set(lab_t))} in test, {len(set(lab_d))} in development, {len(both)} in both, {k} in the union; "
          f"{100 * np.mean([c in both for c in lab_t]):.1f}% of test questions and {100 * np.mean([c in both for c in lab_d]):.1f}% of development questions sit in shared clusters")
    ct, cd = joint(k, St, Sd, Nt, Nd, SEED)
    diff = ct - cd
    # linearisation: influence of each cluster on the two ratio estimators
    Rt, Rd = St.sum(0) / Nt.sum(), Sd.sum(0) / Nd.sum()
    et, ed = 100 * (St - Rt * Nt[:, None]) / Nt.sum(), 100 * (Sd - Rd * Nd[:, None]) / Nd.sum()
    f = k / (k - 1)
    lin_se = np.sqrt(f * ((et - ed) ** 2).sum(0))
    lin_corr = (et * ed).sum(0) / np.sqrt((et ** 2).sum(0) * (ed ** 2).sum(0) + 1e-300)
    print(f"  {'method unit target':<22}{'diff':>6} | frozen: SE [interval]        | joint: SE [percentile interval] [diff +/- 1.96 SE] | corr(test, dev) | joint/frozen SE | linearised SE, corr")
    flips, ratios = [], []
    for j, (n, u, t) in enumerate(keys):
        fr = T["transfer"][f"{n}|{u}|{t}"]
        point, se_f, lo_f, hi_f = fr["difference"], fr[f"difference_se_{level}"], fr[f"difference_low_{level}"], fr[f"difference_high_{level}"]
        se_j = diff[:, j].std(ddof=1)
        lo_j, hi_j = np.percentile(diff[:, j], [2.5, 97.5])
        corr = np.corrcoef(ct[:, j], cd[:, j])[0, 1] if ct[:, j].std() > 0 and cd[:, j].std() > 0 else float("nan")
        if se_f > 0:
            ratios.append(se_j / se_f)
        if (lo_f <= 0 <= hi_f) != (lo_j <= 0 <= hi_j):
            flips.append(j)
        if t == "90":
            print(f"  {n + ' ' + u + ' ' + t:<22}{point:+6.2f} | {se_f:4.2f} [{lo_f:+6.2f}, {hi_f:+6.2f}] {'incl. 0' if lo_f <= 0 <= hi_f else 'EXCL. 0'} | "
                  f"{se_j:4.2f} [{lo_j:+6.2f}, {hi_j:+6.2f}] {'incl. 0' if lo_j <= 0 <= hi_j else 'EXCL. 0'} [{point - fa.Z * se_j:+6.2f}, {point + fa.Z * se_j:+6.2f}] | "
                  f"{corr:+.3f} | {se_j / se_f:.3f} | {lin_se[j]:4.2f}, {lin_corr[j]:+.3f}")
    print(f"  all 30 rows: joint SE / frozen SE from {min(ratios):.3f} to {max(ratios):.3f}, median {np.median(ratios):.3f}; rows whose interval changes side with respect to 0: {len(flips)}")
    watch = sorted(set(flips) | {j for j, (n, u, t) in enumerate(keys) if t == "90" and n in ("tfidf", "hybrid")})
    ends = {j: [] for j in watch}
    for seed in range(2000, 2000 + min(OTHER, 10)):
        a, b = joint(k, St, Sd, Nt, Nd, seed)
        for j in watch:
            ends[j].append(np.percentile(a[:, j] - b[:, j], [2.5, 97.5]))
    for j in watch:
        e = np.array(ends[j])
        print(f"    {' '.join(keys[j]):<18} joint percentile interval over {len(e)} other seeds: low {e[:, 0].min():+.2f}..{e[:, 0].max():+.2f}, high {e[:, 1].min():+.2f}..{e[:, 1].max():+.2f}"
              f"{'   <- side of 0 changes relative to the frozen column' if j in flips else ''}")

print(f"\nB. MONTE CARLO STABILITY OF THE FROZEN SCHEME ({OTHER} other seeds, {DRAWS:,} draws each)")
t0 = time.time()
seeds = [SEED] + [1000 + s for s in range(OTHER)]
for level in ("filing", "company"):
    labels = [q[level] for q in test]
    bud = {f"{n}|{u}": fa.minima(test, n, u) for n in fa.METHOD_ORDER for u in fa.UNITS}
    cols = {}
    for n in ("tfidf", "minilm", "hybrid"):
        for u in fa.UNITS:
            cols[f"coverage at dev B90|{n}|{u}"] = (fa.minima(test, n, u) <= dev_budget(n, u, "90")).astype(float)
    for u in fa.UNITS:
        for b in settings["shared_budgets_pct"][u]:
            cols[f"tfidf minus minilm|{u}|{b}"] = (fa.minima(test, "tfidf", u) <= b).astype(float) - (fa.minima(test, "minilm", u) <= b).astype(float)
    grid, cont = {}, {}
    for seed in seeds:
        means, firsts = fa.Stream(labels, DRAWS, seed).run(cols, bud, settings["primary_target_pct"])
        for key, rep in firsts.items():
            grid.setdefault(key, []).append(fa.grid_interval(rep))
        for u in fa.UNITS:
            grid.setdefault(f"minilm_minus_tfidf|{u}", []).append(fa.grid_interval(firsts[f"minilm|{u}"] - firsts[f"tfidf|{u}"]))
        for key, rep in means.items():
            cont.setdefault(key, []).append(fa.interval(rep))
    print(f"\n  clusters = {level}; frozen seed {SEED}, then seeds {seeds[1]}..{seeds[-1]}")
    moving = 0
    for key, vals in grid.items():
        frozen, others = vals[0], vals[1:]
        n_, u_ = key.split("|")
        formal = T["budget_intervals"][f"{n_}|{u_}|{level}"]
        assert (formal["low"], formal["high"]) == frozen, (key, formal, frozen)
        same = sum(v == frozen for v in others)
        moving += same < len(others)
        note = "" if same == len(others) else ("   <- low " + str({int(x): sum(v[0] == x for v in others) for x in sorted({v[0] for v in others})})
                                               + " high " + str({int(x): sum(v[1] == x for v in others) for x in sorted({v[1] for v in others})}))
        print(f"    B90 {key:<26} frozen [{frozen[0]:+d}, {frozen[1]:+d}] | identical in {same}/{len(others)} other seeds{note}")
    print(f"    integer intervals with an endpoint that moves with the seed: {moving} of {len(grid)}")
    sds = []
    for key, vals in cont.items():
        a = np.array(vals)
        sds += [a[1:, 0].std(ddof=1), a[1:, 1].std(ddof=1)]
        print(f"    {key:<30} frozen [{a[0, 0]:+.2f}, {a[0, 1]:+.2f}] SE {a[0, 2]:.2f} | other seeds: low {a[1:, 0].min():+.2f}..{a[1:, 0].max():+.2f}, high {a[1:, 1].min():+.2f}..{a[1:, 1].max():+.2f}, SE {a[1:, 2].min():.2f}..{a[1:, 2].max():.2f}")
    print(f"    standard deviation of a continuous endpoint across seeds: {min(sds):.3f} to {max(sds):.3f} (median {np.median(sds):.3f}) percentage points")
print(f"\n  (part B took {time.time() - t0:.0f} s)")
