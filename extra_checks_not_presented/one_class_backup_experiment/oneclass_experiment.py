"""Extension experiment: benign-only, chronological one-class detection.

Run from the repo root inside the project environment:
    python scripts/oneclass_experiment.py

Protocol
- Time columns (ts, datetime) and identifiers (uid, community_id, IP addresses) are not
  used as features.
- Models are fitted on benign traffic only, from the earlier part of the benign period.
- The final 7 days of benign traffic are held out as the benign test set.
- Every attack tactic is scored against that held-out benign traffic.
- The alarm threshold is fixed before testing: the 99th percentile of scores on a
  validation slice (the last 20% of the training period), i.e. a 1% false-alarm target.

Models: a one-class SVM (RBF kernel) and an autoencoder (scikit-learn MLPRegressor trained
to reproduce its input; the reconstruction error is the anomaly score).
This is a scikit-learn experiment on samples of up to 100,000 rows per group. It is an
extension of the paper, not part of the Spark reproduction.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import glob
import os
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

LOG_NUMERIC = ["duration", "orig_bytes", "resp_bytes", "orig_pkts", "resp_pkts", "orig_ip_bytes",
	"resp_ip_bytes", "missed_bytes", "src_port_zeek", "dest_port_zeek"]
FLAGS = ["local_orig", "local_resp"]
CATEGORICAL = ["proto", "service", "conn_state"]
COLUMNS = ["label_tactic", "ts"] + LOG_NUMERIC + FLAGS + CATEGORICAL
PER_GROUP = 100_000
OCSVM_FIT_ROWS = 20_000
HOLDOUT_DAYS = 7
FALSE_ALARM_TARGET = 0.01
SEED = 42


def files(dataset: str) -> list[str]:
	return sorted(glob.glob(f"data/raw/{dataset}/parquet/*/*.parquet"))


def day(ts: float) -> str:
	return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d")


def label_counts(dataset: str) -> dict[str, int]:
	counts: collections.Counter = collections.Counter()
	for path in files(dataset):
		table = pq.read_table(path, columns=["label_tactic"])
		for item in pc.value_counts(table["label_tactic"]).to_pylist():
			counts[item["values"]] += item["counts"]
	return dict(counts)


def read_sample(dataset: str, strides: dict[str, int]) -> pd.DataFrame:
	"""Every n-th row of each label (n from ``strides``), read in batches."""
	offsets: collections.Counter = collections.Counter()
	parts = []
	for path in files(dataset):
		for batch in pq.ParquetFile(path).iter_batches(batch_size=250_000, columns=COLUMNS):
			table = pa.Table.from_batches([batch])
			for label in pc.unique(table["label_tactic"]).to_pylist():
				subset = table.filter(pc.equal(table["label_tactic"], label))
				step = strides.get(label, 1)
				first = (-offsets[label]) % step
				parts.append(subset.take(np.arange(first, subset.num_rows, step)).to_pandas())
				offsets[label] += subset.num_rows
	return pd.concat(parts, ignore_index=True)


def thin(frame: pd.DataFrame, limit: int) -> pd.DataFrame:
	"""Evenly spaced rows, keeping order, down to at most ``limit`` rows."""
	if len(frame) <= limit:
		return frame
	return frame.iloc[np.linspace(0, len(frame) - 1, limit).astype(int)]


class Featurizer:
	"""log1p for heavy-tailed numerics, one-hot categoricals, scaling fitted on benign training rows."""

	def fit(self, frame: pd.DataFrame) -> "Featurizer":
		self.medians = frame[LOG_NUMERIC].astype(float).median().fillna(0.0)
		self.categories = {name: sorted(frame[name].fillna("missing").unique()) for name in CATEGORICAL}
		self.scaler = StandardScaler().fit(self._raw(frame))
		return self

	def _raw(self, frame: pd.DataFrame) -> np.ndarray:
		numeric = np.log1p(frame[LOG_NUMERIC].astype(float).fillna(self.medians).clip(lower=0).to_numpy())
		flags = frame[FLAGS].astype(float).fillna(0.0).to_numpy()
		blocks = [numeric, flags]
		for name in CATEGORICAL:
			known = {value: index for index, value in enumerate(self.categories[name])}
			block = np.zeros((len(frame), len(known) + 1))  # last column: category unseen in training
			positions = np.fromiter((known.get(value, len(known)) for value in frame[name].fillna("missing")),
				dtype=int, count=len(frame))
			block[np.arange(len(frame)), positions] = 1.0
			blocks.append(block)
		return np.hstack(blocks)

	def transform(self, frame: pd.DataFrame) -> np.ndarray:
		return np.clip(self.scaler.transform(self._raw(frame)), -20.0, 20.0)


def fit_one_class_svm(x: np.ndarray):
	rows = np.linspace(0, len(x) - 1, min(len(x), OCSVM_FIT_ROWS)).astype(int)
	model = OneClassSVM(kernel="rbf", gamma="scale", nu=FALSE_ALARM_TARGET).fit(x[rows])
	return (lambda z: -model.decision_function(z)), len(rows)


def fit_autoencoder(x: np.ndarray):
	model = MLPRegressor(hidden_layer_sizes=(24, 8, 24), activation="relu", max_iter=60,
		early_stopping=True, n_iter_no_change=5, random_state=SEED).fit(x, x)
	return (lambda z: ((model.predict(z) - z) ** 2).mean(axis=1)), len(x)


MODELS = {"One-class SVM": fit_one_class_svm, "Autoencoder": fit_autoencoder}


def run(dataset: str) -> list[dict]:
	counts = label_counts(dataset)
	strides = {label: max(1, count // (3 * PER_GROUP if label == "none" else PER_GROUP)) for label, count in counts.items()}
	frame = read_sample(dataset, strides)
	benign = frame[frame["label_tactic"] == "none"].sort_values("ts")
	attacks = frame[frame["label_tactic"] != "none"]
	cutoff = benign["ts"].max() - HOLDOUT_DAYS * 86400
	train = thin(benign[benign["ts"] < cutoff], PER_GROUP)
	test_benign = thin(benign[benign["ts"] >= cutoff], PER_GROUP)
	split = int(len(train) * 0.8)
	fit_rows, validation = train.iloc[:split], train.iloc[split:]
	print(f"\n== {dataset}")
	print(f"  fit on benign {day(fit_rows['ts'].min())} to {day(fit_rows['ts'].max())}: {len(fit_rows):,} rows")
	print(f"  threshold from benign {day(validation['ts'].min())} to {day(validation['ts'].max())}: {len(validation):,} rows")
	print(f"  held-out benign {day(test_benign['ts'].min())} to {day(test_benign['ts'].max())}: {len(test_benign):,} rows")
	print(f"  attacks {day(attacks['ts'].min())} to {day(attacks['ts'].max())}: {len(attacks):,} rows in {attacks['label_tactic'].nunique()} tactics")

	def share(part: pd.DataFrame, column: str, value: str) -> float:
		return float((part[column] == value).mean() * 100)

	for name, part in (("fit period", fit_rows), ("held-out week", test_benign), ("attacks", attacks)):
		print(f"  profile, {name}: {share(part, 'service', 'dns'):.1f}% DNS, {share(part, 'proto', 'tcp'):.1f}% TCP")

	features = Featurizer().fit(fit_rows)
	x_fit, x_validation, x_benign = (features.transform(part) for part in (fit_rows, validation, test_benign))
	tactics = sorted(attacks["label_tactic"].unique(), key=lambda name: -counts[name])
	x_attack = {name: features.transform(attacks[attacks["label_tactic"] == name]) for name in tactics}
	print(f"  {x_fit.shape[1]} features; time columns and identifiers excluded")

	rows = []
	for model_name, fit in MODELS.items():
		started = time.perf_counter()
		score, fitted_on = fit(x_fit)
		fit_seconds = time.perf_counter() - started
		threshold = np.quantile(score(x_validation), 1 - FALSE_ALARM_TARGET)
		started = time.perf_counter()
		benign_scores = score(x_benign)
		seconds_per_100k = (time.perf_counter() - started) / len(x_benign) * 100_000
		false_alarm_rate = float((benign_scores > threshold).mean())
		threshold_at_target = np.quantile(benign_scores, 1 - FALSE_ALARM_TARGET)
		threshold_at_5 = np.quantile(benign_scores, 0.95)
		days = pd.to_datetime(test_benign["ts"], unit="s").dt.strftime("%b %d").to_numpy()
		by_day = ", ".join(f"{d} {float((benign_scores[days == d] > threshold).mean() * 100):.1f}%" for d in pd.unique(days))
		print(f"\n  {model_name}: fitted on {fitted_on:,} rows in {fit_seconds:.1f} s; scoring {seconds_per_100k:.2f} s per 100,000 rows")
		print(f"    false-alarm rate on held-out benign at the preset threshold: {false_alarm_rate * 100:.2f}% (target {FALSE_ALARM_TARGET * 100:.0f}%)")
		print(f"    false-alarm rate by day: {by_day}")
		print(f"    {'tactic':24s} {'rows':>8s} {'recall, preset':>15s} {'recall at 1% FA':>16s} {'recall at 5% FA':>16s} {'AUROC':>7s}")
		for name in tactics:
			attack_scores = score(x_attack[name])
			recall = float((attack_scores > threshold).mean())
			recall_at_target = float((attack_scores > threshold_at_target).mean())
			recall_at_5 = float((attack_scores > threshold_at_5).mean())
			auroc = float(roc_auc_score(np.r_[np.zeros(len(benign_scores)), np.ones(len(attack_scores))], np.r_[benign_scores, attack_scores]))
			note = "" if len(attack_scores) >= 100 else "  (too few rows to trust)"
			print(f"    {name:24s} {len(attack_scores):8,d} {recall * 100:14.2f}% {recall_at_target * 100:15.2f}% {recall_at_5 * 100:15.2f}% {auroc * 100:6.2f}%{note}")
			rows.append({"dataset": dataset, "model": model_name, "tactic": name, "attack_rows_scored": len(attack_scores),
				"attack_rows_in_dataset": counts[name], "recall_pct_preset_threshold": round(recall * 100, 2),
				"recall_pct_at_1pct_false_alarms": round(recall_at_target * 100, 2),
				"recall_pct_at_5pct_false_alarms": round(recall_at_5 * 100, 2), "auroc_pct": round(auroc * 100, 2),
				"benign_false_alarm_pct_preset_threshold": round(false_alarm_rate * 100, 2), "fit_rows": fitted_on,
				"fit_seconds": round(fit_seconds, 2), "scoring_seconds_per_100k_rows": round(seconds_per_100k, 3),
				"validation_rows": len(validation), "heldout_benign_rows": len(test_benign), "features": x_fit.shape[1]})

	# Comparison: the same models when benign traffic is split at random instead of by time.
	shuffled = thin(benign, 2 * PER_GROUP).sample(frac=1.0, random_state=SEED)
	first, second = int(len(shuffled) * 0.4), int(len(shuffled) * 0.5)
	random_features = Featurizer().fit(shuffled.iloc[:first])
	x_random = [random_features.transform(part) for part in (shuffled.iloc[:first], shuffled.iloc[first:second], shuffled.iloc[second:])]
	print("\n  Comparison, benign split at random instead of by time (hides week-to-week change):")
	for model_name, fit in MODELS.items():
		score, _ = fit(x_random[0])
		random_threshold = np.quantile(score(x_random[1]), 1 - FALSE_ALARM_TARGET)
		print(f"    {model_name}: false-alarm rate {float((score(x_random[2]) > random_threshold).mean() * 100):.2f}%")
	return rows


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("--dataset", action="append", choices=["UWF-ZeekData22", "UWF-ZeekDataFall22"])
	parser.add_argument("--out", default="reproduction_results/oneclass_extension")
	arguments = parser.parse_args()
	os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
	results = []
	for dataset_name in arguments.dataset or ["UWF-ZeekData22", "UWF-ZeekDataFall22"]:
		results.extend(run(dataset_name))
	os.makedirs(arguments.out, exist_ok=True)
	suffix = "" if not arguments.dataset or len(arguments.dataset) == 2 else "_" + arguments.dataset[0]
	target = os.path.join(arguments.out, f"per_tactic{suffix}.csv")
	with open(target, "w", newline="", encoding="utf-8") as stream:
		writer = csv.DictWriter(stream, fieldnames=list(results[0]))
		writer.writeheader()
		writer.writerows(results)
	print(f"\nWrote {target}")
