# FinQA retrieval budgets and evidence coverage · Pretest experimental design

Drafted on 2026-12-06 and finalized on 2026-12-08 with three revisions approved by the project lead. The budget thresholds come from the development set. The intervals below come from the development rehearsal. The formal test uses the scoring and aggregation programs in the frozen commit. [Final report](final_program.pdf) · [Experiment settings](verification/freeze_settings.json) · [Freeze manifest](verification/final_runs/freeze_manifest.json)

## What each of the three outcomes measures

| Outcome | Calculation on the test set | Interpretation |
|---|---|---|
| **Primary outcome (B90)** | Find the smallest item budget at which the test coverage curve reaches at least 90% of questions. Report B90 for each method and the paired budget difference (MiniLM minus TF-IDF). Recompute the crossing in every bootstrap replicate. | This measures the cost of reaching the target on these questions. A positive difference means TF-IDF requires a smaller share of the page. |
| **Transfer of development budgets** | Apply each method's development budget from the table below. Keep it fixed on the test set and in every replicate. Report the success count, denominator, coverage, differences from the target and from observed development coverage, and intervals. | This measures how well a budget selected in advance works on another set of questions. The intervals are conditional on those budgets. |
| **Differences at equal budgets** | Compute coverage differences (TF-IDF minus MiniLM) at 25%, 50%, and 75%. Also report exploratory differences between the hybrid ranking and each individual method, subtracting the individual method's coverage from the hybrid's. | This compares how often methods retain all evidence at the same nominal cost. The three budgets represent tight, moderate, and generous allowances. |

Test B90 is a retrospective description. The transfer analysis always uses development thresholds. Both types of difference are in percentage points. The budget difference refers to the share of a page and the coverage difference to the share of questions. All three outcomes use rankings saved from a single test scoring run.

## How budgets are determined

The automatic score counts a question as a success only if the retained prefix contains the exact IDs of all items marked as evidence by the FinQA annotators. Each question has equal weight. Let N be the number of items on the page, r the rank of the last marked item, S the cumulative number of content tokens in the first r items, and T the total number of content tokens on the page. On an integer percentage grid, the minimum item budget for this question is `ceil(100r/N)` and the minimum token budget is `ceil(100S/T)`. An item budget b retains `floor(bN/100)` items. A token budget retains the longest prefix of whole items that fits. If the first item exceeds the budget, the prefix is empty.

| Choice | Rationale and intended use |
|---|---|
| Primary target of 90% with sensitivity analyses at 80% and 95% | This follows the proposal. The 90% target requires complete coverage for at least nine out of ten questions while limiting the influence of a few questions with evidence near the end of the ranking. The 80% and 95% targets double and halve the allowable miss rate, respectively, to test whether the methods change rank. These research targets give no coverage guarantee for new questions or individual subgroups. |
| 0–100% in steps of 1 percentage point | As in the pilot plots, use the first integer point that meets the target. Rounding up adds less than 1 percentage point to the continuous budget and avoids interpolation between indivisible evidence items. |
| Threshold selection using only the 883 development questions | The 80%, 90%, and 95% targets require complete coverage for at least 707, 795, and 839 questions, respectively. Sort the question-level minimum budgets in ascending order and take the values at those ranks. Use training data to examine variation across splits. |
| Items as the primary unit and tokens for sensitivity analysis | Table rows and sentences vary in length. Use the pinned MiniLM tokenizer to count the full rendered text, including repeated table headers, with padding, truncation, and additional special tokens disabled. Report the nominal budget alongside the mean fraction of page tokens actually retained across questions. |

### Budgets selected on the development set

All budgets are percentages, listed in order of the 80 / 90 / 95% coverage targets. To verify the first crossing, the last column gives the number of completely covered questions one integer step below the item B90 and at B90.

| Method | Item B80 / B90 / B95 | Token B80 / B90 / B95 | One step below item B90 → first crossing |
|---|---|---|---|
| TF-IDF | 29 / 50 / 77 | 34 / 58 / 81 | 791 → 796 |
| Frozen MiniLM | 33 / 56 / 70 | 39 / 63 / 77 | 792 → 796 |
| Hybrid ranking (exploratory) | 28 / 48 / 64 | 33 / 53 / 74 | 794 → 797 |
| Archived FinQA retriever | 15 / 28 / 53 | 18 / 35 / 58 | 793 → 797 |
| TF-IDF page centroid | 65 / 77 / 88 | 73 / 85 / 91 | 793 → 797 |
| Uniform random selection (analytical expectation) | 90 / 97 / 100 | — | 794.38 → 808.86 (expected counts) |

For example, TF-IDF retains all evidence for 791 questions at a 49% item budget and 796 at 50%. Its 50% item budget and 58% token budget each retain about 55.1% of page tokens on average. The random baseline averages `C(k,m)/C(N,m)` across questions, where m is the number of marked items and k is the number drawn. Its 90% threshold is an expected count of 794.7 questions. Under a token limit, k varies with item length and order, so the analytical baseline applies only to item budgets.

## Paired bootstrap

| Parameter or procedure | Rationale and expected effect |
|---|---|
| Clusters defined by annual report (company and year) | Questions from the same page or annual report may be correlated. Draw K times with replacement from K equally likely annual reports. Include all questions from a report each time it is drawn. Divide by the total number of questions drawn in that replicate to retain equal question weights. The development set has K = 224. Determine K for the test set from the data. |
| Paired resampling | Sort annual report IDs in a fixed order and use the same report weights for every method and budget in each replicate. Compute the difference between methods within each replicate, then form an interval for those differences. |
| NumPy PCG64 with seed 508 | Reuse the seed from the earlier independent calculation to facilitate comparison with previous results. The seed determines only the random sequence. Claude's independent reference and the hash string for case sampling use 507. |
| 100,000 replicates in batches of 512 | Across six development budget points, the largest absolute difference in interval endpoints between the two implementations fell from 0.107 percentage points at 10,000 replicates to 0.024 at 100,000. More replicates improve simulation precision. Statistical precision still depends on the independent clusters and the distribution of questions. The batch size of 512 controls memory use only. |
| Two-sided 95% percentile intervals | The direction of the difference can vary with the budget. Take the 2.5% and 97.5% quantiles of the replicate statistics. Use linear quantiles for coverage and coverage differences. Use the inverse empirical distribution for integer B90 values and paired budget differences to keep them on the grid. |

All intervals are pointwise. The 95% level follows the proposal. Discrete budgets and the number of clusters may affect actual interval coverage. The plots show intervals for each method's coverage at the three common budgets. The random baseline appears only as its analytical expectation curve. Report all three points and use exploratory comparisons to describe changes. For each method, provide intervals clustered by annual report and by company for B90, transfer coverage at the fixed development budget, and coverage at the three common budgets. Company resampling keeps all years for each company together. Method comparisons use paired annual report resampling as the primary analysis and company resampling as a sensitivity analysis.

The difference in the transfer table is evaluation coverage minus development coverage, in percentage points. At each clustering level (annual report and company), compute a bootstrap SE for each sample and combine them as `sqrt(SE_eval² + SE_dev²)`. The 95% interval is the difference plus or minus the standard normal 97.5% quantile (about 1.96) times the combined SE. This approximation assumes zero covariance across splits. When annual reports or companies appear in both splits, the accuracy of the interval depends on the actual correlation. If an interval includes zero, the observed difference is consistent with sampling variation and does not establish that the split or the threshold rule caused it.

### Development rehearsal

With 100,000 paired resamples of 224 annual reports, item B90 was 50% [45%, 58%] for TF-IDF and 56% [50%, 61%] for MiniLM. The budget difference was +6 percentage points [−2, +10]. Token B90 was 58% and 63%, respectively, a difference of +5 percentage points [−2, +12]. At the common 50% item budget, the coverage difference was +1.93 percentage points [−0.48, +4.32]. All three difference intervals crossed zero. At the development item B95, the ranking reversed. MiniLM needed 70% and TF-IDF needed 77%. [Coverage differences from both implementations](verification/pre_freeze/paired_bootstrap_dev.csv) · [Resampling code](verification/paired_bootstrap.py)

## Expected outcomes and responses to deviations

| Possible outcome | Rationale and planned response |
|---|---|
| A fixed budget falls short of the test target | TF-IDF at a 50% budget covered only 87.4% of training questions. Report the gap from the target, the success count, and the interval. Group questions by the number of marked items (1, 2, or 3+). Compare within-group coverage and group shares. If needed, reweight to the development group shares for a descriptive comparison. Retain the original threshold and report the test set's own B90 separately. |
| The lead reverses, or intervals cross zero or are wide | Training and development results suggest TF-IDF may lead at tight budgets and MiniLM at generous ones. The direction varies at intermediate budgets. Report every planned point, difference, and interval width. Include counts of questions and annual reports for small groups. Examine company-level resampling. If an interval crosses zero, describe the direction as uncertain. |
| The hybrid ranking yields small gains, or many questions requiring multiple items still lack complete evidence | Among missed evidence items, calculate the proportions with zero TF-IDF scores and with tied scores. In the manual audit of the 20 prespecified cases, examine years, units, table labels, and alternative evidence. Report the automatic score using exact IDs unchanged. Develop any improvements to the model or budget rule on training and development data, then validate them on independent data. |
| Recalculations disagree or simulated endpoints vary | First inspect input hashes, candidate order, integer rounding, cluster assignments, and replicate denominators. In the development rehearsal, use Claude's proposed endpoint tolerance of 0.11 × reference SE so that it scales with statistical variability. Retain the SE tolerance of 0.03 percentage points. Both tolerances serve only to diagnose simulation differences between implementations. For discrete B90, examine coverage counts at adjacent grid points separately. Record discrepancies and retain the prespecified seed and replicate count. Reduce the batch size if memory is limited. |
| Archived scores or marked evidence items are missing | Verify versions and IDs. Mark the archived reference as unavailable if its scores cannot be fully verified. For invalid evidence annotations, list question IDs, reasons, and the valid denominator separately. Also report results across all questions counting these cases as failures. Document any implementation corrections and affected results. |

## Verification and formal testing

In an environment with the pinned dependencies, run the following command from the repository root and write to a new directory. It reads only the development archive. Inspect `dev.development_budgets_pct`, `dev.primary_item_budget_intervals`, and `dev.primary_token_budget_intervals` in `summary.json`. If thresholds differ from the settings, the program lists the discrepancies and exits with a nonzero status.

```sh
python -m verification.check_rankings --dev-only --runs verification/pre_freeze --out reproduced/design_check
```

The formal comparison includes the exploratory hybrid ranking. This round omits MiniLM fine-tuning to allow time for one formal scoring run, resampling at both clustering levels, and the manual audit. Question-dependent budgets were piloted only on the training and development sets. The formal comparison uses fixed budgets pending validation of how to match actual mean costs and handle zero scores. The individual TF-IDF results include bounds for tie handling and the expectation under random tie-breaking. Paired comparisons use frozen rankings. The project lead confirmed the scope of testing on 12/8. All subsequent figures, tables, resampling, and case selection use rankings saved from the single formal scoring run. The report discloses that planning involved aggregate statistics that included the test set, companies overlap across splits, and exploration of training and development data informed the hybrid ranking and common budget points.
