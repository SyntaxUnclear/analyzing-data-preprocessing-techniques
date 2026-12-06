#!/usr/bin/env bash
# Run reproduction stages. Each run also writes its published-vs-reproduced comparison.
# Run from a WSL terminal:   bash scripts/run.sh <mode>
#
#   smoke        2,000 rows per class, paper-compatible protocol, one fit per model.
#                End-to-end check of data loading, all three stages and reporting.
#   dev-quick    100,000 rows per class, SVM + PCA + LDA, both protocols, one fit per
#                model and no warm-up. Gives the accuracy/F1/FPR/AUROC tables soonest.
#   dev          Same models as dev-quick with one warm-up plus three timed fits per
#                model. Use these runs for the CPU timing tables.
#   dev-paper    The timed dev runs for the paper-compatible protocol only (the one
#                the paper's timing tables can be compared against).
#   full-fall22  Every UWF-ZeekDataFall22 row (the paper did not reduce this dataset),
#                paper-compatible protocol, one timed fit per model.
#
# dev-quick and dev run each dataset separately, UWF-ZeekData22 first. zeek-repro only
# writes metrics when a run ends, so separate runs keep finished results safe if a later
# one fails. Every run writes results/<run-id>/ and a log in results/logs/.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_env.sh"
cd "$REPO"
activate_venv
mkdir -p results/logs

run_one() {
	local label="$1"
	shift
	local log
	log="results/logs/$(date -u +%Y%m%dT%H%M%SZ)-$label.log"
	echo
	echo "== $label started $(date '+%H:%M'): zeek-repro run $*"
	echo "   log: $log"
	# A killed run leaves its scratch files behind; clear stale Spark scratch first.
	rm -rf "$SPARK_LOCAL_DIRS"/blockmgr-* "$SPARK_LOCAL_DIRS"/spark-*
	echo "   memory visible to WSL: $(free -g | awk '/^Mem:/ {print $2}') GB total, $(free -g | awk '/^Mem:/ {print $7}') GB available"
	local started=$SECONDS
	zeek-repro run "$@" 2>&1 | tee "$log"
	# Spark progress bars share a line with the final message, so split on \r first.
	local run_dir
	run_dir="$(tr '\r' '\n' < "$log" | sed -n 's/^Completed run: //p' | tail -1)"
	if [ -z "$run_dir" ] || [ ! -f "$run_dir/metrics.csv" ]; then
		echo "ERROR: $label did not finish. See $log" >&2
		exit 1
	fi
	echo "== $label done in $(( (SECONDS - started) / 60 )) min"
	echo "   results: $run_dir (open SUMMARY.md first)"
}

per_dataset() {
	local label="$1"
	shift
	run_one "$label-paper-zeek22" --stage all --profile development \
		--method paper-compatible --dataset UWF-ZeekData22 "$@"
	run_one "$label-paper-fall22" --stage all --profile development \
		--method paper-compatible --dataset UWF-ZeekDataFall22 "$@"
	run_one "$label-corrected-zeek22" --stage all --profile development \
		--method corrected --dataset UWF-ZeekData22 --diagnostic-sweep "$@"
	run_one "$label-corrected-fall22" --stage all --profile development \
		--method corrected --dataset UWF-ZeekDataFall22 --diagnostic-sweep "$@"
}

case "${1:-}" in
smoke)
	run_one smoke-paper --stage all --profile development --method paper-compatible \
		--cap 2000 --repetitions 1 --no-warmup
	;;
dev-quick)
	per_dataset dev-quick --repetitions 1 --no-warmup
	;;
dev)
	per_dataset dev
	;;
dev-paper)
	run_one dev-paper-zeek22 --stage all --profile development \
		--method paper-compatible --dataset UWF-ZeekData22
	run_one dev-paper-fall22 --stage all --profile development \
		--method paper-compatible --dataset UWF-ZeekDataFall22
	;;
full-fall22)
	run_one full-fall22-paper --stage all --profile full --method paper-compatible \
		--dataset UWF-ZeekDataFall22 --repetitions 1 --no-warmup
	;;
*)
	sed -n '2,18p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
	exit 2
	;;
esac
