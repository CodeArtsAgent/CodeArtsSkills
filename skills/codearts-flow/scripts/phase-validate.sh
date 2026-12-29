#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Phase Validation Script
# Validate the artifact completeness of each workflow phase
# Usage: phase-validate.sh <change_name> <workflow_type> <phase_id> [state_file]
# phase_id: P1-P8 (requirement_dev), B1-B7 (bug_fix), E1-E3 (emergency_fix), Q1-Q4 (quick_iteration)

set -e

CHANGE_NAME=$1
WORKFLOW_TYPE=$2
PHASE_ID=$3
STATE_FILE=${4:-""}
CHANGE_DIR="codespec/changes/${CHANGE_NAME}"

if [ -z "$CHANGE_NAME" ] || [ -z "$WORKFLOW_TYPE" ] || [ -z "$PHASE_ID" ]; then
    echo "Usage: phase-validate.sh <change_name> <workflow_type> <phase_id> [state_file]"
    exit 1
fi

echo "=== Phase Validation: ${WORKFLOW_TYPE} / ${PHASE_ID} ==="

case "${WORKFLOW_TYPE}" in
  "requirement_dev")
    case "${PHASE_ID}" in
      "P1")
        [ ! -f "${CHANGE_DIR}/proposal.md" ] && echo "BLOCKING: proposal.md was not generated" && exit 1
        [ ! -f "${CHANGE_DIR}/delta-spec.md" ] && echo "BLOCKING: delta-spec.md was not generated" && exit 1
        echo "PASS: PHASE-01 requirement phase validation passed"
        ;;
      "P2")
        [ ! -f "${CHANGE_DIR}/delta-design.md" ] && echo "BLOCKING: delta-design.md was not generated" && exit 1
        [ ! -f "${CHANGE_DIR}/validation-design.md" ] && echo "BLOCKING: validation-design.md was not generated" && exit 1
        echo "PASS: PHASE-02 design phase validation passed"
        ;;
      "P3")
        [ ! -f "${CHANGE_DIR}/tasks.md" ] && echo "BLOCKING: tasks.md was not generated" && exit 1
        echo "PASS: PHASE-03 development phase validation passed"
        ;;
      "P4")
        [ ! -f "${CHANGE_DIR}/validation-result.yaml" ] && echo "BLOCKING: validation-result.yaml was not generated" && exit 1
        echo "PASS: PHASE-04 code check phase validation passed"
        ;;
      "P5")
        grep -q 'completed' "codespec/.codespec.yaml" || { echo "BLOCKING: review not completed"; exit 1; }
        echo "PASS: PHASE-05 review phase validation passed"
        ;;
      "P6")
        [ ! -f "${CHANGE_DIR}/test-report.md" ] && echo "BLOCKING: test-report.md was not generated" && exit 1
        echo "PASS: PHASE-06 testing phase validation passed"
        ;;
      "P7")
        [ ! -f "codespec/archive/${CHANGE_NAME}/merge-log.md" ] && echo "BLOCKING: archive not completed" && exit 1
        echo "PASS: PHASE-07 archive phase validation passed"
        ;;
      "P8")
        if [ -z "$STATE_FILE" ]; then echo "BLOCKING: missing state_file parameter"; exit 1; fi
        mr_status=$(python -c "import yaml; print(yaml.safe_load(open('${STATE_FILE}', encoding='utf-8')).get('mr_merge_status',''))")
        [ "$mr_status" != "merged" ] && echo "BLOCKING: MR not merged" && exit 1
        echo "PASS: PHASE-08 MR phase validation passed"
        ;;
      *)
        echo "ERROR: unknown phase ${PHASE_ID} for requirement_dev"
        exit 1
        ;;
    esac
    ;;
  "bug_fix")
    case "${PHASE_ID}" in
      "B1")
        [ ! -f "${CHANGE_DIR}/bug-analysis.md" ] && echo "BLOCKING: bug-analysis.md was not generated" && exit 1
        echo "PASS: BUGFIX-01 issue localization phase validation passed"
        ;;
      "B2")
        if ! git diff --quiet HEAD 2>/dev/null; then
            echo "Code change validation passed"
        elif [ -f "${CHANGE_DIR}/fix-design.md" ]; then
            echo "Fix approach validation passed"
        else
            echo "BLOCKING: phase B2 produced no code changes or fix approach" && exit 1
        fi
        echo "PASS: BUGFIX-02 fix development phase validation passed"
        ;;
      "B3")
        [ ! -f "${CHANGE_DIR}/fix-validation.yaml" ] && echo "BLOCKING: fix-validation.yaml was not generated" && exit 1
        echo "PASS: BUGFIX-03 fix validation phase validation passed"
        ;;
      "B4")
        grep -q 'completed' "codespec/.codespec.yaml" || { echo "BLOCKING: review not completed"; exit 1; }
        echo "PASS: BUGFIX-04 review phase validation passed"
        ;;
      "B5")
        [ ! -f "${CHANGE_DIR}/test-report.md" ] && echo "BLOCKING: test-report.md was not generated" && exit 1
        echo "PASS: BUGFIX-05 test validation phase validation passed"
        ;;
      "B6")
        [ ! -f "codespec/archive/${CHANGE_NAME}/merge-log.md" ] && echo "BLOCKING: archive not completed" && exit 1
        echo "PASS: BUGFIX-06 archive phase validation passed"
        ;;
      "B7")
        if [ -z "$STATE_FILE" ]; then echo "BLOCKING: missing state_file parameter"; exit 1; fi
        mr_status=$(python -c "import yaml; print(yaml.safe_load(open('${STATE_FILE}', encoding='utf-8')).get('mr_merge_status',''))")
        [ "$mr_status" != "merged" ] && echo "BLOCKING: MR not merged" && exit 1
        echo "PASS: BUGFIX-07 MR phase validation passed"
        ;;
      *)
        echo "ERROR: unknown phase ${PHASE_ID} for bug_fix"
        exit 1
        ;;
    esac
    ;;
  "emergency_fix")
    case "${PHASE_ID}" in
      "E1")
        [ ! -f "${CHANGE_DIR}/bug-analysis.md" ] && echo "BLOCKING: bug-analysis.md was not generated" && exit 1
        echo "PASS: EMERGENCY-01 emergency localization phase validation passed"
        ;;
      "E2")
        if ! git diff --quiet HEAD 2>/dev/null; then
            echo "Emergency fix code change validation passed"
        else
            echo "BLOCKING: phase E2 produced no code changes" && exit 1
        fi
        echo "PASS: EMERGENCY-02 emergency fix phase validation passed"
        ;;
      "E3")
        [ ! -f "${CHANGE_DIR}/test-report.md" ] && echo "BLOCKING: test-report.md was not generated" && exit 1
        echo "PASS: EMERGENCY-03 emergency verification phase validation passed"
        ;;
      *)
        echo "ERROR: unknown phase ${PHASE_ID} for emergency_fix"
        exit 1
        ;;
    esac
    ;;
  "quick_iteration")
    case "${PHASE_ID}" in
      "Q1")
        [ ! -f "${CHANGE_DIR}/delta-design.md" ] && echo "BLOCKING: delta-design.md was not generated" && exit 1
        echo "PASS: QUICK-01 quick design phase validation passed"
        ;;
      "Q2")
        if ! git diff --quiet HEAD 2>/dev/null; then
            echo "Quick development code change validation passed"
        else
            echo "BLOCKING: phase Q2 produced no code changes" && exit 1
        fi
        echo "PASS: QUICK-02 quick development phase validation passed"
        ;;
      "Q3")
        [ ! -f "${CHANGE_DIR}/test-report.md" ] && echo "BLOCKING: test-report.md was not generated" && exit 1
        echo "PASS: QUICK-03 quick verification phase validation passed"
        ;;
      "Q4")
        if [ -z "$STATE_FILE" ]; then echo "BLOCKING: missing state_file parameter"; exit 1; fi
        mr_status=$(python -c "import yaml; print(yaml.safe_load(open('${STATE_FILE}', encoding='utf-8')).get('mr_merge_status',''))")
        [ "$mr_status" != "merged" ] && echo "BLOCKING: MR not merged" && exit 1
        echo "PASS: QUICK-04 quick delivery phase validation passed"
        ;;
      *)
        echo "ERROR: unknown phase ${PHASE_ID} for quick_iteration"
        exit 1
        ;;
    esac
    ;;
  *)
    echo "ERROR: unknown workflow type ${WORKFLOW_TYPE}"
    exit 1
    ;;
esac

echo "=== Phase Validation complete ==="
