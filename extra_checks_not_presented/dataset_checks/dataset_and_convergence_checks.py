"""Two small checks on the data and on my own run files. No model is trained.

1. UWF-ZeekDataFall22: are Defense Evasion and Privilege Escalation the same connections?
2. How many SVM fits in my paper-compatible runs stopped at the paper's 10-iteration limit?

Run from the repository root (the folder that holds data/ and reproduction_results/):
    python dataset_and_convergence_checks.py
Needs pandas and pyarrow. Output is saved in dataset_and_convergence_checks_output.txt.
"""
from __future__ import annotations

import collections
import glob
import json

import pandas as pd
import pyarrow.parquet as pq


def label_overlap() -> None:
	paths = sorted(glob.glob("data/raw/UWF-ZeekDataFall22/parquet/*/*.parquet"))
	columns = ["uid", "label_tactic", "label_technique", "proto", "service", "dest_port_zeek"]
	frame = pd.concat([pq.read_table(path, columns=columns).to_pandas() for path in paths], ignore_index=True)
	evasion = frame[frame.label_tactic == "Defense Evasion"]
	escalation = frame[frame.label_tactic == "Privilege Escalation"]
	print("CHECK A. UWF-ZeekDataFall22, Defense Evasion against Privilege Escalation")
	for name, part in (("Defense Evasion", evasion), ("Privilege Escalation", escalation)):
		print(f"  {name}: {len(part):,} rows, {part.uid.nunique():,} distinct connection ids (uid)")
		print(f"    label_technique: {part.label_technique.value_counts().to_dict()}")
		print(f"    protocol: {part.proto.value_counts().to_dict()}   service: {part.service.value_counts(dropna=False).to_dict()}")
		print(f"    rows on destination port 53: {int((part.dest_port_zeek == 53).sum()):,}")
	shared = set(evasion.uid) & set(escalation.uid)
	print(f"  connection ids that carry both labels: {len(shared):,}")
	print()


def convergence() -> None:
	print("CHECK B. SVM fits that stopped at the iteration limit (model_diagnostics.jsonl)")
	for run in ("zeek22_paper_capped_timed", "fall22_paper_full", "fall22_paper_capped_timed"):
		limit, total, stopped = None, 0, 0
		iterations: collections.Counter = collections.Counter()
		with open(f"reproduction_results/{run}/model_diagnostics.jsonl", encoding="utf-8") as stream:
			for line in stream:
				item = json.loads(line)
				if item.get("diagnostic_sweep"):
					continue
				limit = item["max_iter"]
				for sub in item["submodels"]:
					if sub["total_iterations"] is None:
						continue
					total += 1
					iterations[sub["total_iterations"]] += 1
					stopped += sub["total_iterations"] >= limit
		print(f"  {run}: maxIter {limit}; {stopped} of {total} fitted SVMs used every allowed iteration")
	print("  (A multinomial model is several one-vs-rest SVMs, so it counts once per class.)")


if __name__ == "__main__":
	label_overlap()
	convergence()
