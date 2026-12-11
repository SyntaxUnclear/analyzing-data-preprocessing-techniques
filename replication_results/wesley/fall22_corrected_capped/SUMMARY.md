# Reproduction audit

## Verdict

Matched 23 valid accuracy rows. Median absolute error is 0.04 percentage points and mean absolute error is 1.19 percentage points.

- Within 1 pp: 73.9%
- Within 3 pp: 87.0%
- Within 5 pp: 91.3%

### Accuracy by method and task

| Dataset | Method | Task | N | Median error (pp) | Mean error (pp) |
|---|---|---|---:|---:|---:|
| UWF-ZeekDataFall22 | lda | Defense_Evasion | 1 | 0.01 | 0.01 |
| UWF-ZeekDataFall22 | lda | Discovery | 1 | 0.01 | 0.01 |
| UWF-ZeekDataFall22 | lda | Privilege_Escalation | 1 | 0.01 | 0.01 |
| UWF-ZeekDataFall22 | lda | Reconnaissance | 1 | 0.02 | 0.02 |
| UWF-ZeekDataFall22 | lda | Resource_Development | 1 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | pca | Defense_Evasion | 3 | 0.01 | 0.29 |
| UWF-ZeekDataFall22 | pca | Discovery | 4 | 0.90 | 1.07 |
| UWF-ZeekDataFall22 | pca | Privilege_Escalation | 3 | 0.01 | 0.29 |
| UWF-ZeekDataFall22 | pca | Reconnaissance | 4 | 5.19 | 4.84 |
| UWF-ZeekDataFall22 | pca | Resource_Development | 4 | 0.16 | 0.51 |

## Variance comparison

| Dataset | Method | N | Median error (pp) | Mean error (pp) |
|---|---|---:|---:|---:|
| UWF-ZeekDataFall22 | lda | 10 | 0.00 | 0.00 |
| UWF-ZeekDataFall22 | pca | 108 | 18.67 | 19.85 |

## Local timing ranks

Ranks are based only on this run's median seconds; absolute deltas against the paper are not scored.

| Dataset | Task | Phase | Fastest to slowest |
|---|---|---|---|
| UWF-ZeekDataFall22 | Defense_Evasion | preprocessing_seconds | pca (2.381s) → minimal (2.596s) → lda (4.428s) |
| UWF-ZeekDataFall22 | Defense_Evasion | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.443s) → lda (2.203s) |
| UWF-ZeekDataFall22 | Defense_Evasion | training_seconds | lda (0.397s) → minimal (0.494s) → pca (7.573s) |
| UWF-ZeekDataFall22 | Defense_Evasion | prediction_seconds | pca (0.112s) → minimal (0.113s) → lda (0.114s) |
| UWF-ZeekDataFall22 | Defense_Evasion | metric_seconds | minimal (0.288s) → lda (0.313s) → pca (0.319s) |
| UWF-ZeekDataFall22 | Discovery | preprocessing_seconds | pca (2.560s) → minimal (2.663s) → lda (3.853s) |
| UWF-ZeekDataFall22 | Discovery | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.423s) → lda (1.937s) |
| UWF-ZeekDataFall22 | Discovery | training_seconds | lda (0.395s) → minimal (0.964s) → pca (9.914s) |
| UWF-ZeekDataFall22 | Discovery | prediction_seconds | pca (0.114s) → minimal (0.115s) → lda (0.120s) |
| UWF-ZeekDataFall22 | Discovery | metric_seconds | minimal (0.332s) → lda (0.370s) → pca (0.373s) |
| UWF-ZeekDataFall22 | Multinomial | preprocessing_seconds | minimal (2.677s) → pca (3.390s) → lda (7.475s) |
| UWF-ZeekDataFall22 | Multinomial | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.501s) → lda (4.484s) |
| UWF-ZeekDataFall22 | Multinomial | training_seconds | minimal (34.793s) → pca (46.763s) → lda (55.955s) |
| UWF-ZeekDataFall22 | Multinomial | prediction_seconds | lda (1.316s) → pca (1.450s) → minimal (2.201s) |
| UWF-ZeekDataFall22 | Multinomial | metric_seconds | lda (0.972s) → pca (0.998s) → minimal (1.267s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | preprocessing_seconds | pca (2.423s) → minimal (2.639s) → lda (4.386s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.440s) → lda (2.155s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | training_seconds | lda (0.390s) → minimal (0.496s) → pca (9.281s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | prediction_seconds | pca (0.108s) → lda (0.108s) → minimal (0.109s) |
| UWF-ZeekDataFall22 | Privilege_Escalation | metric_seconds | pca (0.307s) → minimal (0.347s) → lda (0.348s) |
| UWF-ZeekDataFall22 | Reconnaissance | preprocessing_seconds | pca (3.136s) → lda (5.865s) → minimal (6.409s) |
| UWF-ZeekDataFall22 | Reconnaissance | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.499s) → lda (3.470s) |
| UWF-ZeekDataFall22 | Reconnaissance | training_seconds | lda (0.430s) → minimal (2.736s) → pca (9.990s) |
| UWF-ZeekDataFall22 | Reconnaissance | prediction_seconds | pca (0.120s) → lda (0.125s) → minimal (0.211s) |
| UWF-ZeekDataFall22 | Reconnaissance | metric_seconds | pca (0.446s) → lda (0.482s) → minimal (1.247s) |
| UWF-ZeekDataFall22 | Resource_Development | preprocessing_seconds | pca (2.640s) → minimal (2.817s) → lda (5.720s) |
| UWF-ZeekDataFall22 | Resource_Development | dimensionality_reduction_seconds | minimal (0.000s) → pca (0.473s) → lda (3.292s) |
| UWF-ZeekDataFall22 | Resource_Development | training_seconds | lda (0.379s) → minimal (1.428s) → pca (8.929s) |
| UWF-ZeekDataFall22 | Resource_Development | prediction_seconds | pca (0.111s) → lda (0.112s) → minimal (0.122s) |
| UWF-ZeekDataFall22 | Resource_Development | metric_seconds | minimal (0.577s) → lda (0.604s) → pca (0.606s) |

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

- UWF-ZeekDataFall22 / Defense_Evasion / pca k=2: zero predictions or recall for supported labels: 1.0
- UWF-ZeekDataFall22 / Privilege_Escalation / pca k=2: zero predictions or recall for supported labels: 1.0
- UWF-ZeekDataFall22 / Multinomial / minimal k=n/a: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=2: zero predictions or recall for supported labels: 2.0, 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=3: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=5: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=10: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / pca k=11: zero predictions or recall for supported labels: 3.0, 4.0
- UWF-ZeekDataFall22 / Multinomial / lda k=1: zero predictions or recall for supported labels: 1.0, 3.0, 4.0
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
