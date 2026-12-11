#!/usr/bin/env bash
# Download only the two datasets the paper used (21 of the 50 URLs in data/uwf_urls.txt):
#   UWF-ZeekData22      8 Parquet files, 18,562,468 rows
#   UWF-ZeekDataFall22 13 Parquet files,    700,340 rows
# Safe to rerun: finished files are skipped and partial files are resumed.
# Run from a WSL terminal:   bash scripts/download_data.sh
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_env.sh"
cd "$REPO"

BASE_URL="${ZEEK_BASE_URL:-}"   # test hook; leave empty for the real UWF server
URL_LIST="$(mktemp)"
trap 'rm -f "$URL_LIST"' EXIT
grep -E '/UWF-ZeekData(Fall)?22/' data/uwf_urls.txt > "$URL_LIST"
if [ -n "$BASE_URL" ]; then
	sed -i "s#https://datasets.uwf.edu#$BASE_URL#" "$URL_LIST"
fi
echo "Downloading $(wc -l < "$URL_LIST") files into $REPO/data/raw"

# --force-directories keeps the <dataset>/parquet/<week>/ layout that zeek-repro reads.
# Without it wget drops every file flat into data/raw and the loader finds nothing.
wget --continue \
	--input-file="$URL_LIST" \
	--directory-prefix=data/raw \
	--force-directories \
	--no-host-directories \
	--cut-dirs=1

echo
echo "== Downloaded"
for dataset in UWF-ZeekData22 UWF-ZeekDataFall22; do
	count=$(find "data/raw/$dataset" -name '*.parquet' | wc -l)
	size=$(du -sh "data/raw/$dataset" | cut -f1)
	echo "$dataset: $count parquet files, $size"
done

echo
echo "== Validating against the paper's file, row and tactic counts"
activate_venv
if zeek-repro inventory > data/raw/inventory_check.json; then
	echo "Inventory OK: both datasets match the paper's counts."
	echo "Next: bash scripts/run.sh smoke"
else
	echo "Inventory found problems. See data/raw/inventory_check.json (look for \"problems\")." >&2
	exit 1
fi
