# Retrieval Budgets for Evidence in Financial Reports

Final project for DATASCI 507, University of Michigan, Fall 2026. [Evaluation design](EXPERIMENT_DESIGN.md)

How much of a financial-report page must a reader keep to retain every item that FinQA annotators marked as evidence for a numerical question? The project ranks sentences and table rows within the known source page. It compares page-level TF-IDF (scikit-learn) with the frozen `all-MiniLM-L6-v2` sentence encoder running on CPU with ONNX Runtime. The automatic score counts a question as covered when its excerpt retains every marked item.

FinQA (Chen et al., EMNLP 2021) contains 6,251 training, 883 development and 1,147 test questions. The data are pinned at commit `0f16e28` and the encoder at revision `1110a24`. [FinQA paper](https://aclanthology.org/2021.emnlp-main.300/) · [Pinned dataset and code](https://github.com/czyssrs/FinQA/tree/0f16e2867befa6840783e58be38c9efb9229d742) · [Pinned model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/blob/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/README.md)

[Read the report](final_program.pdf) · [LaTeX source](final_program.tex) · [Run the results notebook](reproduce_results.ipynb)

## Main results

The original experiment scored TF-IDF and MiniLM on all 1,147 test questions after their design was frozen. Coverage is the percentage of questions whose excerpts retain every marked item.

| Measure | TF-IDF | MiniLM |
|---|---|---|
| Share of page items needed to reach 90% coverage | 62% | 58% |
| Questions with all evidence kept at 25% / 50% / 75% of page items | 75.0% / 86.9% / 93.5% | 72.0% / 87.2% / 95.5% |
| Single-evidence questions with all evidence kept at 50% (568 questions) | 98.4% | 97.9% |
| Questions needing three or more items, at 50% (125 questions) | 54.4% | 55.2% |

MiniLM needed 4 percentage points less of each page to reach 90% coverage (MiniLM minus TF-IDF, −4 points, 95% interval −10 to +4). Intervals use 100,000 bootstrap resamples of annual reports (NumPy PCG64, seed 508). Figure 1 shows coverage over the full range of page budgets. Figure 2 shows how that relationship changes when one, two, or at least three evidence items are required. [Figure 1](report_figures/budget_coverage.pdf) · [Figure 2](report_figures/evidence_groups.pdf)

For 20 questions from 20 annual reports, the manual audit assigned one primary finding to each question. In 5 cases alternative information supported the calculation. In 7 an incomplete excerpt lacked a required input. The other 5 and 3 cases had apparent annotation problems and indeterminate wording, respectively. Across the 30 excerpts that missed at least one marked item (15 per method), 16 still supported the calculation and 14 lacked a required number. These counts describe the selected questions at a half-page item budget. [Manual audit worksheet](audit/CASE_REVIEW.md)

### Additional experiment with local Qwen3.5-9B

Two development pilots used the same 20 length-stratified questions. In the first, Qwen received each baseline's excerpt and generated a summary or answer (40 replies). In the second, Qwen selected half the items directly from each complete page. It retained all marked evidence on 18/20 questions, compared with 18 for TF-IDF and 16 for MiniLM. [Summary pilot](llm_pilot/README.md) · [Selection pilot and case comparisons](draft_qwen_extraction/README.md)

On 2026-12-11, after the baseline results were available, we froze the prompt, item order, context limits, invalid-response rule and paired analysis before the first Qwen test request. Qwen selected half of each page's items in one call per question. The full input for each of the 1,147 questions fit within the 4,096-token window. The 1,147 calls took 67.9 minutes in total and produced 1,129 valid replies. The 14 replies with duplicate IDs and four that reached the output limit counted as failures. Qwen retained all evidence on 1,023/1,147 questions (89.2%), TF-IDF on 997 (86.9%), and MiniLM on 1,000 (87.2%). [Frozen protocol](draft_qwen_extraction/test_50/freeze.json) · [Per-question results](draft_qwen_extraction/test_50/per_question.csv)

To reconstruct each request, combine the system message and settings in the frozen protocol with the [numbered inputs](draft_qwen_extraction/test_50/inputs.jsonl). The [prompt and schema functions](draft_qwen_extraction/run_selection.py) build the user message and the required JSON array for each page. The [test runner](draft_qwen_extraction/test_50/run_test.py) assembles the request.

| Paired comparison at 50% of items | Difference (percentage points) | 95% interval by annual report | 95% interval by company |
|---|---:|---:|---:|
| Qwen minus TF-IDF | +2.3 | [−0.3, +5.0] | [−0.4, +5.1] |
| Qwen minus MiniLM | +2.0 | [−0.7, +4.7] | [−0.6, +4.8] |

All four intervals include zero. Both clustering schemes used 100,000 paired bootstrap draws with seed 508. The full results also give Bonferroni-adjusted intervals for the two comparisons. [Detailed results](draft_qwen_extraction/test_50/RESULTS.md) · [Independent reproduction](draft_qwen_extraction/test_50/independent_check.txt)

Figure 3 uses all 1,147 test questions at the 50% item budget. Panel A shows the percentage covered by each method among questions with one, two, or at least three marked evidence items. The largest observed gain was on the 454 questions with two marked items. Qwen covered 405 (89.2%), MiniLM 375 (82.6%) and TF-IDF 370 (81.5%). Panel B counts questions on which only Qwen or only the baseline retained all marked evidence in each pair. These descriptive counts include the 18 invalid Qwen replies as failures. Table III gives each method’s count and coverage rate with 95% confidence intervals clustered by annual report and by company. It also shows Qwen’s paired differences from the baselines with 95% and Bonferroni-adjusted 97.5% intervals. [Figure 3](report_figures/qwen_comparison.pdf)

The page-level TF-IDF ranker uses no pretrained neural parameters. Ollama recorded 9.7 billion parameters for Qwen in `model.details.parameter_size`. Summing the element counts of the 101 floating-point initializer tensors in the pinned MiniLM ONNX encoder gives 22,565,376 parameters. The ratio is about 430 to 1. At the 50% item budget, Qwen covered 23 more questions than MiniLM out of 1,147 (+2.0 percentage points). The systems also differ in architecture and training, so these results do not isolate the effect of model size. [Ollama metadata](draft_qwen_extraction/test_50/freeze.json) · [MiniLM revision and checksum](verification/final_runs/test/run.json) · [ONNX encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/blob/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/onnx/model.onnx)

### Figure and table sources

The three vector figures use a shared Matplotlib style adapted to IEEE column widths from Chen Liu’s *figures4papers* scientific-figure-making guide (revision `daa2833`, CC BY-NC 4.0). Blue identifies TF-IDF, red identifies MiniLM and green identifies Qwen. Line patterns and bar hatching distinguish methods in grayscale. The source archive is listed for each display below. The three tables use the report’s native LaTeX `booktabs` formatting. [Shared plotting style](report_figures/paper_style.py) · [Design guide](https://github.com/ChenLiu-1996/figures4papers/tree/daa2833f03878454cb9b6ad3f9ecb68acad36ade/scientific-figure-making) · [Style source licence](https://github.com/ChenLiu-1996/figures4papers/blob/daa2833f03878454cb9b6ad3f9ecb68acad36ade/LICENSE)

| Display | Archived data |
| --- | --- |
| Figure 1 · Budget curves and paired differences | [Scored rankings’ curves](verification/final_results/test/curves.csv), [expected random coverage](verification/final_results/test/expected_item_curves.csv), [fixed-budget estimates and intervals](verification/final_results/test/shared_budgets.csv) |
| Figure 2 · Coverage by evidence count | [Per-question rankings](verification/final_runs/test/rankings.jsonl.gz) |
| Figure 3 · Qwen and the two baselines | [Per-question scores](draft_qwen_extraction/test_50/per_question.csv), [paired totals](draft_qwen_extraction/test_50/results.json) |
| Table I · Budgets at coverage targets | [Test summary](verification/final_results/test/results.json), fields `targets` and `uniform` |
| Table II · Coverage at development-selected budgets | [Transfer estimates](verification/final_results/test/transfer.csv), item-budget rows at the 90% target |
| Table III · Complete coverage and paired differences | [Qwen test summary](draft_qwen_extraction/test_50/results.json), fields `methods` and `cluster_intervals` under `all_queries_end_to_end` |

## Reproduce

Start in the repository root. The notebook and all three plotting scripts can run offline from the supplied archives. The notebook rebuilds Figures 1 and 2. For Figure 3, run `python report_figures/draw_qwen_comparison.py` in the same environment. To recalculate the Qwen statistics from the saved replies, also obtain the pinned test split as described below. No new Qwen calls are needed.

### Jupyter notebook

[Open the executed notebook](reproduce_results.ipynb) to inspect the numerical tables and Figures 1 and 2 from the original experiment. To rebuild them, start Jupyter from the repository root, select a Python kernel with NumPy and Matplotlib, then choose **Restart Kernel and Run All Cells**. The notebook verifies the saved rankings and settings before recomputing the test statistics. Once the environment is available, it runs offline on CPU.

For a new Python 3.12 environment on macOS or Linux:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install "numpy==2.3.5" "matplotlib==3.11.2" jupyterlab ipykernel nbconvert
python -m jupyterlab reproduce_results.ipynb
```

To execute all cells from the terminal and save their outputs in the notebook, run this in the activated environment:

```sh
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 reproduce_results.ipynb
```

Each run creates a new directory under `reproduced/notebook/` with the summary tables, two figure PDFs and Figure 2's plotted values. A successful run matches 2,094 formal result fields and all 606 coverage points in each figure. The notebook displays the paired interval for the 90% item-budget difference, the fixed-budget comparisons and coverage by evidence count. Manual audit judgments are documented in the [worksheet](audit/CASE_REVIEW.md).

### Re-score the Qwen experiment from saved replies

Run the following on macOS or Linux with NumPy and scikit-learn installed. Use a working copy because these commands regenerate the Qwen summary, per-question CSV, excerpts and results page. The commands use the archived replies and frozen rankings and work offline once the data are present. A fresh checkout also needs the pinned FinQA test split saved as `test.json` in the root. The scorer checks its SHA-256. The recorded run used Python 3.14.7, NumPy 2.5.5 and scikit-learn 1.9.1. [Download the raw test split](https://raw.githubusercontent.com/czyssrs/FinQA/0f16e2867befa6840783e58be38c9efb9229d742/dataset/test.json) · [Inference environment and replay notes](draft_qwen_extraction/test_50/README.md)

```sh
python -B draft_qwen_extraction/test_50/score_test.py
python -B draft_qwen_extraction/test_50/independent_check.py
python -B draft_qwen_extraction/test_50/write_report.py
```

To redraw Figure 3 directly from the archived scores, run the command below from the project root. It reads `per_question.csv` and `results.json` in `draft_qwen_extraction/test_50/` and writes a vector PDF. This offline step requires only Python's standard library and Matplotlib. [Plotting script](report_figures/draw_qwen_comparison.py)

```sh
python report_figures/draw_qwen_comparison.py
```

### Command-line reproduction

Run the commands below from the repository root. The formal run used macOS and Python 3.12.16. The summary calculation, Figure 1, and development rankings were independently reproduced on Linux with Python 3.12. The summary also reproduced with Python 3.13. Give each `--out` a new directory. [Independent reproduction record](claude_review/submission_check/clean_environment_check.md)

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r verification/requirements.txt

# 1. Recompute the formal test statistics from the saved rankings
.venv/bin/python -m verification.final_summary \
    --dev verification/final_runs/dev/rankings.jsonl.gz \
    --eval verification/final_runs/test/rankings.jsonl.gz \
    --out reproduced/summary
.venv/bin/python -m verification.compare_final \
    --reference verification/final_results/test/results.json \
    --actual reproduced/summary/results.json     # expect an empty mismatches list

# 2. Rebuild Figures 1 and 2 from the saved summaries and rankings
.venv/bin/python report_figures/draw_budget_coverage.py
.venv/bin/python report_figures/draw_evidence_groups.py

# 3. Rank the development split again from the raw data (about 1 min; downloads the 90 MB model once)
.venv/bin/python verification/rank_items.py dev --out reproduced/runs/dev
.venv/bin/python -m verification.check_rankings --dev-only --runs reproduced/runs --out reproduced/checks
cmp verification/pre_freeze/checks/per_question_dev.csv reproduced/checks/per_question_dev.csv   # no output = identical

# 4. Build the report (requires latexmk and IEEEtran.cls)
mkdir -p build/latex
latexmk -pdf -halt-on-error -outdir=build/latex final_program.tex
```

With the Python dependencies installed, steps 1 and 2 run offline. Step 2 writes `report_figures/budget_coverage.pdf` and `report_figures/evidence_groups.pdf`. Figure 2 also exports its plotted values to `report_figures/evidence_groups_plotted.csv`. Step 4 writes `build/latex/final_program.pdf`. Step 3 downloads the model from Hugging Face and checks its
SHA-256. `rank_items.py` also accepts `train` and `test`; those data files are downloaded from the pinned FinQA commit
and checked against their SHA-256. On the two platforms tested, MiniLM scores differed by up to 5.7 × 10⁻⁷, while all 883 development-question rankings agreed.

## Repository map

| Path | Content |
|---|---|
| `verification/rank_items.py` | Builds the candidate items of each page, scores them with TF-IDF and MiniLM, saves the complete rankings |
| `verification/evidence_audit.py`, `verification/semantic_pilot.py` | Data loading, table-row rendering, TF-IDF, and ONNX inference for MiniLM |
| `verification/final_summary.py` | Entry point for coverage curves, paired differences, bootstrap intervals and the manual audit sample |
| `verification/freeze_settings.json` | Budgets, bootstrap settings, and manual audit sampling rules frozen before the test run |
| `verification/final_runs/` | Saved rankings and run records for the development and test splits, with checksums |
| `verification/final_results/test/` | Formal result tables and the list of 20 questions selected for the manual audit |
| `report_figures/` | Vector PDFs and Python/Matplotlib plotting scripts for Figures 1–3 |
| `audit/CASE_REVIEW.md` | Manual audit worksheet with all 20 confirmed records, page text and item rankings |
| [Evaluation design](EXPERIMENT_DESIGN.md) | Prespecified budgets, resampling and sampling decisions |
| [Qwen test run](draft_qwen_extraction/test_50/README.md) | Frozen selection protocol, raw replies and paired estimates for 1,147 questions |
| [Selection pilot](draft_qwen_extraction/README.md) and [summary pilot](llm_pilot/README.md) | Development examples and shared Python modules used by the test scripts |
| [Independent replication](claude_review/formal_verification/README.md) | Reference implementation, comparison records and additional checks |
| [FinQA licence](third_party/FinQA_LICENSE) | Original copyright and licence notice for the dataset |

## How the evaluation was protected

- The original local history records the freeze of the preprocessing, rankings, budgets and sampling rule at `ee19fa6`. The test split was scored once after that freeze. The rankings and results were archived at `25d93fc`. Those identifiers refer to the development repository. This submission includes the [freeze manifest](verification/final_runs/freeze_manifest.json) and [test manifest](verification/final_results/test_manifest.json) for verification from the files here.
- Pooled statistics that included the public test set had been seen during planning. The report states this.
- A second implementation recomputed the results from the saved rankings. The two implementations agreed on all 1,777 shared fields. [Independent implementation](claude_review/final_analysis/final_analysis.py) · [Comparison record](claude_review/formal_verification/README.md)

## Data and licences

`dev.json` is the FinQA development split, unchanged from commit `0f16e28` of the FinQA repository (MIT License,
Chen et al.). The audit worksheet quotes page text from the FinQA test split. [FinQA copyright notice and MIT licence](third_party/FinQA_LICENSE)

The MiniLM model (Apache-2.0) is
downloaded at run time and is not redistributed here.

## Use of generative AI

OpenAI Codex inspired our initial research topics, each of which underwent a brief exploratory evaluation. The author defined the final research questions and established the evaluation protocols. Beyond the baseline
experiments, the author selected Qwen3.5-9B for the incremental experiment and verified all evaluation procedures prior to testing. Core functions were also manually reviewed to verify that they implemented the intended logic
and produced the expected outputs.

Codex wrote and executed most of the Python code for evidence retrieval, statistical analysis, and visualization, and drafted the initial LaTeX document structure (including the IEEE formatting setup). Claude assisted in
reviewing the experimental design, independently recalculated key statistical metrics from the saved baseline rankings, and contributed to the manuscript text and figures. Gemini provided feedback and suggestions on the final structure and phrasing of the paper.

For the manual audit (Sec.~\ref{sec:manual-audit}), Codex generated the initial case records. The author verified all 20 records and assumes full responsibility for the analysis, interpretations, and final manuscript. This study uses the annotated data and retriever scores released by the authors of FinQA~\cite{finqa,repo}.
