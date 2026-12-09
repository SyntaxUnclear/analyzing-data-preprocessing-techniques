"""Checks on the numbers PUBLISHED in Bagui et al. (2025), Tables 5 to 22.

No model is trained here. Every input value is a number printed in the paper
(transcribed in paper_tables_5-22_transcribed.csv). The script only does
arithmetic on those published values, so its output is my interpretation of the
authors' reported results, not a new experimental result.

Run:  python paper_table_checks.py   (needs pandas)
Writes: paper_table_checks_output.txt and three CSV files next to this script.
"""
from __future__ import annotations

import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
STAT_TABLES = [5, 6, 8, 11, 13]	# Table 10 is left out: it repeats Table 8
FALL22_COUNTS = {	# paper Figure 3
	"benign": 350_339,
	"Resource Development": 275_471,
	"Reconnaissance": 51_492,
	"Discovery": 16_819,
	"Privilege Escalation": 3_066,
	"Defense Evasion": 3_064,
}
LINES: list[str] = []


def say(text: str = "") -> None:
	print(text)
	LINES.append(text)


def wide(frame: pd.DataFrame) -> pd.DataFrame:
	"""One row per (table, dataset, preprocessing, task, k), one column per metric."""
	keys = ["paper_table", "dataset", "preprocessing", "task", "k"]
	return frame.pivot_table(index=keys, columns="metric", values="published_value", aggfunc="first").reset_index()


def check_recall_equals_accuracy(stats: pd.DataFrame) -> None:
	say("CHECK 1. Is the published recall just the published accuracy?")
	same = (stats.recall_pct - stats.accuracy_pct).abs() < 0.011
	say(f"  Rows in Tables 5, 6, 8, 11, 13: {len(stats)}. Recall equals accuracy in {int(same.sum())} of them.")
	for _, row in stats[~same].iterrows():
		say(f"  Differs: Table {row.paper_table}, {row.task}, k={row.k}: accuracy {row.accuracy_pct}, recall {row.recall_pct}")
	say("  Reading: support-weighted recall always equals accuracy, so this column does not")
	say("  show the share of attacks that were caught.")
	say()


def check_all_benign_rows(stats: pd.DataFrame) -> pd.DataFrame:
	say("CHECK 2. Rows that match a model labelling every record benign.")
	say("  If a binary model predicts benign for everything and p is the benign share, then")
	say("  accuracy = p, weighted precision = p*p, weighted F1 = p*2p/(1+p), FPR = 0, and an")
	say("  AUROC computed from the yes/no predictions is 50%.")
	binary = stats[stats.task != "Multinomial"].copy()
	p = binary.accuracy_pct / 100
	binary["precision_if_all_benign"] = (p * p * 100).round(2)
	binary["f_measure_if_all_benign"] = (p * 2 * p / (1 + p) * 100).round(2)
	hit = binary[(binary.auroc_pct < 51) & (binary.fpr_pct == 0)].copy()
	hit["matches_formula_within_0.01"] = ((hit.precision_pct - hit.precision_if_all_benign).abs() < 0.011) & (
		(hit.f_measure_pct - hit.f_measure_if_all_benign).abs() < 0.011)
	cols = ["paper_table", "dataset", "preprocessing", "task", "k", "accuracy_pct", "precision_pct",
		"precision_if_all_benign", "f_measure_pct", "f_measure_if_all_benign", "fpr_pct", "auroc_pct",
		"matches_formula_within_0.01"]
	say(hit[cols].to_string(index=False))
	say(f"  {len(hit)} published rows have AUROC near 50% and FPR 0. In {int(hit['matches_formula_within_0.01'].sum())} of them the")
	say("  published precision and F-measure equal the all-benign values to 0.01.")
	say()
	return hit[cols]


def check_implied_attack_recall(stats: pd.DataFrame) -> pd.DataFrame:
	say("CHECK 3. Does the published AUROC behave like (attack recall + benign recall) / 2?")
	say("  If yes, attack recall = 2*AUROC - (1 - FPR). Test: rebuild accuracy from that recall,")
	say("  the published FPR and the Figure 3 class counts, and compare with the published accuracy.")
	rows = stats[(stats.dataset == "UWF-ZeekDataFall22") & (stats.task != "Multinomial")].copy()
	benign = FALL22_COUNTS["benign"]
	rows["benign_share_pct"] = rows.task.map(lambda t: benign / (benign + FALL22_COUNTS[t]) * 100).round(2)
	rows["implied_attack_recall_pct"] = (2 * rows.auroc_pct - (100 - rows.fpr_pct)).clip(lower=0).round(2)
	p = rows.benign_share_pct / 100
	rows["rebuilt_accuracy_pct"] = (p * (100 - rows.fpr_pct) + (1 - p) * rows.implied_attack_recall_pct).round(2)
	rows["rebuilt_minus_published"] = (rows.rebuilt_accuracy_pct - rows.accuracy_pct).round(2)
	cols = ["paper_table", "preprocessing", "task", "k", "benign_share_pct", "accuracy_pct", "fpr_pct", "auroc_pct",
		"implied_attack_recall_pct", "rebuilt_accuracy_pct", "rebuilt_minus_published"]
	say(rows[cols].to_string(index=False))
	gap = rows.rebuilt_minus_published.abs()
	say(f"  {len(rows)} Fall22 binary rows. Rebuilt accuracy is within {gap.max():.2f} points of the published value")
	say(f"  in every row (mean difference {gap.mean():.2f}).")
	say("  The same formula on UWF-ZeekData22 Discovery with PCA (Table 6) gives an implied attack")
	zeek = stats[(stats.dataset == "UWF-ZeekData22") & (stats.task == "Discovery") & (stats.preprocessing == "PCA")]
	for _, row in zeek.iterrows():
		implied = max(0.0, 2 * row.auroc_pct - (100 - row.fpr_pct))
		say(f"    recall of {implied:.2f}% at k={row.k} (published accuracy {row.accuracy_pct}%, AUROC {row.auroc_pct}%)")
	say()
	return rows[cols]


def check_timings(times: pd.DataFrame) -> pd.DataFrame:
	say("CHECK 4. GPU time against CPU time, and end-to-end totals, Tables 15 to 22.")
	t = times.copy()
	t["cpu_over_gpu_training"] = (t.cpu_training_seconds / t.gpu_training_seconds).round(3)
	t["cpu_over_gpu_testing"] = (t.cpu_testing_seconds / t.gpu_testing_seconds).round(3)
	t["cpu_total_seconds"] = (t.preprocessing_seconds + t.cpu_training_seconds + t.cpu_testing_seconds).round(2)
	t["gpu_total_seconds"] = (t.preprocessing_seconds + t.gpu_training_seconds + t.gpu_testing_seconds).round(2)
	summary = t.groupby(["paper_table", "dataset", "preprocessing"]).agg(
		rows=("task", "count"),
		training_ratio_min=("cpu_over_gpu_training", "min"),
		training_ratio_max=("cpu_over_gpu_training", "max"),
		mean_preprocessing=("preprocessing_seconds", "mean"),
		mean_cpu_training=("cpu_training_seconds", "mean"),
		mean_cpu_total=("cpu_total_seconds", "mean"),
		mean_gpu_total=("gpu_total_seconds", "mean"),
	).round(2).reset_index()
	say(summary.to_string(index=False))
	half = t[t.paper_table.isin([21, 22])]
	say(f"  Tables 21 and 22 (Fall22 LDA): CPU/GPU training ratio is between {half.cpu_over_gpu_training.min()} and"
		f" {half.cpu_over_gpu_training.max()} in all {len(half)} rows.")
	rest = t[~t.paper_table.isin([21, 22])]
	say(f"  Tables 15 to 20: the ratio ranges from {rest.cpu_over_gpu_training.min()} to {rest.cpu_over_gpu_training.max()}"
		f" over {len(rest)} rows.")
	dup = t[(t.paper_table == 20) & (t.k == 10) & t.task.isin(["Discovery", "Defense Evasion"])]
	say("  Table 20, k=10, Discovery and Defense Evasion share four of five timing values:")
	say(dup[["task", "preprocessing_seconds", "cpu_training_seconds", "gpu_training_seconds",
		"cpu_testing_seconds", "gpu_testing_seconds"]].to_string(index=False))
	say("  LDA against minimal preprocessing, same task, CPU (LDA k=1):")
	base = t[t.preprocessing == "minimal"].set_index(["dataset", "task"])
	lda = t[(t.preprocessing == "LDA") & (t.k == 1)].set_index(["dataset", "task"])
	for key in lda.index:
		b, l = base.loc[key], lda.loc[key]
		say(f"    {key[0]}, {key[1]}: training {b.cpu_training_seconds} -> {l.cpu_training_seconds} s"
			f" ({b.cpu_training_seconds / l.cpu_training_seconds:.1f}x faster); preprocessing {b.preprocessing_seconds} -> "
			f"{l.preprocessing_seconds} s ({l.preprocessing_seconds / b.preprocessing_seconds:.1f}x slower);"
			f" total {b.cpu_total_seconds} -> {l.cpu_total_seconds} s")
	mr = t[(t.preprocessing == "LDA with MapReduce") & (t.dataset == "UWF-ZeekDataFall22")].set_index(["task", "k"])
	plain = t[(t.preprocessing == "LDA") & (t.dataset == "UWF-ZeekDataFall22")].set_index(["task", "k"])
	slower = sum(mr.loc[key].preprocessing_seconds > plain.loc[key].preprocessing_seconds for key in plain.index)
	say(f"  Fall22 LDA preprocessing was slower with MapReduce in {slower} of {len(plain)} rows (Table 22 against Table 21).")
	say()
	return t


def main() -> None:
	data = pd.read_csv(os.path.join(HERE, "paper_tables_5-22_transcribed.csv"))
	data["k"] = data["k"].fillna(0).astype(int)
	stats = wide(data[data.paper_table.isin(STAT_TABLES)])
	times = wide(data[data.paper_table.between(15, 22)])
	say("Checks on published values, Bagui et al. (2025), Electronics 14(18), 3597")
	say("k = 0 means the row has no k (minimal preprocessing).")
	say()
	check_recall_equals_accuracy(stats)
	check_all_benign_rows(stats).to_csv(os.path.join(HERE, "check2_rows_matching_all_benign.csv"), index=False)
	check_implied_attack_recall(stats).to_csv(os.path.join(HERE, "check3_implied_attack_recall.csv"), index=False)
	check_timings(times).to_csv(os.path.join(HERE, "check4_timing_ratios_and_totals.csv"), index=False)
	with open(os.path.join(HERE, "paper_table_checks_output.txt"), "w", encoding="utf-8") as stream:
		stream.write("\n".join(LINES) + "\n")


if __name__ == "__main__":
	pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
	main()
