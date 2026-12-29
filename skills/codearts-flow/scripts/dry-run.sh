#!/usr/bin/env bash
# codearts-flow dry-run command
# Usage: dry-run [quick|full|deep] [--flow TYPE] [--phase N] [--verbose]

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TEST_DIR="$PROJECT_ROOT/tests/dry-run"

LEVEL="${1:-quick}"
shift 2>/dev/null || true

# Parse options
FLOW=""
PHASE=""
VERBOSE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --flow)   FLOW="$2"; shift 2 ;;
        --phase)  PHASE="$2"; shift 2 ;;
        --verbose) VERBOSE="-v"; shift ;;
        --full)   LEVEL="full"; shift ;;
        --deep)   LEVEL="deep"; shift ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

# Build pytest path selector
if [ -n "$FLOW" ]; then
    FLOW_FILTER="-k $FLOW"
else
    FLOW_FILTER=""
fi

if [ -n "$PHASE" ]; then
    PHASE_FILTER="-k phase_${PHASE}"
else
    PHASE_FILTER=""
fi

echo "=== codearts-flow dry-run [$LEVEL] ==="
echo ""

cd "$PROJECT_ROOT"

case "$LEVEL" in
    quick)
        python -m pytest "$TEST_DIR/l1_structure/" "$TEST_DIR/l2_contract/" \
            $VERBOSE $FLOW_FILTER $PHASE_FILTER \
            --tb=short -q 2>/dev/null || \
        python -m pytest "$TEST_DIR/l1_structure/" "$TEST_DIR/l2_contract/" \
            $VERBOSE $FLOW_FILTER $PHASE_FILTER --tb=short
        ;;

    full)
        python -m pytest "$TEST_DIR/l1_structure/" "$TEST_DIR/l2_contract/" "$TEST_DIR/l3_full_mock/" \
            $VERBOSE $FLOW_FILTER $PHASE_FILTER \
            --tb=short -q 2>/dev/null || \
        python -m pytest "$TEST_DIR/l1_structure/" "$TEST_DIR/l2_contract/" "$TEST_DIR/l3_full_mock/" \
            $VERBOSE $FLOW_FILTER $PHASE_FILTER --tb=short
        ;;

    deep)
        # Phase 1: All static + mock tests
        python -m pytest "$TEST_DIR/" \
            $VERBOSE $FLOW_FILTER $PHASE_FILTER --tb=short

        # Phase 2: Model validation (prompt user)
        echo ""
        echo "=== L3e Model Validation ==="
        echo "Static tests complete. For deep model validation, run in Agent:"
        echo "  skill(name='codearts-flow-dry-run', args='scope=all')"
        ;;

    *)
        echo "Unknown level: $LEVEL"
        echo "Usage: dry-run [quick|full|deep] [--flow TYPE] [--phase N] [--verbose]"
        exit 1
        ;;
esac
