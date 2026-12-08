# Verification and follow-up diagnostics
primary.json / fall.json and respective logs are the original same-seed, same-split repeat runs (December 5). They demonstrate numerical repeatability, not independent validation.

fall_original_diagnostics.json and log and .scores.csv reproduce the main Fall22 evaluation and add quantile and retrospective operating-point analysis. fall_multilabel_sensitivity.* retains all 2,931 attack-only conflicting UIDs as a single attack category, in addition to all original sampled test cases. The full scores CSV contains model, split, tactic category and anomaly score only; no UIDs or IP addresses. In the sensitivity run it is not meaningful to claim individual tactic performance for multi-label cases. Diagnostic results do not overwrite the main table.

Reproduce from extension/ (after downloading the data):
```bash
python verification/fall_diagnostic_experiment.py --dataset UWF-ZeekDataFall22 --data-dir data/fall --output verification/fall_original_diagnostics_rerun.json
python verification/fall_diagnostic_experiment.py --dataset UWF-ZeekDataFall22 --data-dir data/fall --output verification/fall_multilabel_sensitivity_rerun.json --retain-multilabel
```
Retrospective FPR sweep uses held-out benign scores, so it is diagnostic only. Ties can yield a realized FPR below the target.
