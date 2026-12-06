# Shared environment for the WSL helper scripts. Source this file; do not run it.
#
# Layout:
#   repo, data/raw and results/  stay in the Windows folder (visible from Explorer)
#   Python virtual environment   lives in the WSL home folder (fast Linux filesystem)

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="${ZEEK_VENV:-$HOME/.venvs/zeek-repro}"
export PATH="$HOME/.local/bin:$PATH"

# Use a JDK 17 if one is installed. zeek-repro refuses to start on any other version.
if [ -z "${JAVA_HOME:-}" ] || ! "$JAVA_HOME/bin/java" -version 2>&1 | grep -q 'version "17'; then
	for candidate in /usr/lib/jvm/java-17-openjdk-* /usr/lib/jvm/temurin-17-*; do
		if [ -x "$candidate/bin/java" ]; then
			export JAVA_HOME="$candidate"
			break
		fi
	done
fi

# Keep Spark's scratch files (shuffle and cached blocks) on the WSL disk. On distros
# where /tmp is RAM-backed (tmpfs), the default location eats memory during a run.
export SPARK_LOCAL_DIRS="${SPARK_LOCAL_DIRS:-$HOME/.cache/zeek-repro-spark}"
mkdir -p "$SPARK_LOCAL_DIRS"

activate_venv() {
	if [ ! -x "$VENV/bin/zeek-repro" ]; then
		echo "ERROR: $VENV is missing. Run: bash scripts/wsl_setup.sh" >&2
		return 1
	fi
	# shellcheck disable=SC1091
	source "$VENV/bin/activate"
}
