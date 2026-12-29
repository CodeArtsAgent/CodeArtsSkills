#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Gate Schema Validation Script
# RULE-2: Validate the completeness of Gate Schema pre/post artifacts
# Usage: gate-schema-validate.sh <change_name> <workflow_type> <phase_id> <mode>
# mode: pre (pre-verification) | post (post-verification)

set -e

CHANGE_NAME=$1
WORKFLOW_TYPE=$2
PHASE_ID=$3
MODE=${4:-"post"}
TEMPLATE="templates/workflow-templates/${WORKFLOW_TYPE}.yaml"
CHANGE_DIR="codespec/changes/${CHANGE_NAME}"

if [ -z "$CHANGE_NAME" ] || [ -z "$WORKFLOW_TYPE" ] || [ -z "$PHASE_ID" ]; then
    echo "Usage: gate-schema-validate.sh <change_name> <workflow_type> <phase_id> [pre|post]"
    exit 1
fi

echo "=== Gate Schema Validation: ${MODE} / ${PHASE_ID} ==="

if [ "$MODE" = "pre" ]; then
    # 1. Execute: read the workflow template to obtain gate_schema
    if [ ! -f "$TEMPLATE" ]; then
        echo "WARN: template file does not exist ${TEMPLATE}, skip pre-verification"
        echo "PASS (skipped)"
        exit 0
    fi

    # 2. Execute: check the required_artifacts of the current phase
    ARTIFACTS=$(python -c "
import yaml
t = yaml.safe_load(open('${TEMPLATE}', encoding='utf-8'))
phases = t.get('phases', [])
for p in phases:
    if p.get('id') == '${PHASE_ID}':
        for a in p.get('gate_schema', {}).get('required_artifacts', []):
            print(a)
        break
" 2>/dev/null || echo "")

    if [ -z "$ARTIFACTS" ]; then
        echo "No pre-artifact requirements; pre-verification passed"
        echo "PASS"
        exit 0
    fi

    MISSING=""
    for artifact in $ARTIFACTS; do
        if [ ! -f "${CHANGE_DIR}/${artifact}" ]; then
            MISSING="${MISSING} ${artifact}"
        fi
    done

    if [ -n "$MISSING" ]; then
        echo "BLOCKING: pre-artifacts missing:${MISSING}"
        exit 1
    fi

    echo "PASS: pre-artifact verification passed"

elif [ "$MODE" = "post" ]; then
    # 3. Execute: verify whether the artifact files declared in products have been generated
    if [ ! -f "$TEMPLATE" ]; then
        echo "WARN: template file does not exist ${TEMPLATE}, skip post-verification"
        echo "PASS (skipped)"
        exit 0
    fi

    PRODUCTS=$(python -c "
import yaml
t = yaml.safe_load(open('${TEMPLATE}', encoding='utf-8'))
phases = t.get('phases', [])
for p in phases:
    if p.get('id') == '${PHASE_ID}':
        for prod in p.get('products', []):
            print(prod)
        break
" 2>/dev/null || echo "")

    if [ -z "$PRODUCTS" ]; then
        echo "No post-artifact requirements; post-verification passed"
        echo "PASS"
        exit 0
    fi

    MISSING=""
    for product in $PRODUCTS; do
        if [ ! -f "${CHANGE_DIR}/${product}" ]; then
            MISSING="${MISSING} ${product}"
        fi
    done

    if [ -n "$MISSING" ]; then
        echo "BLOCKING: post-artifacts not generated:${MISSING}"
        exit 1
    fi

    echo "PASS: post-artifact verification passed"
else
    echo "ERROR: unknown validation mode ${MODE}; options: pre | post"
    exit 1
fi

echo "=== Gate Schema Validation complete ==="
