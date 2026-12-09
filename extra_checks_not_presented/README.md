# Extra checks that were not in the group presentation

Individual work by Wesley Roller (Group 2). None of this was shown in the final presentation
on December 7, 2026, and it is kept apart from `reproduction_results/`, which holds the
presented runs. It is here so the numbers in my individual final report can be verified.

| Folder | What it is | How to re-run |
|---|---|---|
| `published_table_checks/` | Arithmetic on the values printed in Tables 5 to 22 of Bagui et al. (2025). No model is trained. Shows that the published recall equals accuracy in 51 of 53 rows, that eight rows match a model labelling everything benign, that the published AUROC behaves like the average of attack recall and benign recall, and that GPU time is half of CPU time in all 18 rows of Tables 21 and 22. | `python extra_checks_not_presented/published_table_checks/paper_table_checks.py` (needs pandas) |
| `dataset_checks/` | (A) Defense Evasion and Privilege Escalation in UWF-ZeekDataFall22 share 2,894 connection ids. (B) How many SVM fits in the presented runs stopped at the 10-iteration limit. Also the saved output of `scripts/timestamp_check.py`. | From the repository root, with the data downloaded: `python extra_checks_not_presented/dataset_checks/dataset_and_convergence_checks.py` and `python scripts/timestamp_check.py` |
| `no_time_runs/` | The same Spark pipeline with the `ts` and `datetime` columns removed from the features (three runs, December 6, 2026). `with_vs_without_time.csv` puts each model next to the matching presented run. In that file, "class1 recall" is the attack class in binary tasks and Reconnaissance in multinomial tasks. | See below |
| `one_class_backup_experiment/` | A backup extension experiment (one-class SVM and autoencoder trained on benign traffic only). It is not the extension on slide 9, which is Manvinder's and uses different settings. | Copy `oneclass_experiment.py` into `scripts/`, then `python scripts/oneclass_experiment.py` |

## Re-running the no-time runs

The option that removes the time columns is not in `src/`. It is kept as a patch so the
presented code stays as it was. From the repository root:

```bash
git apply extra_checks_not_presented/no_time_runs/no_time_option.patch
cp extra_checks_not_presented/no_time_runs/run_no_time_fall22.sh scripts/
bash scripts/run.sh no-time             # UWF-ZeekData22, paper-compatible, 100,000 rows per class
bash scripts/run.sh no-time-corrected   # UWF-ZeekData22, corrected protocol
bash scripts/run_no_time_fall22.sh      # UWF-ZeekDataFall22, all rows, about 75 minutes
```

The patch adds `--drop-time-features` to `zeek-repro run` and the two `no-time` modes to
`scripts/run.sh`.

## Limits

- One seed, one PC, CPU only.
- The no-time result depends on the paper's SVM settings (10 iterations, no regularization).
  A fully trained scikit-learn linear SVM without the timestamp still catches 96.5% of
  Defense Evasion and 97.6% of Privilege Escalation records (`dataset_checks/timestamp_check_output.txt`).
- The published-table checks are interpretations of printed numbers. The authors' code is not
  public, so they cannot be confirmed.
