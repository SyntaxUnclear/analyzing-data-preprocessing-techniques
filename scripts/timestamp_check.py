"""Side check: can timestamps alone separate benign from attack traffic?

Run from the repo root inside the project environment:
    python scripts/timestamp_check.py

Part 1 lists, per weekly Parquet file, the time span and the labels it contains.
Part 2 trains a scikit-learn linear SVM (not Spark) on a deterministic sample of up to
100,000 rows per class, three ways: all features, timestamp only, and no timestamp.
It is a diagnostic, not part of the paper reproduction.
"""
from __future__ import annotations

import datetime
import glob
import os

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

NUMERIC = ["duration", "orig_bytes", "resp_bytes", "orig_pkts", "resp_pkts", "orig_ip_bytes",
	"resp_ip_bytes", "missed_bytes", "src_port_zeek", "dest_port_zeek", "local_orig", "local_resp"]
CATEGORICAL = ["proto", "service", "conn_state"]
PER_CLASS = 100_000
SEED = 42


def files(dataset: str) -> list[str]:
	return sorted(glob.glob(f"data/raw/{dataset}/parquet/*/*.parquet"))


def day(ts: float) -> str:
	return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d")


def time_spans(dataset: str) -> dict[str, int]:
	print(f"\n== {dataset}: labels by weekly file")
	totals: dict[str, int] = {}
	benign_max, attack_min = None, None
	for path in files(dataset):
		table = pq.read_table(path, columns=["label_tactic", "ts"])
		counts = {d["values"]: d["counts"] for d in pc.value_counts(table["label_tactic"]).to_pylist()}
		for label, count in counts.items():
			totals[label] = totals.get(label, 0) + count
		for label in counts:
			span = pc.min_max(table.filter(pc.equal(table["label_tactic"], label))["ts"]).as_py()
			if label == "none":
				benign_max = span["max"] if benign_max is None else max(benign_max, span["max"])
			else:
				attack_min = span["min"] if attack_min is None else min(attack_min, span["min"])
		span = pc.min_max(table["ts"]).as_py()
		kinds = "benign only" if set(counts) == {"none"} else ("attacks only" if "none" not in counts else "MIXED")
		print(f"  {day(span['min'])} to {day(span['max'])}: {kinds:12s} {sum(counts.values()):>10,} rows")
	print(f"  last benign record: {day(benign_max)}   first attack record: {day(attack_min)}"
		f"   gap: {(attack_min - benign_max) / 86400:.0f} days")
	return totals


_CACHE: dict[tuple[str, str], pd.DataFrame] = {}


def sample(dataset: str, label: str, total: int) -> pd.DataFrame:
	"""Every n-th row of one label, read in batches so memory stays small."""
	if (dataset, label) in _CACHE:
		return _CACHE[(dataset, label)]
	step = max(1, total // PER_CLASS)
	parts, offset = [], 0
	for path in files(dataset):
		reader = pq.ParquetFile(path)
		for batch in reader.iter_batches(batch_size=250_000, columns=["label_tactic", "ts"] + NUMERIC + CATEGORICAL):
			table = pa.Table.from_batches([batch])
			table = table.filter(pc.equal(table["label_tactic"], label))
			if table.num_rows == 0:
				continue
			first = (-offset) % step
			parts.append(table.take(np.arange(first, table.num_rows, step)).to_pandas())
			offset += table.num_rows
	_CACHE[(dataset, label)] = pd.concat(parts, ignore_index=True)
	return _CACHE[(dataset, label)]


def evaluate(name: str, x: np.ndarray, y: np.ndarray) -> None:
	x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, random_state=SEED, stratify=y)
	model = make_pipeline(StandardScaler(), LinearSVC(dual=False, max_iter=5000, random_state=SEED))
	model.fit(x_train, y_train)
	predicted = model.predict(x_test)
	tn, fp, fn, tp = confusion_matrix(y_test, predicted, labels=[0, 1]).ravel()
	print(f"    {name:18s} accuracy {accuracy_score(y_test, predicted) * 100:6.2f}%"
		f"   attack recall {tp / max(tp + fn, 1) * 100:6.2f}%   false-positive rate {fp / max(fp + tn, 1) * 100:5.2f}%")


def check(dataset: str, tactic: str, totals: dict[str, int]) -> None:
	benign = sample(dataset, "none", totals["none"])
	attack = sample(dataset, tactic, totals[tactic])
	frame = pd.concat([benign, attack], ignore_index=True)
	y = (frame["label_tactic"] != "none").to_numpy().astype(int)
	numeric = frame[NUMERIC].astype(float)
	numeric = numeric.fillna(numeric.mean()).fillna(0.0)
	dummies = pd.get_dummies(frame[CATEGORICAL].fillna("missing"), dtype=float)
	behavior = np.hstack([numeric.to_numpy(), dummies.to_numpy()])
	ts = frame[["ts"]].to_numpy(dtype=float)
	print(f"\n  {dataset}, {tactic} vs. benign: {len(benign):,} benign + {len(attack):,} attack rows, 70:30 split")
	evaluate("all features", np.hstack([behavior, ts]), y)
	evaluate("timestamp only", ts, y)
	evaluate("no timestamp", behavior, y)


if __name__ == "__main__":
	os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
	tasks = {"UWF-ZeekData22": ["Reconnaissance", "Discovery"],
		"UWF-ZeekDataFall22": ["Reconnaissance", "Discovery", "Defense Evasion", "Privilege Escalation", "Resource Development"]}
	all_totals = {dataset: time_spans(dataset) for dataset in tasks}
	print("\n== Linear SVM (scikit-learn) with and without the timestamp")
	for dataset, tactics in tasks.items():
		for tactic in tactics:
			check(dataset, tactic, all_totals[dataset])
