"""Independent FinQA split audit and page-budget evidence retrieval on development only."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

COMMIT = "0f16e2867befa6840783e58be38c9efb9229d742"
SHA = {
    "dev": "a847fb7e0d61a3125a1e2909852df6b89f1ee64d2c5ff1bf689e332214deee51",
    "train": "49f237eb9779b569473b26b08048867d04635a7cc39ad6a7a5664c55bb428db6",
    "test": "831dbfb2e785dbc227f895ce3f24046433467aec67b09db2bd6ac7692a8a30dc",
}
GROUPS = ("all", "m1", "m2", "m3plus", "text", "table", "mixed")


def read_split(directory, name):
    path = directory / (name + ".json")
    if not path.is_file():
        data = urlopen(f"https://raw.githubusercontent.com/czyssrs/FinQA/{COMMIT}/dataset/{name}.json", timeout=100).read()
        if hashlib.sha256(data).hexdigest() != SHA[name]:
            raise ValueError(f"Download digest mismatch: {name}")
        path.write_bytes(data)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise ValueError(f"File digest mismatch: {name}")
    return json.loads(data)


def split_ids(entries):
    ids, pages, filings = set(), set(), set()
    for entry in entries:
        question, page = entry["id"], entry["filename"]
        assert question.rsplit("-", 1)[0] == page
        ids.add(question)
        pages.add(page)
        filings.add(page.rsplit("/", 1)[0])
    assert len(entries) == len(ids)
    return {"ids": ids, "pages": pages, "filings": filings,
            "companies": {filing.split("/", 1)[0] for filing in filings}}


def make_page(entry, row_format="official"):
    pre, post, table = entry["pre_text"], entry["post_text"], entry["table"]
    items = {f"text_{i}": s for i, s in enumerate(pre + post)}
    header = table[0]
    for i, cells in enumerate(table):
        assert len(header) == len(cells)
        if row_format == "literal":
            if i == 0:
                raw = " ".join(header)
            else:
                raw = " ".join(f"the {cells[0]} of {h} is {v} ;" for h,v in zip(header[1:], cells[1:]))
        elif row_format == "official":
            # Match the corrected upstream table_row_to_text including candidate table_0.
            raw = (header[0] + " " if header[0] else "") + "".join(
                f"the {cells[0]} of {h} is {v} ; " for h, v in zip(header[1:], cells[1:]))
        elif row_format == "aligned":
            raw = " ".join([header[0],cells[0]] + [f"{h} {v}" for h,v in zip(header[1:], cells[1:])])
        elif row_format == "headerless":
            raw = " ".join(cells)
        else:
            raise ValueError(row_format)
        items[f"table_{i}"] = " ".join(raw.split())
    return items


class PageIndex:
    def __init__(self, items, stop="english", sublinear=True):
        self.keys = list(items)
        self.vectorizer = TfidfVectorizer(stop_words=stop, sublinear_tf=sublinear)
        self.matrix = self.vectorizer.fit_transform(items.values())
        self.centroid = normalize(np.asarray(self.matrix.mean(axis=0)))
        self.blind = np.asarray(self.matrix @ self.centroid.T).ravel()

    def scores(self, question):
        q = self.vectorizer.transform([question])
        return self.blind, (self.matrix @ q.T).toarray().ravel()


def ranked(scores, tie="stable12"):
    # Candidate indices are first all pre+post spans and then table rows, as in upstream.
    if tie == "stable12":
        return np.argsort(-scores.round(12), kind="stable")
    if tie == "stable_raw":
        return np.argsort(-scores, kind="stable")
    if tie == "reverse":
        return np.argsort(scores.round(12), kind="stable")[::-1]
    if tie == "numpy_default":
        return np.argsort(scores)[::-1]
    raise ValueError(tie)


def winning_rank(scores, gold_idx, tie="stable12"):
    order = ranked(scores, tie)
    positions = np.empty(len(order), dtype=int)
    positions[order] = np.arange(1,len(order)+1)
    return int(max(positions[gold_idx]))


def exact_random(n, m, k):
    return 0.0 if k < m else comb(k,m)/comb(n,m)


def write_csv(path, records):
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def normalized_terms(s, analyzer):
    return tuple(analyzer(s))


def evaluate(entries, baseline_format):
    # For each format cache by page; identical source contents are audited independently.
    cache = {}
    page_sources = {}
    diag = Counter()
    mismatches = []
    cutoff_diagnostics = defaultdict(Counter)
    rows = []
    for entry in entries:
        question, page = entry["qa"]["question"], entry["filename"]
        spec = (entry["pre_text"],entry["post_text"],entry["table"])
        if page in page_sources:
            assert spec == page_sources[page]
        else:
            page_sources[page] = spec
        if page not in cache:
            sources = make_page(entry)
            chosen_sources = make_page(entry, baseline_format)
            cache[page] = (sources, {
                "primary":PageIndex(chosen_sources),
                "compact_headers":PageIndex(make_page(entry,"aligned")),
                "no_headers":PageIndex(make_page(entry,"headerless")),
                "raw_tf":PageIndex(chosen_sources,sublinear=False),
                "keep_stopwords":PageIndex(chosen_sources,stop=None),
            })
        sources, methods = cache[page]
        primary = methods["primary"]
        grades = entry["qa"]["gold_inds"]
        gold = set(grades)
        n, m = len(sources), len(gold)
        assert 0 < m <= n and gold.issubset(sources)
        assert set(primary.keys) == set(sources)
        assert n >= 5
        indices = np.array([primary.keys.index(k) for k in sorted(gold)])
        unigrams = primary.vectorizer.build_analyzer()
        for k,s in grades.items():
            if sources[k]!=s:
                same_tokens = normalized_terms(sources[k], unigrams) == normalized_terms(s,unigrams)
                same_no_spaces = ''.join(sources[k].split()) == ''.join(s.split())
                mismatches.append(dict(id=entry["id"], key=k, same_nonspace=same_no_spaces,
                                       same_analyzed_tokens=same_tokens, source=sources[k], annotation=s))
        kinds = {k.split("_")[0] for k in gold}
        source = next(iter(kinds)) if len(kinds)==1 else "mixed"
        sb,sa = primary.scores(question)
        r = dict(id=entry["id"],page=page,filing=page.rsplit("/",1)[0],n=n,m=m,group=source,
                 blind_max_gold_rank=winning_rank(sb,indices),aware_max_gold_rank=winning_rank(sa,indices),
                 blind_ties_5=bool(np.sort(sb.round(12))[-6]==np.sort(sb.round(12))[-5]) if n>5 else False,
                 aware_ties_5=bool(np.sort(sa.round(12))[-6]==np.sort(sa.round(12))[-5]) if n>5 else False,
                 blind_unit_hits_5=int(len(set(ranked(sb)[:5])&set(indices))),
                 aware_unit_hits_5=int(len(set(ranked(sa)[:5])&set(indices))),
                 contains_table0="table_0" in gold)
        rows.append(r)
        for name,model in methods.items():
            bs,qs=(sb,sa) if name=="primary" else model.scores(question)
            for tie in (("stable12","stable_raw","reverse","numpy_default") if name=="primary" else ("stable12",)):
                label=name+"_"+tie
                a,b=winning_rank(bs,indices,tie)<=5,winning_rank(qs,indices,tie)<=5
                for group in ("all",source):
                    cell=cutoff_diagnostics[(label,group)]
                    cell.update(n=1,blind=int(a),aware=int(b),
                                blind_changed=int(a!=(r["blind_max_gold_rank"]<=5)),
                                aware_changed=int(b!=(r["aware_max_gold_rank"]<=5)))
        diag["unattainable_5"]+=m>5
        diag["gold_table0_questions"]+="table_0" in gold
    diag.update(raw_string_mismatches=len(mismatches),
                mismatched_questions=len({z["id"] for z in mismatches}),
                different_nonspace=sum(not z["same_nonspace"] for z in mismatches),
                different_tokens=sum(not z["same_analyzed_tokens"] for z in mismatches))
    return rows,dict(diag),mismatches,[dict(variant=k,group=g,**c) for (k,g),c in cutoff_diagnostics.items()]


def budgets(rows, seeds, bootstrap_reps):
    page_to_index = {page:i for i,page in enumerate(sorted({r["page"] for r in rows}))}
    n_pages = len(page_to_index)
    rand = np.random.default_rng(seeds)
    # Exactly n_pages resampled with replacement; all questions on each draw travel together.
    w = rand.multinomial(n_pages,np.full(n_pages,1/n_pages),size=bootstrap_reps)
    curves=[]
    absolute=[]
    intervals=[]
    for group in GROUPS:
        sel=[r for r in rows if group=="all" or group==r["group"] or
             (group=="m1" and r["m"]==1) or (group=="m2" and r["m"]==2) or
             (group=="m3plus" and r["m"]>=3)]
        sizes=np.array([r["n"] for r in sel])
        m=np.array([r["m"] for r in sel])
        br=np.array([r["blind_max_gold_rank"] for r in sel])
        ar=np.array([r["aware_max_gold_rank"] for r in sel])
        pp=np.array([page_to_index[r["page"]] for r in sel])
        counts=np.bincount(pp,minlength=n_pages)
        denom=w@counts
        budget_grid = [("items", 5)] + [("percent", value) for value in range(1, 101)]
        for unit, budget in budget_grid:
            fixed = unit == "items"
            k=np.minimum(sizes,5) if fixed else sizes*budget//100
            b,a=br<=k,ar<=k
            random_p=np.array([exact_random(int(nn),int(mm),int(kk)) for nn,mm,kk in zip(sizes,m,k)])
            rec=dict(group=group,budget=budget,questions=len(sel),mean_k=round(float(k.mean()),6),
                     zero_k=int((k==0).sum()),attainable=int((m<=k).sum()),
                     blind_all_count=int(b.sum()),aware_all_count=int(a.sum()),
                     blind_rate=float(b.mean()),aware_rate=float(a.mean()),
                     aware_minus_blind_pp=float(100*(a.astype(int)-b).mean()),
                     random_rate=float(random_p.mean()))
            if fixed:
                absolute.append(rec)
            else:
                curves.append(rec)
            if not fixed and budget not in {5,10,20,30,40,50,60,70,80,90,100}:
                continue
            stats = np.stack((np.bincount(pp,weights=b,minlength=n_pages),
                              np.bincount(pp,weights=a,minlength=n_pages)),axis=1)
            frac=(w@stats)[denom>0]/denom[denom>0,None]
            diff=frac[:,1]-frac[:,0]
            cuts=np.quantile(np.column_stack([frac,diff]),[0.025,0.975],axis=0)
            intervals.append(dict(group=group,unit="items" if fixed else "percent",budget=budget,
                 **{k:float(v) for k,v in zip(("blind_lo","aware_lo","diff_lo"),cuts[0])},
                 **{k:float(v) for k,v in zip(("blind_hi","aware_hi","diff_hi"),cuts[1])}))
    return curves,absolute,intervals


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",type=Path,default=Path("."))
    p.add_argument("--out",type=Path,default=Path("audit"))
    p.add_argument("--baseline-format",choices=("official","literal"),default="official",
                   help="literal uses plain labels for table_0 and no header[0] prefix on body rows")
    p.add_argument("--bootstrap",type=int,default=5000)
    a=p.parse_args()
    a.data_dir.mkdir(parents=True, exist_ok=True)
    a.out.mkdir(parents=True, exist_ok=True)
    dev=read_split(a.data_dir,"dev")
    ids={name:split_ids(dev if name=="dev" else read_split(a.data_dir,name))
         for name in ["train","dev","test"]}
    split_info={k:{field:len(s) for field,s in table.items()} for k,table in ids.items()}
    for a1,b1 in combinations(ids,2):
        split_info[a1+"__"+b1]={field:len(s&ids[b1][field]) for field,s in ids[a1].items()}
    results,diag,mismatches,variants=evaluate(dev,a.baseline_format)
    curves,fixed,bounds=budgets(results,507,a.bootstrap)
    assert all(row["blind_all_count"]==row["aware_all_count"]==row["questions"] for row in curves if row["budget"]==100)
    diag.update(pages=len({r["page"] for r in results}),
                questions=len(results), gold_units=sum(r["m"] for r in results),
                n_range=[min(r["n"] for r in results),max(r["n"] for r in results)],
                n_median=float(np.median([r["n"] for r in results])),
                m_distribution=dict(sorted(Counter(r["m"] for r in results).items())),
                blind_ties_5=sum(r["blind_ties_5"] for r in results),
                aware_ties_5=sum(r["aware_ties_5"] for r in results))
    info={"commit":COMMIT,"baseline_format":a.baseline_format,"splits":split_info,"development":diag}
    (a.out/"structure.json").write_text(json.dumps(info,indent=2)+"\n")
    write_csv(a.out/"per_question.csv",results)
    write_csv(a.out/"variant_checks.csv",variants)
    write_csv(a.out/"annotation_string_audit.csv",mismatches)
    write_csv(a.out/"fraction_curves.csv",curves)
    write_csv(a.out/"five_items.csv",fixed)
    write_csv(a.out/"page_bootstrap.csv",bounds)
    print(json.dumps(info))
    print("fixed-count groups",json.dumps(fixed))

if __name__=="__main__":
    main()
