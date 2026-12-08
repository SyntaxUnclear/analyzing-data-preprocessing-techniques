# Group 2 – Manvinder's final research extension (exact original Parquet data)

**This supersedes the earlier CSV-based pilot.** This folder contains Manvinder Singh’s separately evaluated research extension (Slide 9). The supervised reproduction experiments and their results remain separate from this extension.

## Data provenance & scope
- Original paper: Bagui et al. (2025), *Analyzing Performance of Data Preprocessing Techniques on CPUs vs. GPUs with and Without the MapReduce Environment*, Electronics 14(18), 3597. https://doi.org/10.3390/electronics14183597
- Exact dataset manifest: https://github.com/kaitlinalbey/analyzing-data-preprocessing-techniques/blob/Replication/data/uwf_urls_2022.txt (commit 994fc28216b683969a72af9a195dec32c00a93b9).
- All 21 listed Parquets were downloaded from UWF and scanned; source totals match the replication README: UWF-ZeekData22, 8 files / 18,562,468 rows; UWF-ZeekDataFall22, 13 files / 700,340 rows. JSON files record exact URLs, file sizes, SHA-256 digests computed on downloaded files, row counts, class counts, and split dates.
- Both models are trained and tested separately for each dataset; Fall22 is not a cross-dataset transfer experiment. The two datasets' benign periods overlap, so these are not independent external validation cohorts.
- The dataset inventory is complete, but model fits and tests are capped samples of unique connection IDs, not full-row training.

## Reproduce on Mac/Linux
Use Python 3.12 (the measured environment) or a compatible Python with the pinned dependencies. DuckDB reads the original Parquets directly; no Spark/Java required for this extension. From this package's directory:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python extension_experiment.py --dataset UWF-ZeekData22 --data-dir data/primary --output primary_rerun.json
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python extension_experiment.py --dataset UWF-ZeekDataFall22 --data-dir data/fall --output fall_rerun.json
```
If Kaitlin already downloaded the exact Parquets, point --data-dir to a flat directory of the corresponding eight or thirteen named files instead; the provided downloader checks all bytes against this run. Keep original result JSONs unchanged. Raw data is not packaged (~0.6 GB); timings depend on hardware.

## Method
Research question: Can we detect later malicious connections by only learning earlier normal connections, without fitting on labeled attacks? Compare RBF one-class SVM with a neural autoencoder, applying an identical split and feature pipeline within each dataset. Expected effect: reduce dependence on labeled attack data; assess attack recall and benign false alerts at a fixed benign-only threshold.

1. Scan all exact source files. Drop invalid UID, timestamp or tactic rows; group by UID; exclude UIDs with conflicting timestamps or labels. Pick first physical row in lexicographic source order. This prevents repeated connection IDs contaminating separate partitions. Primary: 4,851,819 unique UIDs before exclusion, 8 conflicting labels excluded, 4,851,811 retained. Fall22: 660,373 unique UIDs, 2,931 conflicting labels excluded, 657,442 retained. No timestamp conflict UIDs in either dataset. Discarding multi-label UIDs changes tactic coverage. A follow-up audit of all Fall22 Parquets confirmed that all 2,931 excluded UIDs were attack-only multi-tactic conflicts (2,893 Defense Evasion + Privilege Escalation, one with three labels, and other combinations). This removed 2,894 of 2,895 Defense Evasion UIDs and all 2,897 Privilege Escalation UIDs from the main run. For binary anomaly detection, retaining attack-only multi-label UIDs as attacks is preferable; a separate sensitivity run below does exactly that.
2. Chronological UTC splits: primary training before Jan 12, 2022; validation Jan 12–13; test Jan 14 onward. Fall22 training before Jan 4; validation Jan 4–5; test Jan 6 onward. Earlier train/validation are benign only. Deterministic MD5 hash of UID plus seed 42 ranks records within each split/class. Samples: 10,000 train, 5,000 calibration, 10,000 test benign, up to 10,000 reconnaissance and 2,500 per other attack tactic. Labels used to define benign data and test sample composition, never to fit model or choose threshold. Test samples: primary 22,124 (12,124 attacks); Fall22 25,039 (15,039 attacks).
3. Nine numeric flow features and three categorical features; exclude timestamps, identifiers, source/destination IP and label. Median imputation, log1p, z-score scaling; categorical missing-value encoding and one-hot encoding with rare categories grouped. Fit on benign train only.
4. OC-SVM: RBF kernel, nu=.05, gamma=scale; anomaly score = negative decision function. Autoencoder: MLPRegressor mapping X to X, hidden layers 32–8–32, ReLU/Adam, up to 100 iterations, batch 256, seed 42; anomaly score = reconstruction MSE.
5. Threshold = 95th percentile of benign validation scores separately for each model. Flag only scores strictly above threshold (ties can yield less than 5% validation FPR). Freeze the threshold before testing. Calculate recall, FPR, AUROC, F1, precision, accuracy, per-tactic recall, confusion counts, timing. Timing is a single CPU run, excludes I/O, and does not benchmark GPU/distributed replication.

## Measured held-out results
| Dataset | Model | Recall | FPR | AUROC | F1 | TP / FN | FP / TN |
|---|---|---:|---:|---:|---:|---:|---:|
| ZeekData22 | OC-SVM | 97.77% | 4.55% | 99.14% | 97.03% | 11,854 / 270 | 455 / 9,545 |
| ZeekData22 | Autoencoder | 97.69% | 5.07% | 99.48% | 96.78% | 11,844 / 280 | 507 / 9,493 |
| Fall22 | OC-SVM | 0.28% | 8.00% | 80.04% | 0.53% | 42 / 14,997 | 800 / 9,200 |
| Fall22 | Autoencoder | 0.23% | 3.95% | 84.87% | 0.45% | 35 / 15,004 | 395 / 9,605 |

Both methods detect most sampled attacks in the primary dataset but miss over 99% of sampled attacks at the frozen threshold in Fall22. AUROC summarizes ranking across all thresholds; it does not guarantee useful recall at a particular operating point. A follow-up score audit reproduced the original Fall22 metrics and confirmed that the median attack scores exceeded median test-benign scores, but the 99th-percentile attack scores were below the 95th-percentile test-benign scores for both models. An explicitly retrospective, held-out-benign 95th-percentile diagnostic yielded only 0.05% OC-SVM recall (3.91% realized FPR because of score ties) and 0.24% AE recall (4.97% FPR). This is not a prospective calibration result: it uses held-out benign scores to characterize the curve, not to select the primary threshold. The failure persists around the 5% operating point; ordinary threshold recalibration alone is not demonstrated to solve it. We have not established the cause.

Test benign and malicious dates do not overlap in either dataset; dates and collection conditions could confound performance. Sampled class balance means accuracy/precision are not deployment estimates. The main run used one seed and one chronological split per dataset; reruns reproduced key results, not independent validation. The datasets contain no labeled attacks before each training cutoff (verified in the original raw Parquets), so an ordinary supervised model cannot be trained under the identical chronology without additional earlier labeled attacks. A valid baseline requires data collection or a different explicitly labeled protocol. This is a frozen-model anomaly detector, not incremental learning.

## Additional sensitivity and diagnostic analysis (December 6)
The main table and result JSONs are unchanged. In a separate Fall22 sensitivity run, all 2,931 attack-only conflicting UIDs were retained as a single binary-attack category (one physical record per UID). The existing main test set was preserved and all 2,931 were added, for 17,970 attacks + 10,000 benign = 27,970 test records. Training, calibration, model settings and fixed thresholds were unchanged. At those original thresholds, OC-SVM caught 67/17,970 attacks (0.37% recall; 8.00% FPR, 78.74% AUROC) and the AE caught 45/17,970 (0.25% recall; 3.95% FPR, 84.94% AUROC). Retaining multi-label attacks therefore did not resolve the operating-point failure. This is an exploratory sensitivity analysis, not a replacement Slide 9 result or independent split.

The verification folder contains the original same-split reruns and the diagnostic script, JSON outputs, score CSVs (no UID/IP), and logs. Quantiles and recall at several retrospective false-alert rates are recorded. Use these as post-hoc diagnostics, never as evidence that a test-tuned threshold generalizes. Future work: evaluate contemporaneous benign and attack traffic, predefine several benign false-alert operating rates with separate calibration/test periods, retain all attack-only multi-label IDs, repeat seeds and cutoffs, and compare with a supervised baseline on a dataset that has earlier labeled attacks.

## Verify the saved evidence without retraining
Run `python check_results.py` from this folder. This standard-library-only check compares published CSV metrics against the saved JSONs and confusion counts, confirms chronological partitions and checks the repeat and multi-label sensitivity runs. It verifies consistency of stored evidence; it does not retrain models or independently validate the data files.

## Deliverable inventory
- extension_experiment.py, download_data.py, requirements.txt
- exact source URL lists split by dataset
- primary_results.json, fall_results.json, metrics.csv
- terminal run logs
- check_results.py: offline evidence consistency check
- verification/ contains same-split repeatability evidence and clearly separated follow-up score/sensitivity results
- .gitignore excludes extension-local data/, .venv/ and Python cache files
The extension-specific .gitignore excludes downloaded raw data, local virtual environments and caches. Keep measured outputs separate from reruns; do not overwrite the original JSONs. The supervised replication and extension use different protocols, and their scores should not be pooled.
