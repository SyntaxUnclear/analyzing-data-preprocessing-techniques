#!/usr/bin/env bash
# One-time WSL (Ubuntu/Debian) setup for zeek-repro: JDK 17, uv, Python 3.11, pinned packages.
# Run from a WSL terminal:   bash scripts/wsl_setup.sh
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_env.sh"

echo "== [1/4] System packages: JDK 17, wget (sudo will ask for your WSL password)"
sudo apt-get update
sudo apt-get install -y openjdk-17-jdk-headless wget curl ca-certificates
source "$(dirname "${BASH_SOURCE[0]}")/_env.sh"
if [ -z "${JAVA_HOME:-}" ]; then
	echo "ERROR: no JDK 17 found under /usr/lib/jvm after install." >&2
	exit 1
fi
echo "JAVA_HOME=$JAVA_HOME"

echo "== [2/4] uv (Python installer)"
if ! command -v uv >/dev/null 2>&1; then
	curl -LsSf https://astral.sh/uv/install.sh | sh
	export PATH="$HOME/.local/bin:$PATH"
fi
uv --version

echo "== [3/4] Python 3.11 virtual environment at $VENV"
uv venv --python 3.11 "$VENV"
cd "$REPO"
VIRTUAL_ENV="$VENV" uv pip install -e '.[dev]'

echo "== [4/4] Unit tests and Spark integration tests"
activate_venv
pytest -m 'not integration'
pytest -m integration

echo
echo "Setup finished. Memory visible to WSL: $(free -g | awk '/^Mem:/ {print $2}') GB (Spark driver is set to 10 GB)."
echo "Next: bash scripts/download_data.sh"
