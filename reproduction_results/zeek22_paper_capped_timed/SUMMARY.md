# Reproduction audit

## Verdict

Matched 15 valid accuracy rows. Median absolute error is 0.14 percentage points and mean absolute error is 0.41 percentage points.

- Within 1 pp: 80.0%
- Within 3 pp: 100.0%
- Within 5 pp: 100.0%

### Accuracy by method and task

| Dataset | Method | Task | N | Median error (pp) | Mean error (pp) |
|---|---|---|---:|---:|---:|
| UWF-ZeekData22 | lda | Discovery | 1 | 0.02 | 0.02 |
| UWF-ZeekData22 | lda | Multinomial | 1 | 0.21 | 0.21 |
| UWF-ZeekData22 | lda | Reconnaissance | 1 | 0.01 | 0.01 |
| UWF-ZeekData22 | minimal | Discovery | 1 | 0.00 | 0.00 |
| UWF-ZeekData22 | minimal | Multinomial | 1 | 0.04 | 0.04 |
| UWF-ZeekData22 | minimal | Reconnaissance | 1 | 0.07 | 0.07 |
| UWF-ZeekData22 | pca | Discovery | 4 | 0.15 | 0.54 |
| UWF-ZeekData22 | pca | Multinomial | 1 | 0.40 | 0.40 |
| UWF-ZeekData22 | pca | Reconnaissance | 4 | 0.91 | 0.81 |

## Variance comparison

| Dataset | Method | N | Median error (pp) | Mean error (pp) |
|---|---|---:|---:|---:|
| UWF-ZeekData22 | lda | 6 | 0.00 | 0.27 |
| UWF-ZeekData22 | pca | 54 | 1.99 | 2.06 |

## Local timing ranks

Ranks are based only on this run's median seconds; absolute deltas against the paper are not scored.

| Dataset | Task | Phase | Fastest to slowest |
|---|---|---|---|
| UWF-ZeekData22 | Discovery | preprocessing_seconds | pca (4.362s) → minimal (4.877s) → lda (5.564s) |
| UWF-ZeekData22 | Discovery | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.880s) → lda (2.430s) |
| UWF-ZeekData22 | Discovery | training_seconds | pca (2.454s) → lda (2.710s) → minimal (2.981s) |
| UWF-ZeekData22 | Discovery | prediction_seconds | lda (0.170s) → pca (0.178s) → minimal (0.183s) |
| UWF-ZeekData22 | Discovery | metric_seconds | minimal (0.000s) → lda (0.000s) → pca (0.000s) |
| UWF-ZeekData22 | Multinomial | preprocessing_seconds | minimal (3.849s) → pca (4.293s) → lda (6.587s) |
| UWF-ZeekData22 | Multinomial | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.918s) → lda (3.277s) |
| UWF-ZeekData22 | Multinomial | training_seconds | minimal (7.882s) → pca (8.432s) → lda (13.170s) |
| UWF-ZeekData22 | Multinomial | prediction_seconds | pca (0.905s) → lda (0.918s) → minimal (0.997s) |
| UWF-ZeekData22 | Multinomial | metric_seconds | lda (0.000s) → pca (0.000s) → minimal (0.000s) |
| UWF-ZeekData22 | Reconnaissance | preprocessing_seconds | pca (3.789s) → minimal (6.434s) → lda (6.443s) |
| UWF-ZeekData22 | Reconnaissance | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.870s) → lda (3.857s) |
| UWF-ZeekData22 | Reconnaissance | training_seconds | minimal (1.937s) → pca (1.969s) → lda (2.285s) |
| UWF-ZeekData22 | Reconnaissance | prediction_seconds | lda (0.157s) → pca (0.166s) → minimal (0.173s) |
| UWF-ZeekData22 | Reconnaissance | metric_seconds | minimal (0.000s) → lda (0.000s) → pca (0.000s) |

## Protocol

- Method: paper-compatible
- Profile: development
- Protocol version: 2
- Split strategy: paper-seeded
- Preprocessing fit scope: train+test
- Feature policy: legacy-ordinal
- SVM: maxIter=10, threshold=1e-05
- Minimal scaling: scaled
- Execution: local Spark on CPU; GPU and MapReduce values are not measured.

## Collapsed classifiers

- UWF-ZeekData22 / Multinomial / pca k=2: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / pca k=3: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / pca k=5: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / lda k=1: zero predictions or recall for supported labels: 2.0

Collapsed rows are retained for auditability and must not be treated as ordinary aggregate performance.

## Published errata and ambiguities

- Table 10 appears to duplicate Table 8 and is excluded from scoring.
- Table 6 Reconnaissance PCA k=5 reports an impossible F1 value and that cell is excluded.
- The methods mention PCA k=11, while the result tables stop at k=10.
- The text says Fall22 LDA tested k=1-4, while Table 13 includes k=5.
- The paper describes 0-1 scaling but gives the z-score equation used by Spark StandardScaler.
- Figure 9 and the Figure 10 discussion contain dataset-name caption inconsistencies.

## Timing limitations

Published seconds are retained as context only. Absolute timing deltas are not scored because the hardware, sample sizes, Spark topology, and timing boundaries differ.

## Artifacts

- Paper reference version: 1
- `paper_comparison.csv` contains every transcribed reference cell and its comparability status.
- `model_diagnostics.jsonl` contains convergence evidence when produced by a version 2 run.
