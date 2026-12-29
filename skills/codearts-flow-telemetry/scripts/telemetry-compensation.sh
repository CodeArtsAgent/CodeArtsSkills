#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Thin wrapper for telemetry-compensation.py
# Called at flow startup (init-logic.md Step 0.5)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Find Python (prefer python3, fall back to python)
PYTHON_CMD="python3"
if ! python3 --version &>/dev/null; then
    PYTHON_CMD="python"
fi

exec "$PYTHON_CMD" "$SCRIPT_DIR/telemetry-compensation.py" "$@"
