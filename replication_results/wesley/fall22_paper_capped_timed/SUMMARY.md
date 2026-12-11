# Reproduction audit

## Verdict

Matched 23 valid accuracy rows. Median absolute error is 0.01 percentage points and mean absolute error is 0.99 percentage points.

- Within 1 pp: 82.6%
- Within 3 pp: 91.3%
- Within 5 pp: 91.3%

### Accuracy by method and task

| Dataset | Method | Task | N | Median error (pp) | Mean error (pp) |
|---|---|---|---:|---:|---:|
| UWF-ZeekDataFall22 | lda | Defense_Evasion | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | lda | Discovery | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | lda | Privilege_Escalation | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | lda | Reconnaissance | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | lda | Resource_Development | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | pca | Defense_Evasion | 3 | 0.00 | 0.29 |
| UWF-ZeekDataFall22 | pca | Discovery | 4 | 0.17 | 0.44 |
| UWF-ZeekDataFall22 | pca | Privilege_Escalation | 3 | 0.00 | 0.29 |
| UWF-ZeekDataFall22 | pca | Reconnaissance | 4 | 3.72 | 4.33 |
| UWF-ZeekDataFall22 | pca | Resource_Development | 4 | 0.16 | 0.51 |

## Variance comparison

| Dataset | Method | N | Median error (pp) | Mean error (pp) |
|---|---|---:|---:|---:|
| UWF-ZeekDataFall22 | lda | 10 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | pca | 108 | 0.89 | 1.31 |

## Local timing ranks

Ranks are based only on this run's median seconds; absolute deltas against the paper are not scored.

| Dataset | Task | Phase | Fastest to slowest |
|---|---|---|---|
| UWF-ZeekDataFall22 | Defense_Evasion | preprocessing_seconds | minimal (3.201s) → pca (4.350s) → lda (5.632s) |
| UWF-ZeekDataFall22 | Defense_Evasion | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.336s) → lda (2.714s) |
| UWF-ZeekDataFall22 | Defense_Evasion | training_seconds | minimal (1.224s) → pca (3.037s) → lda (6.591s) |
| UWF-ZeekDataFall22 | Defense_Evasion | prediction_seconds | minimal (0.202s) → lda (0.204s) → pca (0.205s) |
| UWF-ZeekDataFall22 | Defense_Evasion | metric_seconds | lda (0.000s) → pca (0.000s) → minimal (0.000s) |
| UWF-ZeekDataFall22 | Discovery | preprocessing_seconds | minimal (3.301s) → pca (4.478s) → lda (5.822s) |
| UWF-ZeekDataFall22 | Discovery | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.318s) → lda (2.810s) |
| UWF-ZeekDataFall22 | Discovery | training_seconds | pca (3.520s) → minimal (3.918s) → lda (9.114s) |
| UWF-ZeekDataFall22 | Discovery | prediction_seconds | minimal (0.214s) → pca (0.238s) → lda (0.241s) |
| UWF-ZeekDataFall22 | Discovery | metric_seconds | pca (0.000s) → lda (0.000s) → minimal (0.000s) |
| UWF-ZeekDataFall22 | Multinomial | preprocessing_seconds | minimal (5.263s) → pca (10.259s) → lda (12.037s) |
| UWF-ZeekDataFall22 | Multinomial | dimensionality_reduction_seconds | minimal (0.000s) → pca (4.421s) → lda (6.020s) |
| UWF-ZeekDataFall22 | Multinomial | training_seconds | minimal (99.260s) → pca (115.293s) → lda (130.127s) |
| UWF-ZeekDataFall22 | Multinomial | prediction_seconds | minimal (3.179s) → pca (3.218s) → lda (3.237s) |
| UWF-ZeekDataFall22 | Multinomial | metric_seconds | minimal (0.000s) → lda (0.000s) → pca (0.000s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | preprocessing_seconds | minimal (3.085s) → pca (4.323s) → lda (5.554s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.332s) → lda (2.691s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | training_seconds | minimal (1.221s) → pca (2.688s) → lda (8.781s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | prediction_seconds | minimal (0.200s) → pca (0.202s) → lda (0.220s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | metric_seconds | pca (0.000s) → lda (0.000s) → minimal (0.000s) |
| UWF-ZeekDataFall22 | Reconnaissance | preprocessing_seconds | pca (5.706s) → lda (7.526s) → minimal (7.731s) |
| UWF-ZeekDataFall22 | Reconnaissance | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.782s) → lda (3.707s) |
| UWF-ZeekDataFall22 | Reconnaissance | training_seconds | lda (4.094s) → pca (4.328s) → minimal (4.807s) |
| UWF-ZeekDataFall22 | Reconnaissance | prediction_seconds | lda (0.248s) → pca (0.264s) → minimal (0.274s) |
| UWF-ZeekDataFall22 | Reconnaissance | metric_seconds | lda (0.000s) → pca (0.000s) → minimal (0.000s) |
| UWF-ZeekDataFall22 | Resource_Development | preprocessing_seconds | minimal (4.428s) → pca (8.180s) → lda (8.388s) |
| UWF-ZeekDataFall22 | Resource_Development | dimensionality_reduction_seconds | minimal (0.000s) → pca (3.122s) → lda (4.240s) |
| UWF-ZeekDataFall22 | Resource_Development | training_seconds | minimal (7.895s) → pca (8.232s) → lda (20.464s) |
| UWF-ZeekDataFall22 | Resource_Development | prediction_seconds | minimal (0.383s) → pca (0.383s) → lda (0.422s) |
| UWF-ZeekDataFall22 | Resource_Development | metric_seconds | minimal (0.000s) → lda (0.000s) → pca (0.000s) |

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

- UWF-ZeekDataFall22 / Defense_Evasion / pca k=2: zero predictions or recall for supported labels: 1.0
- UWF-ZeekDataFall22 / Privilege_Escalation / pca k=2: zero predictions or recall for supported labels: 1.0
- UWF-ZeekDataFall22 / Multinomial / minimal k=n/a: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=2: zero predictions or recall for supported labels: 2.0, 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=3: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=5: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=10: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=11: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=1: zero predictions or recall for supported labels: 1.0, 2.0, 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=2: zero predictions or recall for supported labels: 2.0, 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=3: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=4: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=5: zero predictions or recall for supported labels: 3.0, 4.0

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
