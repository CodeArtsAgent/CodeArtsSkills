#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Checkpoint verification
# Usage: verify-checkpoint.sh <state_file> <checkpoint_type>

STATE_FILE=$1
CHECKPOINT_TYPE=$2

case $CHECKPOINT_TYPE in
  "pre-check")
    [ ! -f "$STATE_FILE" ] && echo "BLOCKING: state file does not exist" && exit 1

    for field in flowId flowType currentPhase; do
      jq -e ".${field}" "$STATE_FILE" >/dev/null || \
        echo "BLOCKING: missing field $field" && exit 1
    done
    ;;

  "post-verify")
    phase=$(jq -r ".currentPhase" "$STATE_FILE")
    product=".codearts-flow/acceptance/*/acceptance-*.md"

    [ ! -f "$product" ] && \
      echo "BLOCKING: artifacts not generated" && exit 1
    ;;
esac

echo "CHECKPOINT PASSED"
exit 0
