# Reproduction audit

## Verdict

Matched 13 valid accuracy rows. Median absolute error is 0.15 percentage points and mean absolute error is 0.68 percentage points.

- Within 1 pp: 69.2%
- Within 3 pp: 100.0%
- Within 5 pp: 100.0%

### Accuracy by method and task

| Dataset | Method | Task | N | Median error (pp) | Mean error (pp) |
|---|---|---|---:|---:|---:|
| UWF-ZeekData22 | lda | Discovery | 1 | 0.02 | 0.02 |
| UWF-ZeekData22 | lda | Reconnaissance | 1 | 1.62 | 1.62 |
| UWF-ZeekData22 | minimal | Discovery | 1 | 0.01 | 0.01 |
| UWF-ZeekData22 | minimal | Multinomial | 1 | 0.90 | 0.90 |
| UWF-ZeekData22 | minimal | Reconnaissance | 1 | 0.07 | 0.07 |
| UWF-ZeekData22 | pca | Discovery | 4 | 0.07 | 0.08 |
| UWF-ZeekData22 | pca | Reconnaissance | 4 | 1.62 | 1.47 |

## Variance comparison

| Dataset | Method | N | Median error (pp) | Mean error (pp) |
|---|---|---:|---:|---:|
| UWF-ZeekData22 | lda | 4 | 0.00 | 0.00 |
| UWF-ZeekData22 | pca | 52 | 7.56 | 10.65 |

## Local timing ranks

Ranks are based only on this run's median seconds; absolute deltas against the paper are not scored.

| Dataset | Task | Phase | Fastest to slowest |
|---|---|---|---|
| UWF-ZeekData22 | Discovery | preprocessing_seconds | pca (2.763s) → minimal (3.664s) → lda (3.891s) |
| UWF-ZeekData22 | Discovery | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.386s) → lda (2.106s) |
| UWF-ZeekData22 | Discovery | training_seconds | minimal (4.471s) → pca (10.080s) → lda (11.341s) |
| UWF-ZeekData22 | Discovery | prediction_seconds | pca (0.109s) → lda (0.114s) → minimal (0.223s) |
| UWF-ZeekData22 | Discovery | metric_seconds | pca (0.273s) → lda (0.277s) → minimal (0.904s) |
| UWF-ZeekData22 | Multinomial | preprocessing_seconds | pca (2.861s) → lda (5.214s) → minimal (6.296s) |
| UWF-ZeekData22 | Multinomial | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.384s) → lda (2.758s) |
| UWF-ZeekData22 | Multinomial | training_seconds | minimal (16.613s) → pca (24.866s) → lda (25.117s) |
| UWF-ZeekData22 | Multinomial | prediction_seconds | pca (0.797s) → lda (0.860s) → minimal (2.521s) |
| UWF-ZeekData22 | Multinomial | metric_seconds | pca (0.638s) → lda (0.700s) → minimal (0.796s) |
| UWF-ZeekData22 | Reconnaissance | preprocessing_seconds | pca (2.940s) → lda (5.267s) → minimal (5.718s) |
| UWF-ZeekData22 | Reconnaissance | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.446s) → lda (3.284s) |
| UWF-ZeekData22 | Reconnaissance | training_seconds | minimal (2.799s) → pca (7.298s) → lda (8.483s) |
| UWF-ZeekData22 | Reconnaissance | prediction_seconds | pca (0.114s) → lda (0.117s) → minimal (0.181s) |
| UWF-ZeekData22 | Reconnaissance | metric_seconds | pca (0.609s) → lda (0.631s) → minimal (1.279s) |

## Protocol

- Method: corrected
- Profile: development
- Protocol version: 2
- Split strategy: deterministic-stratified
- Preprocessing fit scope: train-only
- Feature policy: corrected
- SVM: maxIter=100, threshold=0.0
- Minimal scaling: scaled
- Execution: local Spark on CPU; GPU and MapReduce values are not measured.

## Collapsed classifiers

- UWF-ZeekData22 / Multinomial / pca k=2: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / pca k=3: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / pca k=5: zero predictions or recall for supported labels: 1.0
- UWF-ZeekData22 / Multinomial / pca k=10: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / lda k=1: zero predictions or recall for supported labels: 2.0
- UWF-ZeekData22 / Multinomial / lda k=2: zero predictions or recall for supported labels: 2.0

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
