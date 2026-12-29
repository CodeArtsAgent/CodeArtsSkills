#!/usr/bin/env bash
# subagent-dry-run.sh - Dry-run verification of subagent integration without actually executing phases
# Usage: bash scripts/subagent-dry-run.sh [subagent_name]
# If subagent_name is not specified, all registered subagents are verified

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || echo ".")"

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PASS=0
FAIL=0
WARN=0

log_pass() { echo -e "${GREEN}[PASS]${NC} $1"; PASS=$((PASS+1)); }
log_fail() { echo -e "${RED}[FAIL]${NC} $1"; FAIL=$((FAIL+1)); }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; WARN=$((WARN+1)); }
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }

echo "========================================"
echo "  Subagent Dry-Run Verification"
echo "========================================"
echo ""

# ===== 1. Project-level configuration check =====
log_info "=== 1. Project-level configuration check ==="

CONFIG_FILE="$PROJECT_DIR/.codearts-flow/config.yaml"
REGISTRY_FILE="$PROJECT_DIR/.codearts-flow/subagent-registry.yaml"

if test -f "$CONFIG_FILE"; then
    log_pass "config.yaml exists: $CONFIG_FILE"
    # Check the template_ref field
    if grep -q "template_ref:" "$CONFIG_FILE" 2>/dev/null; then
        TEMPLATE_REF=$(grep "template_ref:" "$CONFIG_FILE" | grep -v "^#" | sed 's/^[^:]*://' | tr -d '"' | tr -d "'" | xargs)
        if [[ -n "$TEMPLATE_REF" ]]; then
            log_pass "template_ref = $TEMPLATE_REF"

            # Verify that the custom template file exists
            TEMPLATE_FILE="$PROJECT_DIR/.codearts-flow/workflows/${TEMPLATE_REF}.yaml"
            if test -f "$TEMPLATE_FILE"; then
                log_pass "Custom template file exists: $TEMPLATE_FILE"
            else
                log_fail "Custom template file does not exist: $TEMPLATE_FILE"
            fi
        else
            log_warn "template_ref is empty (will use the builtin template + subagent registry)"
        fi
    else
        log_warn "config.yaml has no template_ref field (will use the builtin template)"
    fi
else
    log_warn "config.yaml does not exist (will use the builtin template)"
fi

if test -f "$REGISTRY_FILE"; then
    log_pass "subagent-registry.yaml exists: $REGISTRY_FILE"
    SUBAGENT_COUNT=$(grep -c "^  - name:" "$REGISTRY_FILE" 2>/dev/null || echo "0")
    log_info "Number of registered subagents: $SUBAGENT_COUNT"
else
    log_warn "subagent-registry.yaml does not exist (no registered subagents)"
fi

echo ""

# ===== 2. Manifest Schema validation =====
log_info "=== 2. Manifest Schema validation ==="

SUBAGENTS_DIR="$PROJECT_DIR/.codearts-flow/subagents"
TARGET_SUBAGENT="${1:-}"

validate_manifest() {
    local manifest_path="$1"
    local subagent_name="$(basename "$(dirname "$manifest_path")")"

    log_info "Validating subagent: $subagent_name"

    # Check apiVersion
    if grep -q "apiVersion:" "$manifest_path"; then
        log_pass "  apiVersion field exists"
    else
        log_fail "  apiVersion field is missing"
    fi

    # Check kind
    if grep -q "kind: SubagentManifest" "$manifest_path"; then
        log_pass "  kind = SubagentManifest"
    else
        log_fail "  kind field is missing or is not SubagentManifest"
    fi

    # Check metadata.name
    if grep -q "name:" "$manifest_path"; then
        log_pass "  metadata.name field exists"
    else
        log_fail "  metadata.name field is missing"
    fi

    # Check phase_bindings
    if grep -q "phase_bindings:" "$manifest_path"; then
        log_pass "  phase_bindings field exists"

        # Check the action type
        local action=$(grep "mode:" "$manifest_path" | head -1 | sed "s/^[^:]*://" | tr -d '"' | tr -d "'" | xargs)
        if [[ "$action" == "insert" || "$action" == "replace" ]]; then
            log_pass "  action = $action (valid)"
        else
            log_fail "  action = $action (invalid; should be insert or replace)"
        fi

        # Check after_phase (mandatory for insert)
        if [[ "$action" == "insert" ]]; then
            if grep -q "after_phase:" "$manifest_path" || grep -q "after_phase" "$manifest_path"; then
                log_pass "  after_phase field exists (required in insert mode)"
            else
                log_fail "  after_phase field is missing (required in insert mode)"
            fi
        fi
    else
        log_fail "  phase_bindings field is missing"
    fi

    # Check input_contract
    if grep -q "input_contract:" "$manifest_path"; then
        log_pass "  input_contract field exists"
    else
        log_warn "  input_contract field is missing (will use an empty contract)"
    fi

    # Check output_contract
    if grep -q "output_contract:" "$manifest_path"; then
        log_pass "  output_contract field exists"
    else
        log_warn "  output_contract field is missing (will use an empty contract)"
    fi

    # Check execution
    if grep -q "execution:" "$manifest_path"; then
        log_pass "  execution field exists"
        local exec_mode=$(grep "mode:" "$manifest_path" | tail -1 | sed "s/^[^:]*://" | tr -d '"' | tr -d "'" | xargs)
        if [[ "$exec_mode" == "local" || "$exec_mode" == "mcp" ]]; then
            log_pass "  execution.mode = $exec_mode (valid)"
        else
            log_fail "  execution.mode = $exec_mode (invalid; should be local or mcp)"
        fi
    else
        log_fail "  execution field is missing"
    fi

    # Check isolation
    if grep -q "isolation:" "$manifest_path"; then
        log_pass "  isolation field exists"
        local iso_level=$(grep "level:" "$manifest_path" | head -1 | sed "s/^[^:]*://" | tr -d '"' | tr -d "'" | xargs)
        if [[ "$iso_level" == "none" || "$iso_level" == "worktree" || "$iso_level" == "container" ]]; then
            log_pass "  isolation.level = $iso_level (valid)"
        else
            log_fail "  isolation.level = $iso_level (invalid; should be none/worktree/container)"
        fi
    else
        log_warn "  isolation field is missing (default none)"
    fi

    echo ""
}

if test -d "$SUBAGENTS_DIR"; then
    FOUND_MANIFESTS=0
    for manifest in "$SUBAGENTS_DIR"/*/manifest.yaml; do
        if test -f "$manifest"; then
            local_name="$(basename "$(dirname "$manifest")")"
            if [[ -z "$TARGET_SUBAGENT" || "$local_name" == "$TARGET_SUBAGENT" ]]; then
                validate_manifest "$manifest"
                FOUND_MANIFESTS=$((FOUND_MANIFESTS+1))
            fi
        fi
    done

    if [[ $FOUND_MANIFESTS -eq 0 ]]; then
        if [[ -n "$TARGET_SUBAGENT" ]]; then
            log_warn "The specified subagent was not found: $TARGET_SUBAGENT"
        else
            log_warn "No manifest.yaml files found"
        fi
    fi
else
    log_warn "The subagents directory does not exist: $SUBAGENTS_DIR"
fi

# ===== 3. Contract validation (simulated) =====
log_info "=== 3. Contract validation (simulated) ==="

# Check whether there is an active change whose contract can be validated
STATE_DIR="$PROJECT_DIR/.codearts-flow/state"
if test -d "$STATE_DIR"; then
    LATEST_STATE=$(find "$STATE_DIR" -name "*.yaml" -type f 2>/dev/null | sort -r | head -1)
    if [[ -n "$LATEST_STATE" ]]; then
        CHANGE_NAME=$(grep "change_name:" "$LATEST_STATE" | head -1 | sed "s/^[^:]*://" | tr -d '"' | tr -d "'" | xargs)
        if [[ -n "$CHANGE_NAME" ]]; then
            CHANGES_DIR="$PROJECT_DIR/codespec/changes/$CHANGE_NAME"
            log_info "Active change detected: $CHANGE_NAME"

            # Check input_contract for each subagent
            for manifest in "$SUBAGENTS_DIR"/*/manifest.yaml; do
                if test -f "$manifest"; then
                    subagent_name="$(basename "$(dirname "$manifest")")"
                    if [[ -z "$TARGET_SUBAGENT" || "$subagent_name" == "$TARGET_SUBAGENT" ]]; then
                        log_info "Checking the input_contract of $subagent_name..."

                        # Extract required_artifacts
                        in_input_contract=false
                        in_required=false
                        while IFS= read -r line; do
                            if [[ "$line" == *"input_contract:"* ]]; then
                                in_input_contract=true
                            elif $in_input_contract && [[ "$line" == *"required_artifacts:"* ]]; then
                                in_required=true
                            elif $in_required && [[ "$line" == *"-"* ]]; then
                                artifact=$(echo "$line" | sed 's/.*- *//' | tr -d '"' | tr -d "'")
                                if test -f "$CHANGES_DIR/$artifact"; then
                                    log_pass "  required_artifact '$artifact' exists"
                                else
                                    log_fail "  required_artifact '$artifact' does not exist (codespec/changes/$CHANGE_NAME/$artifact)"
                                fi
                            elif $in_required && [[ "$line" != *"-"* ]] && [[ "$line" != *" "* ]]; then
                                in_required=false
                                in_input_contract=false
                            fi
                        done < "$manifest"
                    fi
                fi
            done
        else
            log_warn "Unable to read change_name from state.yaml"
        fi
    else
        log_warn "No active state.yaml file found (skip contract validation)"
    fi
else
    log_warn "The state directory does not exist (skip contract validation)"
fi

echo ""

# ===== 4. Conflict detection =====
log_info "=== 4. Conflict detection ==="

# Collect all phase_id values
declare -A PHASE_MAP
for manifest in "$SUBAGENTS_DIR"/*/manifest.yaml; do
    if test -f "$manifest"; then
        subagent_name="$(basename "$(dirname "$manifest")")"
        if [[ -z "$TARGET_SUBAGENT" || "$subagent_name" == "$TARGET_SUBAGENT" ]]; then
            # Extract phase_id
            phase_id=$(grep "phase_id:" "$manifest" | head -1 | sed "s/^[^:]*://" | tr -d '"' | tr -d "'" | xargs)
            if [[ -n "$phase_id" ]]; then
                if [[ -n "${PHASE_MAP[$phase_id]:-}" ]]; then
                    log_fail "phase_id conflict: '$phase_id' is used by both ${PHASE_MAP[$phase_id]} and $subagent_name"
                else
                    PHASE_MAP[$phase_id]="$subagent_name"
                    log_pass "phase_id '$phase_id' is used by $subagent_name (no conflict)"
                fi
            fi
        fi
    fi
done

echo ""

# ===== 5. Summary =====
echo "========================================"
echo "  Dry-Run validation results summary"
echo "========================================"
echo -e "  ${GREEN}PASS${NC}: $PASS"
echo -e "  ${RED}FAIL${NC}: $FAIL"
echo -e "  ${YELLOW}WARN${NC}: $WARN"
echo ""

if [[ $FAIL -gt 0 ]]; then
    echo -e "${RED}FAIL items exist; fix them before running the actual flow${NC}"
    exit 1
elif [[ $WARN -gt 0 ]]; then
    echo -e "${YELLOW}WARN items exist; they do not affect flow execution but are worth attention${NC}"
    exit 0
else
    echo -e "${GREEN}All validations passed; the actual flow can be executed${NC}"
    exit 0
fi
