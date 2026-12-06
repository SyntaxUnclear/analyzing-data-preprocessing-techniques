# Reproduction audit

## Verdict

Matched 23 valid accuracy rows. Median absolute error is 0.02 percentage points and mean absolute error is 1.02 percentage points.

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
| UWF-ZeekDataFall22 | pca | Discovery | 4 | 0.89 | 0.79 |
| UWF-ZeekDataFall22 | pca | Privilege_Escalation | 3 | 0.00 | 0.29 |
| UWF-ZeekDataFall22 | pca | Reconnaissance | 4 | 3.91 | 4.45 |
| UWF-ZeekDataFall22 | pca | Resource_Development | 4 | 0.16 | 0.21 |

## Variance comparison

| Dataset | Method | N | Median error (pp) | Mean error (pp) |
|---|---|---:|---:|---:|
| UWF-ZeekDataFall22 | lda | 10 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | pca | 108 | 0.82 | 1.20 |

## Local timing ranks

Ranks are based only on this run's median seconds; absolute deltas against the paper are not scored.

| Dataset | Task | Phase | Fastest to slowest |
|---|---|---|---|
| UWF-ZeekDataFall22 | Defense_Evasion | preprocessing_seconds | minimal (8.805s) → pca (9.867s) → lda (11.531s) |
| UWF-ZeekDataFall22 | Defense_Evasion | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.335s) → lda (3.066s) |
| UWF-ZeekDataFall22 | Defense_Evasion | training_seconds | minimal (1.837s) → lda (2.165s) → pca (4.783s) |
| UWF-ZeekDataFall22 | Defense_Evasion | prediction_seconds | pca (0.231s) → lda (0.284s) → minimal (0.317s) |
| UWF-ZeekDataFall22 | Defense_Evasion | metric_seconds | lda (0.544s) → minimal (0.566s) → pca (0.568s) |
| UWF-ZeekDataFall22 | Discovery | preprocessing_seconds | minimal (8.930s) → pca (10.416s) → lda (10.771s) |
| UWF-ZeekDataFall22 | Discovery | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.572s) → lda (3.314s) |
| UWF-ZeekDataFall22 | Discovery | training_seconds | minimal (4.485s) → pca (5.644s) → lda (24.979s) |
| UWF-ZeekDataFall22 | Discovery | prediction_seconds | lda (0.269s) → pca (0.271s) → minimal (0.283s) |
| UWF-ZeekDataFall22 | Discovery | metric_seconds | minimal (0.644s) → pca (0.658s) → lda (0.672s) |
| UWF-ZeekDataFall22 | Multinomial | preprocessing_seconds | minimal (18.050s) → lda (26.826s) → pca (28.484s) |
| UWF-ZeekDataFall22 | Multinomial | dimensionality_reduction_seconds | minimal (0.000s) → pca (8.339s) → lda (8.406s) |
| UWF-ZeekDataFall22 | Multinomial | training_seconds | pca (243.034s) → minimal (249.171s) → lda (253.080s) |
| UWF-ZeekDataFall22 | Multinomial | prediction_seconds | lda (4.664s) → pca (5.787s) → minimal (6.006s) |
| UWF-ZeekDataFall22 | Multinomial | metric_seconds | lda (7.102s) → pca (7.349s) → minimal (7.533s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | preprocessing_seconds | minimal (9.065s) → pca (10.490s) → lda (11.512s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.277s) → lda (3.088s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | training_seconds | minimal (1.758s) → lda (2.273s) → pca (4.822s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | prediction_seconds | pca (0.232s) → minimal (0.242s) → lda (0.249s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | metric_seconds | pca (0.542s) → lda (0.555s) → minimal (0.564s) |
| UWF-ZeekDataFall22 | Reconnaissance | preprocessing_seconds | pca (11.433s) → lda (12.612s) → minimal (14.617s) |
| UWF-ZeekDataFall22 | Reconnaissance | dimensionality_reduction_seconds | minimal (0.000s) → pca (1.727s) → lda (4.190s) |
| UWF-ZeekDataFall22 | Reconnaissance | training_seconds | minimal (6.937s) → pca (7.197s) → lda (11.227s) |
| UWF-ZeekDataFall22 | Reconnaissance | prediction_seconds | lda (0.290s) → pca (0.304s) → minimal (0.414s) |
| UWF-ZeekDataFall22 | Reconnaissance | metric_seconds | pca (0.650s) → lda (0.672s) → minimal (1.344s) |
| UWF-ZeekDataFall22 | Resource_Development | preprocessing_seconds | minimal (15.367s) → pca (21.836s) → lda (23.028s) |
| UWF-ZeekDataFall22 | Resource_Development | dimensionality_reduction_seconds | minimal (0.000s) → pca (6.154s) → lda (7.752s) |
| UWF-ZeekDataFall22 | Resource_Development | training_seconds | minimal (20.221s) → pca (22.375s) → lda (92.582s) |
| UWF-ZeekDataFall22 | Resource_Development | prediction_seconds | pca (1.076s) → lda (1.120s) → minimal (1.157s) |
| UWF-ZeekDataFall22 | Resource_Development | metric_seconds | minimal (1.954s) → pca (2.001s) → lda (2.007s) |

## Protocol

- Method: paper-compatible
- Profile: full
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
