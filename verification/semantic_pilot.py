"""Score a pinned frozen MiniLM encoder on FinQA dev. No training or test labels are read.

Requires Python 3, numpy, onnxruntime and tokenizers.
Run with --dev PATH --model-dir CACHE --output CSV (see project README).
Model files are downloaded once and checked against the pinned SHA-256 hashes.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter
from urllib.request import urlopen

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from evidence_audit import SHA, make_page

REVISION = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
BASE = f'https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/{REVISION}'
ASSETS = {
    'tokenizer.json': 'be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037',
    'onnx/model.onnx': '6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452',
}


def get_assets(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for remote, checksum in ASSETS.items():
        path = directory / Path(remote).name
        data = path.read_bytes() if path.exists() else urlopen(f'{BASE}/{remote}', timeout=120).read()
        if hashlib.sha256(data).hexdigest() != checksum:
            raise ValueError(f'Unexpected checksum for {remote}')
        if not path.exists():
            path.write_bytes(data)


def embed(texts, model_dir):
    tokenizer = Tokenizer.from_file(str(model_dir / 'tokenizer.json'))
    tokenizer.no_padding()
    tokenizer.enable_truncation(max_length=256)
    encoded = tokenizer.encode_batch(texts)
    # Length-sorted batches reduce padding, with original indices used when storing embeddings.
    order = sorted(range(len(texts)), key=lambda i: len(encoded[i].ids))
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    options.inter_op_num_threads = 1
    model = ort.InferenceSession(str(model_dir / 'model.onnx'), options,
                                 providers=['CPUExecutionProvider'])
    embeddings = np.empty((len(texts), 384), dtype=np.float32)
    for start in range(0, len(order), 48):
        batch = order[start:start+48]
        width = max(len(encoded[i].ids) for i in batch)
        ids = np.zeros((len(batch), width), dtype=np.int64)
        mask = np.zeros_like(ids)
        for j, i in enumerate(batch):
            length = len(encoded[i].ids)
            ids[j, :length] = encoded[i].ids
            mask[j, :length] = 1
        hidden = model.run(['last_hidden_state'], {'input_ids':ids, 'attention_mask':mask,
                           'token_type_ids':np.zeros_like(ids)})[0]
        sums = (hidden * mask[:, :, None]).sum(axis=1)
        means = sums / mask.sum(axis=1, keepdims=True)
        embeddings[batch] = means / np.maximum(np.linalg.norm(means,axis=1,keepdims=True), 1e-12)
    return embeddings, sum(bool(x.overflowing) for x in encoded)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dev', type=Path, default=Path('dev.json'))
    cli.add_argument('--output', type=Path, default=Path('semantic_ranks.csv'))
    cli.add_argument('--model-dir', type=Path, required=True)
    args = cli.parse_args()
    raw = args.dev.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA["dev"]:
        raise ValueError('Use the pinned official dev split.')
    get_assets(args.model_dir)
    start = perf_counter()
    examples = json.loads(raw)
    pages = {}
    unique_texts = {}
    for x in examples:
        page = x['id'].rsplit('-',1)[0]
        if page not in pages:
            pages[page] = make_page(x, row_format='official')
            unique_texts.update(dict.fromkeys(pages[page].values()))
        unique_texts[x['qa']['question']] = None
    texts = list(unique_texts)
    position = {text:i for i,text in enumerate(texts)}
    vectors, clipped = embed(texts, args.model_dir)
    rows = []
    for x in examples:
        page = x['id'].rsplit('-',1)[0]
        units = pages[page]
        matrix = vectors[[position[t] for t in units.values()]]
        scores = matrix @ vectors[position[x['qa']['question']]]
        order = np.argsort(-scores, kind='stable')
        names = list(units)
        rank = {names[i]:j for j,i in enumerate(order,1)}
        gold = set(x['qa']['gold_inds'])
        if not gold or not gold <= rank.keys():
            raise ValueError(f'Invalid gold IDs in {x["id"]}')
        groups = {g.partition('_')[0] for g in gold}
        group = 'mixed' if len(groups)>1 else groups.pop()
        rows.append(dict(id=x['id'],page=page,n=len(units),m=len(gold),group=group,
                         last_gold_rank=max(rank[g] for g in gold)))
    with args.output.open('w',newline='') as out:
        writer = csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f'{len(rows)} questions; {len(pages)} pages; {len(texts)} unique inputs; '
          f'{clipped} truncated; {perf_counter()-start:.1f} CPU wall seconds')
    print('Complete at k=5:', sum(r['last_gold_rank'] <= 5 for r in rows))


if __name__ == '__main__':
    main()
