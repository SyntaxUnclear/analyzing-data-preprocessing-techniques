# Wesley's replication results (paper-compatible track, WSL2 run, 2026-12-05)

Snapshot of five `zeek-repro` runs made on one PC under WSL2 (CPU only, Spark local
mode, Python 3.11.18, PySpark 3.5.8, scikit-learn 1.5.2, seed 42). The live `results/`
folder is ignored by Git, so the files teammates need are copied here.

**Computer:** Wesley Roller's desktop PC. AMD Ryzen 9 9950X3D (16 cores, 32 threads), Windows
with WSL2, 24 GB of memory given to WSL. CPU only, no GPU and no Hadoop cluster.

**Code:** the `zeek_repro` package in `src/` was written by Emmanuel Westra. The helper
scripts in `scripts/` were added for these runs.

## Where the slide numbers come from

- **Slide 7, Wesley's table, the 42 of 53 count and the chart:** `paper_vs_reproduced.csv`.
  Keep the rows where `run` is `zeek22_paper_capped_timed` or `fall22_paper_full` and
  `metric` is `accuracy`, and drop the rows where `comparison_status` is
  `excluded-paper-erratum`. That leaves 53 rows (19 + 34). `gap_pp` is the gap from the paper.
- **Slide 8, recall per class (Fall22 six-class LDA, k = 3):**
  `fall22_paper_full/confusion_matrices/UWF-ZeekDataFall22-Multinomial-lda-k3.json`.
  The 97.85% accuracy and 63.8% macro recall are in `fall22_paper_full/metrics.csv`.
- **Slide 8 notes, timestamp-only check:** `python scripts/timestamp_check.py`.
- Kaitlin's corrected-protocol numbers on slide 7 are from her own runs and are not in this folder.

## Runs

| Folder | Dataset | Protocol | Sample | Fits per model | Run id |
|---|---|---|---|---|---|
| `zeek22_paper_capped_timed` | UWF-ZeekData22 | paper-compatible | 100,000 rows per class | warm-up + 3 timed | `20261205T223553Z` |
| `fall22_paper_full` | UWF-ZeekDataFall22 | paper-compatible | all 700,340 rows | 1 | `20261205T205643Z` |
| `fall22_paper_capped_timed` | UWF-ZeekDataFall22 | paper-compatible | 100,000 rows per class | warm-up + 3 timed | `20261205T224707Z` |
| `zeek22_corrected_capped` | UWF-ZeekData22 | corrected | 100,000 rows per class | 1 | `20261205T180524Z` |
| `fall22_corrected_capped` | UWF-ZeekDataFall22 | corrected | 100,000 rows per class | 1 | `20261205T182939Z` |

The slides use `zeek22_paper_capped_timed` and `fall22_paper_full` for the
published-vs-reproduced comparison.

## Start here

- `paper_vs_reproduced.csv`: every published metric next to the reproduced value, for
  all five runs (912 rows). Columns: paper value, reproduced value, gap in percentage
  points, attack recall, macro recall, collapse flag.
- `<run>/SUMMARY.md`: the repo's own audit for that run.
- `<run>/figures/*.png`: accuracy, variance and timing plots.
- `<run>/confusion_matrices/*.json`: per-class precision, recall and counts.

## Headline numbers (accuracy, paper-compatible protocol)

53 published accuracy values have a reproduced counterpart: 19 for UWF-ZeekData22
(Tables 5, 6, 8) and 34 for UWF-ZeekDataFall22 (Tables 11, 13). Table 10 is excluded
because it duplicates Table 8.

- 42 of 53 are within 1 percentage point of the paper (14 of 19 and 28 of 34).
- Target row (Table 5, Reconnaissance vs. benign, minimal preprocessing):
  paper 99.93%, reproduced 100.00%.
- All 11 gaps above 1 point are PCA results. Minimal and LDA results are all within
  0.84 points.
- Fall22 multinomial LDA on full data: k = 1 89.33% (paper 89.44%), k = 2 96.67%
  (96.68%), k = 3 97.85% (97.83%).

## Findings worth presenting

1. **Sample size changed the Fall22 result.** With classes capped at 100,000 rows the
   nine Fall22 multinomial rows were 4.39 points from the paper on average. On the
   full data they are 0.94 points away.
2. **High accuracy hides undetected tactics.** The full-data Fall22 six-class LDA model
   (k = 3, 97.85% accuracy) has 0% recall on Defense Evasion (0 of 894 test rows) and
   Privilege Escalation (0 of 905). Macro recall is 63.8%.
3. **The 89% at k = 1 is class share.** That model predicts only benign and Resource
   Development, which are 89.33% of the test set.
4. **AUROC disagrees on 10 results.** The paper reports 50 to 79% where the
   reproduction gives 94 to 100%.
5. **No LDA training-time advantage at this scale.** Median SVM training time on
   ZeekData22 Reconnaissance: 1.94 s minimal, 1.89 to 2.10 s PCA, 2.29 s LDA. Fits this
   short are dominated by fixed overhead, so this is a weak test of the paper's claim.
6. **Corrected protocol.** Reconnaissance with minimal preprocessing is still 100.00%
   with ID and IP columns dropped and transforms fitted on training data only.
   ZeekData22 multinomial with PCA k = 5 drops to 45.86%.

7. **The timestamp alone separates benign from attack traffic.** In both datasets all
   benign records come before all attack records (a 24-day gap in UWF-ZeekData22, a
   234-day gap in UWF-ZeekDataFall22), and no weekly file contains both. The paper keeps
   `ts` and `datetime` as features. A scikit-learn linear SVM given only the timestamp
   scores 100.00% on all seven binary tasks; with the timestamp removed it scores 96.44%
   to 99.93%. Rerun with `python scripts/timestamp_check.py` (a diagnostic on up to
   100,000 rows per class, not a Spark run).

## Limits

- CPU only. The paper's GPU and Hadoop/MapReduce timings are not reproduced.
- ZeekData22 uses our own 100,000-rows-per-class sample; the paper never published
  which rows it kept.
- One seed. The Spark runs keep the timestamp features, as the paper does; only the
  scikit-learn diagnostic removes them.
- `manifest_slim.json` omits the per-column string index label lists (the full
  manifests are up to 143 MB).

## Rerunning

See `scripts/README.md`.
