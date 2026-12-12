"""Score a pinned FinQA split and save complete rankings; test requires a frozen design."""
import argparse
import gzip
import hashlib
import json
import math
import platform
import subprocess
from importlib.metadata import version
from io import TextIOWrapper
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from tokenizers import Tokenizer

from evidence_audit import COMMIT, SHA, PageIndex, make_page, ranked, read_split, split_ids
from semantic_pilot import ASSETS, REVISION, embed, get_assets


SETTINGS_PATH = Path(__file__).with_name("freeze_settings.json")


def check_freeze(split, settings):
    if split == "test" and settings.get("status") != "frozen":
        raise ValueError("Test scoring requires freeze_settings.json status 'frozen'.")


def content_lengths(texts, model_dir):
    """Charge for the rendered text independently of the encoder's context window."""
    counter = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    counter.no_truncation()
    counter.no_padding()
    lengths = []
    for start in range(0, len(texts), 1024):
        batch = counter.encode_batch(texts[start:start + 1024], add_special_tokens=False)
        lengths.extend(len(encoding.ids) for encoding in batch)
    return np.array(lengths, dtype=np.int64)


def prepare_pages(entries):
    pages = {}
    texts = {}
    for entry in entries:
        page = entry["filename"]
        items = make_page(entry)
        if page not in pages:
            pages[page] = items
            texts.update(dict.fromkeys(items.values()))
        elif pages[page] != items:
            raise ValueError(f"Inconsistent page at {entry['id']}")
        texts[entry["qa"]["question"]] = None
    return pages, list(texts)


def archived_scores(entry, keys):
    """Return scores in candidate order, or explain why this reference is unavailable."""
    groups = [entry.get(k) for k in ("text_retrieved_all", "table_retrieved_all")]
    if not all(isinstance(group, list) for group in groups):
        raise ValueError("missing or malformed archived candidate lists")
    scores = {}
    for row in groups[0] + groups[1]:
        if not isinstance(row, dict) or not isinstance(row.get("ind"), str):
            raise ValueError("missing or malformed archived candidate ID")
        key, score = row["ind"], row.get("score")
        if key in scores:
            raise ValueError("duplicate archived candidate ID")
        try:
            finite = type(score) in (float, int) and math.isfinite(score)
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError("missing or nonfinite archived candidate score")
        scores[key] = float(score)
    if scores.keys() != set(keys):
        raise ValueError("archived IDs do not match all page candidates")
    return np.array([scores[key] for key in keys])


def eligible_entries(entries, pages):
    valid, excluded = [], {}
    for entry in entries:
        labels = entry["qa"].get("gold_inds")
        if not isinstance(labels, dict) or not labels:
            excluded[entry["id"]] = {"reason": "missing or empty gold_inds"}
            continue
        missing = sorted(labels.keys() - pages[entry["filename"]].keys())
        if missing:
            excluded[entry["id"]] = {"reason": "gold IDs absent from page", "missing_ids": missing}
            continue
        valid.append(entry)
    return valid, excluded


def split_reference(entries, pages, split):
    if split == "train":
        return {}, {"available": False, "reason": "not evaluated for training"}
    scores, invalid = {}, {}
    for entry in entries:
        try:
            scores[entry["id"]] = archived_scores(entry, pages[entry["filename"]])
        except ValueError as error:
            invalid[entry["id"]] = str(error)
    if invalid or not entries:
        return {}, {"available": False, "reason": "incomplete reference on the eligible split",
                    "invalid_questions": invalid}
    return scores, {"available": True, "questions": len(scores)}


def score_split(entries, split, model_dir, destination):
    settings_bytes = SETTINGS_PATH.read_bytes()
    settings = json.loads(settings_bytes)
    check_freeze(split, settings)
    hybrid = settings["hybrid"]
    primary, secondary = hybrid["descending_scores"]
    split_ids(entries)
    pages, texts = prepare_pages(entries)
    valid, excluded = eligible_entries(entries, pages)
    reference_scores, reference_status = split_reference(valid, pages, split)
    index = {text: i for i, text in enumerate(texts)}
    costs = content_lengths(texts, model_dir)
    vectors, clipped = embed(texts, model_dir)
    by_page = {}
    # Suppress the filename and wall clock in the gzip header for reproducible bytes.
    with (destination.open("wb") as raw,
          gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed,
          TextIOWrapper(compressed, encoding="utf-8", newline="\n") as output):
        for entry in valid:
            qid, page = entry["id"], entry["filename"]
            items = pages[page]
            labels = entry["qa"]["gold_inds"]

            if page not in by_page:
                positions = [index[t] for t in items.values()]
                distinct, inverse = np.unique(positions, return_inverse=True)
                by_page[page] = PageIndex(items), costs[positions], distinct, inverse
            lexical, item_costs, distinct, inverse = by_page[page]
            question = entry["qa"]["question"]
            blind, aware = lexical.scores(question)
            # Share one float32 score across all exact copies, preserving each ID.
            semantic = (vectors[distinct] @ vectors[index[question]])[inverse]
            keys = lexical.keys
            scores = {"tfidf": aware.round(12), "minilm": semantic, "centroid": blind.round(12)}
            order = {name: ranked(values, tie="stable_raw") for name, values in scores.items()}
            if reference_status["available"]:
                scores["reference"] = reference_scores[qid]
                order["reference"] = np.lexsort((keys, -scores["reference"]))
            # The original position breaks any remaining ties.
            order["hybrid"] = np.lexsort((np.arange(len(keys)), -scores[secondary], -scores[primary]))
            row = {
                "id": qid, "page": page, "filing": page.rsplit("/", 1)[0],
                "keys": keys, "tokens": item_costs.tolist(),
                "gold": [keys.index(key) for key in labels],
                "scores": {name: values.tolist() for name, values in scores.items()},
                "order": {name: indices.tolist() for name, indices in order.items()},
            }
            output.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")

    try:
        git_commit = subprocess.check_output(
            ["git", "-C", str(SETTINGS_PATH.parent.parent), "rev-parse", "--verify", "HEAD"],
            text=True, stderr=subprocess.DEVNULL).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        git_commit = None
    source_dir = SETTINGS_PATH.parent
    return {
        "split": split, "total_questions": len(entries), "questions": len(valid), "excluded": excluded,
        "reference": reference_status, "git_commit": git_commit, "freeze_status": settings["status"],
        "settings_sha256": hashlib.sha256(settings_bytes).hexdigest(),
        "rankings_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "ranking_source_sha256": {name: hashlib.sha256((source_dir / name).read_bytes()).hexdigest()
                                  for name in ("rank_items.py", "evidence_audit.py", "semantic_pilot.py")},
        "pages": len(by_page), "unique_inputs": len(texts), "truncated_encoder_inputs": clipped,
        "finqa_commit": COMMIT, "split_sha256": SHA[split], "minilm_revision": REVISION,
        "minilm_scoring": "one score per distinct rendered item text per question",
        "hybrid": hybrid,
        "asset_sha256": ASSETS, "python": platform.python_version(),
        "packages": {name: version(name) for name in
                     ("numpy", "scipy", "scikit-learn", "onnxruntime", "tokenizers")},
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "train", "test"))
    cli.add_argument("--data-dir", type=Path, default=Path("."))
    cli.add_argument("--model-dir", type=Path, default=Path("reproduced/model"))
    cli.add_argument("--out", type=Path, required=True, help="New run directory for this split")
    args = cli.parse_args()
    settings_bytes = SETTINGS_PATH.read_bytes()
    try:
        check_freeze(args.split, json.loads(settings_bytes))
    except ValueError as error:
        cli.error(str(error))
    if args.out.exists():
        cli.error(f"Choose a new output directory: {args.out}")
    args.data_dir.mkdir(parents=True, exist_ok=True)
    entries = read_split(args.data_dir, args.split)
    get_assets(args.model_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent) as temporary:
        stage = Path(temporary) / args.split
        stage.mkdir()
        info = score_split(entries, args.split, args.model_dir, stage / "rankings.jsonl.gz")
        (stage / "run.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        stage.rename(args.out)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
