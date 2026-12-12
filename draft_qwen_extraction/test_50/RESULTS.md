# Qwen test results at a 50% item budget

For each of the 1,147 FinQA test questions, each method could select half the items on the source page, rounded down. Missing any item that the FinQA annotators marked as evidence counted as incomplete coverage. The main analysis includes all 1,147 questions and counts invalid Qwen replies as failures. [Paired results by question](per_question.csv)

| Method | Questions with complete coverage | Complete coverage | Marked items retained / total |
|---|---:|---:|---:|
| Qwen3.5-9B | 1,023 / 1,147 | 89.2% | 1,746 / 1,903 |
| TF-IDF | 997 / 1,147 | 86.9% | 1,705 / 1,903 |
| MiniLM | 1,000 / 1,147 | 87.2% | 1,725 / 1,903 |

## Paired differences and uncertainty

Each difference is Qwen's complete coverage minus the baseline's, in percentage points. The primary analysis resampled 278 annual reports. The sensitivity analysis resampled 100 companies. Both analyses used 100,000 bootstrap draws with seed 508 and applied the same cluster weights to all three methods in each draw. The table gives 95% percentile intervals for each comparison and 97.5% intervals with a Bonferroni adjustment for the two comparisons within each grouping.

| Baseline | Only Qwen complete | Only baseline complete | Both complete | Neither complete | Difference (pp) |
|---|---:|---:|---:|---:|---:|
| TF-IDF | 88 | 62 | 935 | 62 | +2.3 |
| MiniLM | 96 | 73 | 927 | 51 | +2.0 |

| Baseline | Annual report 95% | Annual report 97.5% | Company 95% | Company 97.5% |
|---|---:|---:|---:|---:|
| TF-IDF | [-0.3, +5.0] | [-0.7, +5.4] | [-0.4, +5.1] | [-0.7, +5.6] |
| MiniLM | [-0.7, +4.7] | [-1.0, +5.2] | [-0.6, +4.8] | [-1.0, +5.2] |

For Qwen versus TF-IDF, both adjusted intervals include zero, so the direction of the difference remains uncertain. For Qwen versus MiniLM, both adjusted intervals include zero, so the direction of the difference remains uncertain.

## Item ID validity and timing

Qwen's first reply met the prespecified criteria for 1,129 of 1,147 questions. The remaining 18 replies were invalid.
A reply could trigger more than one flag. Counts by flag were `duplicate_id` (14), `finish=length` (4), `invalid_json` (4).
On the same 1,129 questions with valid Qwen replies, complete coverage was 90.6% for Qwen3.5-9B, 86.7% for TF-IDF, and 87.2% for MiniLM.

The 1,147 timed Qwen requests took 67.9 minutes in total, averaging 3.55 seconds per question. The median was 3.41 seconds and the 95th percentile was 5.72 seconds. Both baselines used archived rankings.

## Scope and reproducibility

The baseline test results and Qwen development pilot were already available when the design for this additional evaluation was set. The protocol fixed Qwen's prompt, input order, budget, error handling, and statistical methods before the first test request. This evaluation measures retention of marked evidence on a known page at a 50% item budget. Coverage curves across other budgets, the budget needed to reach 90% coverage, and downstream answer accuracy each require separate evaluation.

[Frozen protocol](freeze.json) · [Protocol SHA-256](freeze.sha256) · [Raw replies](outputs.jsonl) · [Selected excerpts](qwen_excerpts.jsonl) · [Full results with input and output checksums](results.json)
