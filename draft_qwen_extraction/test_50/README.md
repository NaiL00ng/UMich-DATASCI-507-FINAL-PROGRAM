# Qwen test evaluation

The evaluation covered all 1,147 FinQA test questions. Page 2 of the [final report](../../final_program.pdf) describes the frozen protocol. On page 4, [Figure 3](../../report_figures/qwen_comparison.pdf) shows coverage by evidence count and the number of questions on which the methods disagreed. Table III gives complete coverage for each method, Qwen's paired differences from the two baselines, and confidence intervals clustered by annual report and by company. [Detailed results](RESULTS.md) · [Paired results by question](per_question.csv) · [Independent reproduction record](independent_check.txt)

## Study design

This additional evaluation compared Qwen, TF-IDF, and MiniLM on 1,147 FinQA test questions. Each method selected half the items on the known source page, rounded down. Complete coverage required every original item that FinQA annotators marked as evidence. Both paired differences are Qwen's coverage minus the baseline's, in percentage points. The [20-question development pilot](../README.md) and baseline test results were already available when the protocol was frozen.

## Frozen protocol and scoring

The protocol was frozen on 2026-12-11 before the first Qwen test request. It retained the development pilot's prompt, model, decoding settings, and item order. For each question, numbering started at 1 and covered all text items followed by all table rows, including the header. The messages contained only task instructions, the question, the item budget, and the numbered source text. Qwen returned the selected IDs in one array.

The [frozen protocol](freeze.json) records the system message, user prompt template, model digest, and inference settings. The local model was `qwen3.5:9b` with temperature 0, seed 508, a 4,096-token context window, and a maximum output of 512 tokens. Thinking and streaming were disabled. For each record in [the test inputs](inputs.jsonl), the [request builder](../run_selection.py) constructs the exact user message with `user_message(row)` and the JSON schema with `schema(k, n)`, where `k` is the budget and `n` is the number of items on the page. The [test runner](run_test.py) combines these with the system message and inference settings. [Protocol SHA-256](freeze.sha256)

The model's tokenizer measured each full prompt before inference. The sizing rule reserved 64 tokens for the chat template and 512 for output, starting at 4,096 tokens and doubling the context window as needed. All 1,147 questions fit within 4,096 tokens. Expected prompt lengths ranged from 331 to 3,480 tokens. For every reply, the runner compared Ollama's reported input length with the length expected for the full prompt.

The runner logged each attempt before sending the request and saved each raw reply as it arrived. Each question had one attempt. A valid reply required a normal stop, an exact match to the expected prompt length, and exactly the budgeted number of distinct integer IDs within range. Missing and invalid replies scored zero in the end-to-end analysis. The paired analysis also reports results restricted to questions with valid Qwen replies.

The primary analysis clustered by annual report and the sensitivity analysis by company. Each used 100,000 bootstrap draws with replacement, starting with seed 508. Each draw applied the same cluster weights to all three methods and calculated coverage and differences with equal weight per question. The results include individual 95% percentile intervals and Bonferroni-adjusted 97.5% intervals for the two comparisons within each grouping. These intervals quantify uncertainty in this benchmark sample.

## Reproduce from saved replies

Save the [pinned FinQA test split](https://raw.githubusercontent.com/czyssrs/FinQA/0f16e2867befa6840783e58be38c9efb9229d742/dataset/test.json) as `test.json` in the repository root. On macOS or Linux, use a Python environment with NumPy and scikit-learn. Run the following commands from the repository root in a working copy. They regenerate the per-question table, excerpts, summary, and results page from saved replies, verify the results independently, and require no Ollama calls.

The original environment used Python 3.14.7, NumPy 2.5.5, scikit-learn 1.9.1, and tokenizers 0.23.3. Inference ran on macOS with Ollama 0.40.21, the MLX runner, and local NVFP4 model weights.

```sh
python -B draft_qwen_extraction/test_50/score_test.py
python -B draft_qwen_extraction/test_50/independent_check.py
python -B draft_qwen_extraction/test_50/write_report.py
```

The original inference run used `run_test.py freeze` to create the protocol and `run_test.py run` to process questions sequentially. The runner refuses to freeze an existing protocol again. It resumes from the SQLite records in this directory and exports the raw replies from those records at completion. The three commands above perform only offline scoring, independent verification, and report generation.
