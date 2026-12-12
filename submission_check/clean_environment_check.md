# Reproduction in a clean environment

Claude, 2026-12-10 at 22:00 (Detroit time). I added the LaTeX compilation results at 23:10 and the rerun of the merged draft on 2026-12-11 at 12:45 (see the final section).

**All main README commands ran successfully on a fresh Linux machine, and the results agreed with the archives.** Codex used macOS for the formal run. The Linux machine had no prior project state beyond the pinned dependencies.

## Environment

- Linux x86-64, Python 3.12.3, new virtual environment.
- `pip install -r verification/requirements.txt` took about 10 seconds and installed exactly the listed versions (numpy 2.3.5, scipy 1.16.3, scikit-learn 1.7.2, matplotlib 3.11.2, onnxruntime 1.32.0, tokenizers 0.23.3).
- I used the Git-tracked files from the project working directory as of 2026-12-10 at 21:00. I did not open `test.json` or regenerate test rankings.

## Results

| Step | Command | Runtime | Result |
|---|---|---|---|
| 1 | `python -m verification.final_summary --dev … --eval … --out …` | 10 seconds | Against `verification/final_results/test/`, `compare_final` examined 2,094 fields with 0 mismatches. The largest absolute difference was 1.8 × 10⁻¹⁵. Of the 6 output files, 4 were byte-identical. Across `results.json` and `transfer.csv`, 69 floating-point values differed in the last digits. |
| 1 (Python 3.13.18) | Same as above | 10 seconds | Again, 2,094 fields and 0 mismatches. |
| 2 | `python report_figures/draw_budget_coverage.py` | 2 seconds | The regenerated Figure 1 and the project PDF matched pixel for pixel when rendered at 110 dpi. |
| 3a | `python verification/rank_items.py dev --out reproduced/runs/dev` | 68 seconds (including the 90 MB model download) | Candidate IDs, token counts, evidence positions, and all five rankings matched the frozen archive for all 883 questions. The maximum difference in MiniLM scores was 5.7 × 10⁻⁷. All other scores matched bit for bit. |
| 3b | `python -m verification.check_rankings --dev-only --runs reproduced/runs --out …` | 5 seconds | There were 0 deterministic mismatches. Both `per_question_dev.csv` and `audit_dryrun_dev.csv` were byte-identical to the archived files. |
| 4 | `latexmk -pdf -outdir=build/latex final_program.tex` (22:51 draft) | A few seconds | All 3 pages matched the text of the project PDF page by page. I used TeX Live 2023 with IEEEtran V1.8b. Codex used TeX Live 2026. |

I used `compare_rank_archives.py` for the comparison in step 3a.

## Two points to mention in the README

- **Ranking archive hashes vary across machines.** The newly generated development archive had SHA-256 `1ad6a8c29b438c7a…` and the frozen archive had `720faf4797f46da2…`. The difference arose from the last digits of MiniLM float32 scores. Rankings were identical. The README should direct readers to compare rankings or per-question tables because compressed archive hashes vary.
- **The hashes of `results.json` and `transfer.csv` also vary across machines.** Use `compare_final` to assess agreement.

## Steps outside this reproduction

- Regenerating training rankings (requires downloading the 78 MB `train.json` file).
- Regenerating test rankings (I do not open `test.json`).
- Older proposal-stage commands in the README. Among these, `evidence_audit.py` reads `test.json`.

## 2026-12-11 update on the merged draft (saved at 12:20)

I used the same Linux environment (Python 3.12.3, pinned dependencies, TeX Live 2023) with files from the working directory at 12:35.

| Step | Command | Result |
|---|---|---|
| 1 | `python -m verification.final_summary --dev … --eval … --out …` followed by `compare_final` | 2,094 fields and 0 mismatches. |
| 2 | `python report_figures/draw_budget_coverage.py` (version revised on 12/11) | The regenerated Figure 1 and the project PDF matched pixel for pixel when rendered at 110 dpi. |
| 2 | `python report_figures/draw_evidence_groups.py` | The regenerated Figure 2 also matched pixel for pixel. The output file `evidence_groups_plotted.csv` was byte-identical to the project copy. |
| 4 | `latexmk -pdf -halt-on-error -outdir=build/latex final_program.tex` | The text on each of the 4 pages matched the project's 12:20 PDF. |

I skipped step 3 (regenerating development rankings from raw data) in this rerun because the ranking code had been unchanged since 12/10. I still did not open `test.json`.
