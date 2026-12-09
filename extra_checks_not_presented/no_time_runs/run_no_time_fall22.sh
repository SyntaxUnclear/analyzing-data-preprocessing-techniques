#!/usr/bin/env bash
# UWF-ZeekDataFall22 on all rows, paper-compatible protocol, with the ts and datetime
# columns left out of the features. One fit per model, about 75 minutes.
# Safe to start while another zeek-repro run is going: it waits for that run to finish.
# Run from a WSL terminal:   bash scripts/run_no_time_fall22.sh
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_env.sh"
cd "$REPO"
activate_venv
mkdir -p results/logs

if pgrep -f "zeek-repro run" >/dev/null; then
	echo "Another zeek-repro run is active. Waiting for it to finish before starting..."
	while pgrep -f "zeek-repro run" >/dev/null; do
		sleep 20
	done
fi

log="results/logs/$(date -u +%Y%m%dT%H%M%SZ)-no-time-paper-fall22-full.log"
rm -rf "$SPARK_LOCAL_DIRS"/blockmgr-* "$SPARK_LOCAL_DIRS"/spark-*
echo "== no-time Fall22 (full data) started $(date '+%H:%M')"
echo "   memory visible to WSL: $(free -g | awk '/^Mem:/ {print $2}') GB total, $(free -g | awk '/^Mem:/ {print $7}') GB available"
echo "   log: $log"
started=$SECONDS
zeek-repro run --stage all --profile full --method paper-compatible --dataset UWF-ZeekDataFall22 \
	--repetitions 1 --no-warmup --drop-time-features --sensitivity-run 2>&1 | tee "$log"
run_dir="$(tr '\r' '\n' < "$log" | sed -n 's/^Completed run: //p' | tail -1)"
if [ -z "$run_dir" ] || [ ! -f "$run_dir/metrics.csv" ]; then
	echo "ERROR: the run did not finish. See $log" >&2
	exit 1
fi
echo "== done in $(( (SECONDS - started) / 60 )) min"
echo "   results: $run_dir"
