"""Compare a freshly generated ranking archive with a saved one (reviewer check, 2026-12-10).

Candidate IDs, token counts, marked-item indices and all five orderings must be identical. Scores may differ in the
last bits across machines (MiniLM runs in float32), so the largest absolute score difference is reported instead.
Usage, from the project root:
  python claude_review/submission_check/compare_rank_archives.py reproduced/runs/dev/rankings.jsonl.gz verification/final_runs/dev/rankings.jsonl.gz
"""
import gzip, json, sys

import numpy as np


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def main(new_path, old_path):
    new, old = read(new_path), read(old_path)
    n = len(old)
    print(f"questions: new {len(new)}, saved {n}; same question order: {[r['id'] for r in new] == [r['id'] for r in old]}")
    fields = {k: sum(a[k] == b[k] for a, b in zip(new, old)) for k in ("keys", "tokens", "gold", "page", "filing")}
    methods = sorted(old[0]["order"])
    orders = {m: sum(a["order"][m] == b["order"][m] for a, b in zip(new, old)) for m in methods}
    worst = {m: max(float(np.abs(np.array(a["scores"][m]) - np.array(b["scores"][m])).max()) for a, b in zip(new, old)) for m in sorted(old[0]["scores"])}
    print("questions with identical", {k: v for k, v in fields.items()})
    print("questions with an identical ordering", orders)
    print("largest absolute score difference", worst)
    ok = len(new) == n and all(v == n for v in fields.values()) and all(v == n for v in orders.values())
    print("RESULT:", "all IDs, token counts, marked items and orderings identical" if ok else "DIFFERENCES FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
