# Selecting evidence from a full annual report page with Qwen

In the development pilot on 2026-12-11, Qwen, TF-IDF, and MiniLM each selected half the items on the source page for the same 20 questions. Qwen and TF-IDF each retained every item the FinQA annotators marked as evidence for 18 questions. MiniLM did so for 16. Qwen and TF-IDF missed the same marked item on case 03. Each achieved complete coverage on one question the other missed. [Per-question comparison](case_comparison.md)

## Design

The pilot reused the 20 questions from 20 different annual reports in the [previous development pilot](../llm_pilot/README.md). The original sample divided the 883 development questions into four groups by the combined length of the two baseline excerpts and selected five questions per group. Each sentence and each table row, including the header, counted as one candidate item. For a page with `n` items, each method selected `floor(n/2)` items. The budget ranged from 3 to 33 items per question.

Each question went to the local Ollama instance in a separate request. Qwen received the question and the full page. Items appeared in the frozen order, with all sentences first and table rows last. The model saw each item's original text and a numeric ID starting at 1. The prompt requested an array of integer IDs in decreasing order of relevance. A JSON schema specified the length, range, and uniqueness constraints. Python independently verified that generation stopped normally and that the array contained exactly the required number of distinct IDs within range. It then retrieved the original text by ID. Invalid replies counted as failures in end-to-end complete coverage. The analysis also reported results for valid replies alone.

The local model was `qwen3.5:9b` with temperature 0, seed 508, thinking disabled, a 4,096-token context window, and a maximum output of 512 tokens. [Run settings](protocol.json) · [Model version](model.json) · [Full model inputs and ID mapping](inputs.jsonl)

The baselines used the top half of each [frozen development ranking](../verification/final_runs/dev/rankings.jsonl.gz). All 40 baseline excerpts matched the earlier archive by question, item ID, and order. Complete coverage required the excerpt to contain every item ID marked as evidence for that question. Counting marked items separately for each question gave 34 items in total.

## Results

| Method | Questions with complete coverage | Marked items retained |
|---|---:|---:|
| Qwen | 18/20 (90%) | 32/34 (94.1%) |
| TF-IDF | 18/20 (90%) | 31/34 (91.2%) |
| MiniLM | 16/20 (80%) | 29/34 (85.3%) |

**Qwen versus TF-IDF.** Only Qwen achieved complete coverage on case 08 (ABMD), and only TF-IDF did so on case 04 (PM). Both covered 17 questions, and both missed evidence on case 03 (UA).

**Qwen versus MiniLM.** Only Qwen achieved complete coverage on cases 01 (ETR), 05 (LKQ), and 15 (ADBE). Only MiniLM did so on case 04 (PM). Both covered 15 questions, and both missed evidence on case 03 (UA).

On case 08, Qwen and MiniLM retained the operating lease payment rows for 2007 and 2008 (1,703 and 1,371, respectively). TF-IDF missed both rows. Case 04 asked for the five-year stock return through 2018. Qwen retained the 2013 starting value of 100.00 but missed the 2018 ending value of 96.50. Both baselines selected both rows.

On case 01 (ETR), Qwen also retained `text_4`, which MiniLM missed. All three excerpts contained both amounts needed to calculate the percentage increase. This example shows why the specific items behind a difference in the automatic score matter. [Items retained and missed by each method](case_comparison.csv) · [Qwen's selected excerpts](qwen_excerpts.jsonl)

## Item ID validity and timing

All 20 requests ended normally and returned the required number of distinct integer IDs within range on the first reply (20/20). Actual inputs ranged from 949 to 3,181 tokens. The 20 sequential requests took 76.23 seconds in total, with a mean of 3.81 seconds, a median of 3.58 seconds, and a range of 1.57–7.61 seconds. Timings included model loading, input processing, and generation. The first request took 6.47 seconds, of which Ollama attributed 2.92 seconds to loading the model. Only Qwen was timed because the baselines used archived rankings. [Raw replies and request timings](outputs.jsonl) · [Full summary](summary.json)

The pilot covered 20 development questions sampled by excerpt length, one item budget, and one input order. Each question represents 5 percentage points of complete coverage. The subsequent evaluation used the same budget on all 1,147 test questions. Table III of the final report gives the paired differences and cluster bootstrap intervals. [Full test results](test_50/RESULTS.md) · [Final report](../final_program.pdf)

## Reproduce from the repository root

The following command uses only the Python standard library to rebuild the per-question tables, summary, and Qwen excerpts from the saved replies.

```sh
python3 -B draft_qwen_extraction/score.py
```

To repeat inference, use a Python environment with the project dependencies and the same local Ollama model version. These commands save the new run in a separate directory and resume from any existing sequence of consecutive records. A full run makes 20 model calls.

```sh
python -B draft_qwen_extraction/run_selection.py --out reproduced/qwen-selection-dev-replay
python -B draft_qwen_extraction/score.py --folder reproduced/qwen-selection-dev-replay
```
