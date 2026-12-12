"""Checks before the freeze. Development and training data only: test.json is never opened.

  A  Token accounting for the token-budget sensitivity check, with an independent WordPiece count.
  B  Paired cluster bootstrap for coverage differences at shared budgets.
  C  A deterministic rule for drawing the 20 audit cases (dry run on development data).
  D  With --train: the frozen methods on the training questions. Nothing is fitted to them, so the training
     split acts as extra development data. Also an exploratory hybrid: TF-IDF order, with frozen MiniLM used
     only to order items whose TF-IDF scores are equal.

Usage, from the project root (the training split needs about ten CPU minutes once; embeddings are cached in --out):
  python claude_review/freeze_checks/freeze_checks.py --data-dir . --model-dir reproduced/model --out reproduced/freeze_checks --train
Requires numpy, scikit-learn, onnxruntime and tokenizers (verification/requirements.txt). dev.json and train.json must be
the pinned FinQA files; --model-dir must hold the pinned tokenizer.json and model.onnx (verification/semantic_pilot.py saves them).
"""
import argparse
import csv
import hashlib
import json
import unicodedata
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

SHA = {"dev": "a847fb7e0d61a3125a1e2909852df6b89f1ee64d2c5ff1bf689e332214deee51",
       "train": "49f237eb9779b569473b26b08048867d04635a7cc39ad6a7a5664c55bb428db6"}
ASSETS = {"tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
          "model.onnx": "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452"}
SEED, DRAWS, GRID = 507, 10000, np.arange(101)


# ---------------------------------------------------------------- data, ranking, token counts
def read_split(directory, name):
    raw = (Path(directory) / f"{name}.json").read_bytes()          # name is only ever "dev" or "train"
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        raise ValueError(f"{name}.json is not the pinned FinQA split")
    return json.loads(raw)


def page_items(entry):
    header = entry["table"][0]
    items = {f"text_{i}": s for i, s in enumerate(entry["pre_text"] + entry["post_text"])}
    for i, cells in enumerate(entry["table"]):
        body = " ".join(f"the {cells[0]} of {h} is {v} ;" for h, v in zip(header[1:], cells[1:]))
        items[f"table_{i}"] = " ".join((((header[0] + " ") if header[0] else "") + body).split())
    return items


def check_assets(model_dir):
    for name, digest in ASSETS.items():
        if hashlib.sha256((model_dir / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} is not the pinned file")


def embed(texts, model_dir, cache):
    """Frozen MiniLM exactly as in verification/semantic_pilot.py: truncation at 256 tokens, masked mean pooling, unit length."""
    key = hashlib.sha256("\n".join(texts).encode()).hexdigest()[:12]
    path = cache / f"embeddings_{key}.npy"
    if path.exists():
        return np.load(path)
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.enable_truncation(max_length=256)
    encoded = tokenizer.encode_batch(texts)
    order = sorted(range(len(texts)), key=lambda i: len(encoded[i].ids))
    options = ort.SessionOptions()
    options.intra_op_num_threads, options.inter_op_num_threads = 4, 1
    model = ort.InferenceSession(str(model_dir / "model.onnx"), options, providers=["CPUExecutionProvider"])
    vectors = np.empty((len(texts), 384), np.float32)
    for start in range(0, len(order), 48):
        batch = order[start:start + 48]
        width = max(len(encoded[i].ids) for i in batch)
        ids = np.zeros((len(batch), width), np.int64)
        mask = np.zeros_like(ids)
        for j, i in enumerate(batch):
            ids[j, :len(encoded[i].ids)] = encoded[i].ids
            mask[j, :len(encoded[i].ids)] = 1
        hidden = model.run(["last_hidden_state"], {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)})[0]
        mean = (hidden * mask[:, :, None]).sum(1) / mask.sum(1, keepdims=True)
        vectors[batch] = mean / np.maximum(np.linalg.norm(mean, axis=1, keepdims=True), 1e-12)
    np.save(path, vectors)
    return vectors


def count_tokens(texts, model_dir):
    """Content tokens only. A separate tokenizer object: the shipped file truncates at 128 and pads every input to 128."""
    from tokenizers import Tokenizer
    counter = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    counter.no_padding()
    counter.no_truncation()
    return np.array([len(x.ids) for x in counter.encode_batch(texts, add_special_tokens=False)])


def wordpiece_count(text, vocab):
    """Independent pure-Python BERT WordPiece (lower-case, accents stripped), written from the published algorithm."""
    def punct(c):
        return 33 <= ord(c) <= 47 or 58 <= ord(c) <= 64 or 91 <= ord(c) <= 96 or 123 <= ord(c) <= 126 or unicodedata.category(c).startswith("P")
    def cjk(p):
        return any(a <= p <= b for a, b in ((0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0x20000, 0x2A6DF), (0x2A700, 0x2B73F), (0x2B740, 0x2B81F),
                                            (0x2B820, 0x2CEAF), (0xF900, 0xFAFF), (0x2F800, 0x2FA1F)))
    clean = []
    for c in text:
        if ord(c) in (0, 0xFFFD) or (c not in "\t\n\r" and unicodedata.category(c).startswith("C")):
            continue
        clean.append(" " if c in " \t\n\r" or unicodedata.category(c) == "Zs" else f" {c} " if cjk(ord(c)) else c)
    total = 0
    for word in "".join(clean).split():
        word = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if unicodedata.category(c) != "Mn")
        parts, current = [], ""
        for c in word:
            if punct(c):
                parts += [current, c] if current else [c]
                current = ""
            else:
                current += c
        for part in parts + ([current] if current else []):
            start, pieces = 0, 0
            while start < len(part) and len(part) <= 100:
                end = len(part)
                while end > start and ("##" if start else "") + part[start:end] not in vocab:
                    end -= 1
                if end == start:
                    pieces = None
                    break
                pieces, start = pieces + 1, end
            total += pieces if pieces else 1                      # an unmatched or over-long word is one [UNK]
    return total


def score_split(entries, model_dir, cache, with_reference):
    pages, index = {}, {}
    for e in entries:
        if e["filename"] not in pages:
            pages[e["filename"]] = page_items(e)
            for text in pages[e["filename"]].values():
                index.setdefault(text, len(index))
        index.setdefault(e["qa"]["question"], len(index))
    texts = list(index)
    vectors, counts = embed(texts, model_dir, cache), count_tokens(texts, model_dir)
    fitted, rows = {}, []
    for e in entries:
        page, items = e["filename"], pages[e["filename"]]
        keys, gold = list(items), e["qa"]["gold_inds"]
        if not gold or not set(gold) <= set(keys):
            continue                                              # one training question names an evidence ID that is not on its page
        if page not in fitted:
            vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True)
            fitted[page] = (vectorizer, vectorizer.fit_transform(items.values()))
        vectorizer, matrix = fitted[page]
        n = len(keys)
        lexical = np.round((matrix @ vectorizer.transform([e["qa"]["question"]]).T).toarray().ravel(), 12)
        semantic = vectors[[index[t] for t in items.values()]] @ vectors[index[e["qa"]["question"]]]
        order = {"tfidf": np.argsort(-lexical, kind="stable"),                       # equal scores: text spans first, then table rows
                 "minilm": np.argsort(-semantic, kind="stable"),
                 "hybrid": np.lexsort((np.arange(n), -semantic, -lexical))}          # TF-IDF score, then MiniLM score, then position
        if with_reference:
            released = {x["ind"]: x["score"] for x in e["table_retrieved_all"] + e["text_retrieved_all"]}
            assert set(released) == set(keys)
            order = {"reference": np.array([keys.index(k) for k in sorted(released, key=lambda k: (-released[k], k))]), **order}
        rows.append(dict(id=e["id"], page=page, filing=page.rsplit("/", 1)[0], company=page.split("/")[0], n=n, m=len(gold), keys=keys,
                         gold=np.array([keys.index(g) for g in gold]), tokens=np.array([counts[index[t]] for t in items.values()]),
                         lexical=lexical, order=order, text=list(items.values()), cells=[" ".join(" ".join(c).split()) for c in e["table"]]))
    return rows, texts, counts, len(pages)


def last_gold(q, order, cost):
    """Rank of the last gold item, and the cost of the ranked prefix that ends there."""
    position = np.empty(q["n"], int)
    position[order] = np.arange(q["n"])
    r = int(position[q["gold"]].max())
    return r + 1, int(cost[order][:r + 1].sum())


def minimum_budgets(rows, method, cost=None):
    """Smallest whole-percent budget at which each question succeeds: items via floor(b*N/100) >= r, tokens via 100*cum <= b*total."""
    pairs = [last_gold(q, q["order"][method], q["tokens"] if cost is None else cost(q)) for q in rows]
    r, c = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
    n = np.array([q["n"] for q in rows])
    total = np.array([int((q["tokens"] if cost is None else cost(q)).sum()) for q in rows])
    return dict(r=r, c=c, total=total, items=-(-100 * r // n), tokens=-(-100 * c // total))


def first_budget(minimum, target):
    return next(int(b) for b in GRID if (minimum <= b).mean() >= target)


def targets(minimum):
    return [first_budget(minimum, t) for t in (0.80, 0.90, 0.95)]


# ---------------------------------------------------------------- cluster bootstrap
class ClusterBootstrap:
    """Resample whole clusters with replacement. Statistics are question-weighted: sum over drawn questions / number drawn.
    One set of draws serves every statistic, so intervals at different budgets come from the same resamples."""

    def __init__(self, labels, draws=DRAWS, seed=SEED):
        names = {x: i for i, x in enumerate(sorted(set(labels)))}
        self.index = np.array([names[x] for x in labels])
        self.k = len(names)
        self.size = np.bincount(self.index, minlength=self.k).astype(float)
        picks = np.random.default_rng(seed).integers(0, self.k, size=(draws, self.k))
        self.weight = np.stack([np.bincount(row, minlength=self.k) for row in picks]).astype(float)
        self.drawn = self.weight @ self.size

    def mean(self, x):
        """Point estimate, 95% percentile interval, bootstrap SE, and the linearised cluster-robust SE as an independent check."""
        x = np.asarray(x, float)
        sums = np.bincount(self.index, weights=x, minlength=self.k)
        stat = (self.weight @ sums) / self.drawn
        low, high = np.percentile(stat, [2.5, 97.5])
        residual = sums - x.mean() * self.size
        analytic = np.sqrt(self.k / (self.k - 1) * (residual ** 2).sum()) / len(x)
        return x.mean(), low, high, stat.std(ddof=1), analytic

    def first_budget(self, minimum, target=0.90):
        """Bootstrap distribution of the first whole-percent budget reaching the target coverage."""
        hits = np.stack([np.bincount(self.index, weights=(minimum <= b).astype(float), minlength=self.k) for b in GRID], 1)
        return np.argmax((self.weight @ hits) / self.drawn[:, None] >= target, axis=1)


def pct(result):
    point, low, high, boot, analytic = result
    return f"{100 * point:+.2f} [{100 * low:+.2f}, {100 * high:+.2f}] (bootstrap SE {100 * boot:.2f}, analytic {100 * analytic:.2f})"


# ---------------------------------------------------------------- audit sample
QUOTA = {"A both miss, multi-item, partly retrieved": 8, "B only TF-IDF complete": 5, "C only MiniLM complete": 5, "D both miss, other": 2}


def audit_frame(rows, lexical_min, semantic_min, budget):
    frame = []
    for q, a, c in zip(rows, lexical_min <= budget, semantic_min <= budget):
        if a and c:
            continue
        k = q["n"] * budget // 100
        kept = {name: int(np.isin(q["gold"], q["order"][name][:k]).sum()) for name in ("tfidf", "minilm")}
        stratum = (list(QUOTA)[1] if a else list(QUOTA)[2] if c else
                   list(QUOTA)[0] if q["m"] >= 2 and max(kept.values()) > 0 else list(QUOTA)[3])
        frame.append(dict(stratum=stratum, id=q["id"], filing=q["filing"], evidence_items=q["m"], page_items=q["n"],
                          gold_kept_tfidf=kept["tfidf"], gold_kept_minilm=kept["minilm"]))
    return frame


def audit_sample(frame, seed="507"):
    """Inside each stratum, order by SHA-256 of 'seed|question id'; take in that order, at most one question per filing overall.
    A stratum that runs short passes its unused places on in the order A, B, C, D. No random number generator is involved."""
    pools = {s: sorted((x for x in frame if x["stratum"] == s), key=lambda x: hashlib.sha256(f"{seed}|{x['id']}".encode()).hexdigest()) for s in QUOTA}
    chosen, filings = [], set()

    def take(stratum, places):
        for x in pools[stratum]:
            if places and x["filing"] not in filings:
                chosen.append(x)
                filings.add(x["filing"])
                places -= 1
        return places

    spare = sum(take(s, k) for s, k in QUOTA.items())
    for s in QUOTA:
        spare = take(s, spare)
    return chosen


# ---------------------------------------------------------------- report
def write_csv(path, records):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def reference_rows(rows, budgets):
    out = []
    for i, q in enumerate(rows):
        record = dict(id=q["id"], page=q["page"], filing=q["filing"], n=q["n"], m=q["m"], page_tokens=int(q["tokens"].sum()))
        for name, b in budgets.items():
            record.update({f"{name}_last_gold_rank": int(b["r"][i]), f"{name}_tokens_through_last_gold": int(b["c"][i]),
                           f"{name}_min_item_budget": int(b["items"][i]), f"{name}_min_token_budget": int(b["tokens"][i])})
        out.append(record)
    return out


def section_a(dev, texts, counts, model_dir, budgets):
    print("A. TOKEN ACCOUNTING (development split)")
    shipped = json.loads((model_dir / "tokenizer.json").read_text())
    print(f"  tokenizer.json as shipped: truncation max_length {shipped['truncation']['max_length']}, padding {shipped['padding']['strategy']}."
          " Counting needs no_truncation(), no_padding(), add_special_tokens=False.")
    vocab = shipped["model"]["vocab"]
    differ = sum(wordpiece_count(t, vocab) != c for t, c in zip(texts, counts))
    print(f"  independent pure-Python WordPiece count differs from the library on {differ} of {len(texts)} distinct inputs")
    pages = list({q["page"]: q for q in dev}.values())
    tokens = np.concatenate([q["tokens"] for q in pages])
    table = np.concatenate([[k.startswith("table_") for k in q["keys"]] for q in pages])
    print(f"  {len(pages)} pages, {len(tokens)} items, {int(tokens.sum())} content tokens; zero-token items {int((tokens == 0).sum())}, "
          f"one-token items {int((tokens == 1).sum())}, items over 254 content tokens (truncated by the encoder) {int((tokens > 254).sum())}, longest {int(tokens.max())}")
    print(f"  table rows are {100 * table.mean():.1f}% of items and {100 * tokens[table].sum() / tokens.sum():.1f}% of tokens; "
          f"mean tokens per text span {tokens[~table].mean():.1f}, per table row {tokens[table].mean():.1f}")
    gold = np.concatenate([q["tokens"][q["gold"]] for q in dev])
    other = np.concatenate([np.delete(q["tokens"], q["gold"]) for q in dev])
    print(f"  mean tokens per gold item {gold.mean():.1f}, per other item {other.mean():.1f} (question-item pairs)")
    print("  first whole-percent budget reaching 80 / 90 / 95% coverage, and the mean per-question minimum budget:")
    for name, b in budgets.items():
        n = np.array([q["n"] for q in dev])
        print(f"    {name:9s} items {targets(b['items'])} mean {100 * (b['r'] / n).mean():.1f}% | tokens {targets(b['tokens'])} mean {100 * (b['c'] / b['total']).mean():.1f}%")
    print("  90% token budget under other cost conventions (reference / TF-IDF / MiniLM):")
    raw = {}
    from tokenizers import Tokenizer
    counter = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    counter.no_padding()
    counter.no_truncation()
    for q in pages:
        cost = q["tokens"].copy()
        for i, x in enumerate(counter.encode_batch(q["cells"], add_special_tokens=False)):
            cost[q["keys"].index(f"table_{i}")] = len(x.ids)
        raw[q["page"]] = cost
    conventions = {"content tokens (proposed)": None, "plus [CLS] and [SEP] per item": lambda q: q["tokens"] + 2,
                   "characters": lambda q: np.array([len(t) for t in q["text"]]), "whitespace words": lambda q: np.array([len(t.split()) for t in q["text"]]),
                   "table rows as raw cells, headers once": lambda q: raw[q["page"]]}
    for label, cost in conventions.items():
        print(f"    {label:38s} " + " / ".join(str(first_budget(minimum_budgets(dev, name, cost)["tokens"], 0.9)) for name in ("reference", "tfidf", "minilm")))
    ratio = [q["tokens"][[k.startswith("table_") for k in q["keys"]]].sum() / raw[q["page"]][[k.startswith("table_") for k in q["keys"]]].sum() for q in pages]
    print(f"    rendered table tokens / raw-cell tokens per page: median {np.median(ratio):.2f}")
    print("  longest complete prefix; a first item larger than the budget leaves nothing:")
    for name in ("reference", "tfidf", "minilm"):
        first = np.array([q["tokens"][q["order"][name][0]] / q["tokens"].sum() for q in dev])
        line = f"    {name:9s} questions with an empty prefix at 10 / 20 / 28 / 50%: {[int((100 * first > b).sum()) for b in (10, 20, 28, 50)]}"
        for b in (28, 50):
            share = []
            for q in dev:
                cumulative = np.cumsum(q["tokens"][q["order"][name]])
                share.append(cumulative[100 * cumulative <= b * cumulative[-1]].max(initial=0) / cumulative[-1])
            line += f" | realized token share at {b}%: {100 * np.mean(share):.1f}%"
        print(line)
    print("  tokens actually kept at each method's own 90% budget:")
    for name, b in budgets.items():
        by_items, by_tokens = first_budget(b["items"], 0.9), first_budget(b["tokens"], 0.9)
        share_items, share_tokens = [], []
        for q in dev:
            cumulative = np.cumsum(q["tokens"][q["order"][name]])
            share_items.append(q["tokens"][q["order"][name][:q["n"] * by_items // 100]].sum() / cumulative[-1])
            share_tokens.append(cumulative[100 * cumulative <= by_tokens * cumulative[-1]].max(initial=0) / cumulative[-1])
        print(f"    {name:9s} item budget {by_items}% keeps {100 * np.mean(share_items):.1f}% of tokens | token budget {by_tokens}% keeps {100 * np.mean(share_tokens):.1f}%")
    n = np.array([q["n"] for q in dev])
    for b in (28, 50, 56):
        kept = {name: np.mean([q["tokens"][q["order"][name][:q["n"] * b // 100]].sum() / q["tokens"].sum() for q in dev]) for name in ("reference", "tfidf", "minilm")}
        print(f"    an item budget of {b}% keeps {100 * ((n * b // 100) / n).mean():.1f}% of items and this share of tokens: "
              + ", ".join(f"{k} {100 * v:.1f}%" for k, v in kept.items()))
    best, worst, total = [], [], []
    for q in dev:
        s, g, cost = q["lexical"], q["gold"], q["tokens"]
        weakest = s[g].min()
        best.append(cost[s > weakest].sum() + cost[g][s[g] == weakest].sum())
        worst.append(cost[s >= weakest].sum())
        total.append(cost.sum())
    best, worst, total = map(np.array, (best, worst, total))
    rng, expected = np.random.default_rng(SEED), np.zeros(101)
    for q in dev:
        for _ in range(200):
            order = np.lexsort((rng.random(q["n"]), -q["lexical"]))
            expected += GRID >= -(-100 * last_gold(q, order, q["tokens"])[1] // q["tokens"].sum())
    expected /= 200 * len(dev)
    print(f"  TF-IDF ties, token budgets for 80 / 90 / 95%: text-first rule {targets(budgets['tfidf']['tokens'])}, gold first {targets(-(-100 * best // total))}, "
          f"gold last {targets(-(-100 * worst // total))}, random order (200 draws per question) {[int(np.argmax(expected >= t)) for t in (0.8, 0.9, 0.95)]}")


def section_b(dev, budgets):
    print("\nB. PAIRED CLUSTER BOOTSTRAP (development split), TF-IDF minus MiniLM, percentage points")
    boots = {level: ClusterBootstrap([q[level] for q in dev]) for level in ("page", "filing", "company")}
    plural = {"page": "pages", "filing": "filings", "company": "companies"}
    print("  clusters: " + ", ".join(f"{b.k} {plural[level]} (largest {int(b.size.max())} questions)" for level, b in boots.items())
          + f"; {DRAWS} draws, seed {SEED}")
    for unit in ("items", "tokens"):
        a, c = budgets["tfidf"][unit], budgets["minilm"][unit]
        for b in (25, 50, 75):
            d = (a <= b).astype(float) - (c <= b)
            print(f"  {unit} {b}%: complete {int((a <= b).sum())} vs {int((c <= b).sum())}; only TF-IDF {int((d > 0).sum())}, only MiniLM {int((d < 0).sum())}; "
                  f"SE if questions were independent {100 * d.std(ddof=1) / np.sqrt(len(d)):.2f}")
            for level, boot in boots.items():
                print(f"      by {level:8s} {pct(boot.mean(d))}")
    for level in ("page", "filing", "company"):
        gap = boots[level].first_budget(budgets["minilm"]["items"]) - boots[level].first_budget(budgets["tfidf"]["items"])
        each = [np.percentile(boots[level].first_budget(budgets[name]["items"]), [2.5, 97.5]) for name in ("tfidf", "minilm")]
        print(f"  90% item budget, MiniLM minus TF-IDF, by {level}: {first_budget(budgets['minilm']['items'], .9) - first_budget(budgets['tfidf']['items'], .9):+d} "
              f"[{np.percentile(gap, 2.5):+.0f}, {np.percentile(gap, 97.5):+.0f}]; TF-IDF's own budget [{each[0][0]:.0f}, {each[0][1]:.0f}], MiniLM's [{each[1][0]:.0f}, {each[1][1]:.0f}]")
    d = np.array([((budgets["tfidf"]["items"] <= b).astype(float) - (budgets["minilm"]["items"] <= b)).mean() for b in GRID])
    print(f"  the sign depends on the budget: the last item budget at which TF-IDF is ahead is {max(b for b in GRID if d[b] > 0)}% "
          f"(largest lead {100 * d.max():+.1f} at {int(d.argmax())}%, largest deficit {100 * d.min():+.1f} at {int(d.argmin())}%)")
    return boots["filing"]


def section_c(dev, budgets, out):
    print("\nC. AUDIT SAMPLE, DRY RUN (development split, 50% item budget)")
    frame = audit_frame(dev, budgets["tfidf"]["items"], budgets["minilm"]["items"], 50)
    print(f"  frame: {len(frame)} of {len(dev)} questions where at least one of the two methods is incomplete")
    for s in QUOTA:
        pool = [x for x in frame if x["stratum"] == s]
        print(f"    {s:42s} {len(pool):3d} questions in {len({x['filing'] for x in pool}):3d} filings; quota {QUOTA[s]}")
    sample = audit_sample(frame)
    print(f"  drawn: {len(sample)} cases from {len({x['filing'] for x in sample})} filings; by stratum "
          + ", ".join(f"{s[0]} {sum(x['stratum'] == s for x in sample)}" for s in QUOTA))
    write_csv(out / "audit_dryrun_dev.csv", sample)
    for name in ("tfidf", "minilm"):
        left, zero, kinds, one = 0, 0, {"text": 0, "table": 0}, 0
        misses = [q for q, b in zip(dev, budgets[name]["items"]) if b > 50]
        for q in misses:
            outside = q["gold"][~np.isin(q["gold"], q["order"][name][:q["n"] * 50 // 100])]
            left, one = left + len(outside), one + (len(outside) == 1)
            zero += int((q["lexical"][outside] == 0).sum())
            for g in outside:
                kinds[q["keys"][g].split("_")[0]] += 1
        print(f"  all {name} misses at 50%: {len(misses)} questions ({sum(q['m'] == 1 for q in misses)} with one evidence item), {left} gold items left out "
              f"({kinds['table']} table rows, {kinds['text']} text spans), exactly one left out in {one} questions"
              + (f", TF-IDF score 0 for {zero} of the {left}" if name == "tfidf" else ""))


def section_d(dev, train, dev_b, train_b):
    print("\nD. THE SAME FROZEN METHODS ON THE TRAINING QUESTIONS (nothing is fitted; released retriever omitted because it was trained on them)")
    pooled = {name: {u: np.concatenate([train_b[name][u], dev_b[name][u]]) for u in ("items", "tokens")} for name in train_b}
    print(f"  questions: train {len(train)}, development {len(dev)}; first budget reaching 80 / 90 / 95%:")
    for label, b in (("development", dev_b), ("train", train_b), ("train + development", pooled)):
        for unit in ("items", "tokens"):
            print(f"    {label:19s} {unit:6s} " + " | ".join(f"{name} {targets(b[name][unit])}" for name in ("tfidf", "minilm", "hybrid")))
    boots = {"development": ClusterBootstrap([q["filing"] for q in dev]), "train": ClusterBootstrap([q["filing"] for q in train]),
             "train + development": ClusterBootstrap([q["filing"] for q in train + dev])}
    data = {"development": dev_b, "train": train_b, "train + development": pooled}
    print(f"  filings: " + ", ".join(f"{label} {b.k}" for label, b in boots.items()))
    print("  coverage at the development-selected budgets (filing bootstrap):")
    for unit, picks in (("items", (("tfidf", 50), ("minilm", 56))), ("tokens", (("tfidf", 58), ("minilm", 63)))):
        for name, b in picks:
            cells = []
            for label in ("development", "train"):
                point, low, high, _, _ = boots[label].mean(data[label][name][unit] <= b)
                cells.append(f"{label} {100 * point:.1f}% [{100 * low:.1f}, {100 * high:.1f}]")
            print(f"    {name:6s} at {b}% of {unit}: " + " | ".join(cells))
    for first, second, title in (("tfidf", "minilm", "TF-IDF minus MiniLM"), ("hybrid", "tfidf", "hybrid minus TF-IDF"), ("hybrid", "minilm", "hybrid minus MiniLM")):
        print(f"  {title} at shared budgets, percentage points (filing bootstrap):")
        for unit in ("items", "tokens"):
            for b in (25, 50, 75):
                cells = []
                for label in ("development", "train", "train + development"):
                    point, low, high, _, _ = boots[label].mean((data[label][first][unit] <= b).astype(float) - (data[label][second][unit] <= b))
                    cells.append(f"{label} {100 * point:+.2f} [{100 * low:+.2f}, {100 * high:+.2f}]")
                print(f"    {unit:6s} {b}%: " + " | ".join(cells))
    print("  over the whole 1%..99% grid:")
    for label in data:
        for unit in ("items", "tokens"):
            cover = {name: np.array([(data[label][name][unit] <= b).mean() for b in GRID[1:100]]) for name in ("tfidf", "minilm", "hybrid")}
            lead = cover["tfidf"] - cover["minilm"]
            print(f"    {label:19s} {unit:6s} last budget with TF-IDF ahead of MiniLM {int(GRID[1:100][lead > 0].max())}% | hybrid below TF-IDF at "
                  f"{int((cover['hybrid'] < cover['tfidf']).sum())} budgets (worst {100 * (cover['hybrid'] - cover['tfidf']).min():+.2f}), below MiniLM at "
                  f"{int((cover['hybrid'] < cover['minilm']).sum())} (worst {100 * (cover['hybrid'] - cover['minilm']).min():+.2f})")
    for label, rows, b in (("development", dev, dev_b), ("train", train, train_b)):
        m = np.array([q["m"] for q in rows])
        for name in ("tfidf", "minilm", "hybrid"):
            ok = b[name]["items"] <= 50
            print(f"    {label:11s} {name:6s} at 50% of items, by 1 / 2 / 3+ evidence items: "
                  + " | ".join(f"{int(ok[g].sum())}/{int(g.sum())} = {100 * ok[g].mean():.1f}%" for g in (m == 1, m == 2, m >= 3)))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--data-dir", type=Path, default=Path("."))
    cli.add_argument("--model-dir", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--train", action="store_true", help="also score the training questions (about ten CPU minutes the first time)")
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    check_assets(args.model_dir)
    dev, texts, counts, _ = score_split(read_split(args.data_dir, "dev"), args.model_dir, args.out, with_reference=True)
    dev_b = {name: minimum_budgets(dev, name) for name in ("reference", "tfidf", "minilm", "hybrid")}
    write_csv(args.out / "reference_dev.csv", reference_rows(dev, dev_b))
    write_csv(args.out / "item_tokens_dev.csv", [dict(page=q["page"], item=k, content_tokens=int(t)) for q in {q["page"]: q for q in dev}.values()
                                                 for k, t in zip(q["keys"], q["tokens"])])
    section_a(dev, texts, counts, args.model_dir, {k: dev_b[k] for k in ("reference", "tfidf", "minilm")})
    section_b(dev, dev_b)
    section_c(dev, dev_b, args.out)
    if args.train:
        train, train_texts, train_counts, _ = score_split(read_split(args.data_dir, "train"), args.model_dir, args.out, with_reference=False)
        train_b = {name: minimum_budgets(train, name) for name in ("tfidf", "minilm", "hybrid")}
        write_csv(args.out / "reference_train.csv", reference_rows(train, train_b))
        vocab = json.loads((args.model_dir / "tokenizer.json").read_text())["model"]["vocab"]
        differ = sum(wordpiece_count(t, vocab) != c for t, c in zip(train_texts, train_counts))
        print(f"\n  training inputs: {len(train_texts)} distinct, {int((train_counts > 254).sum())} over 254 content tokens (truncated by the encoder, charged in full); "
              f"independent WordPiece count differs on {differ}")
        section_d(dev, train, dev_b, train_b)


if __name__ == "__main__":
    main()
