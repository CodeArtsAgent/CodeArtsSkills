#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# subagent-check.sh - Determine whether subagent concurrent execution is suitable
# Output: use_subagent=true/false

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Step 1: Count tasks
task_count=0
if [ -f "$SKILL_ROOT/tasks.md" ]; then
    task_count=$(grep -c "^- Task" "$SKILL_ROOT/tasks.md" || true)
fi

# Step 2: Check task dependencies
has_dependency=0
if [ -f "$SKILL_ROOT/tasks.md" ]; then
    has_dependency=$(grep -c "Dependencies:" "$SKILL_ROOT/tasks.md" || true)
fi

# Step 3: Read executionMode
executionMode="standard"
stateFile=$(ls -t "$SKILL_ROOT/.codearts-flow/state/"*/state-*.yaml 2>/dev/null | head -1)
if [ -n "$stateFile" ]; then
    executionMode=$(python3 -c "
import yaml, sys
try:
    data = yaml.safe_load(open('$stateFile', encoding='utf-8'))
    print(data.get('executionMode', 'standard'))
except Exception:
    print('standard')
" 2>/dev/null || echo "standard")
fi

# Step 4: Determine whether subagent execution is suitable
if [ "$task_count" -ge 3 ] && [ "$has_dependency" -eq 0 ] && [ "$executionMode" != "interactive" ]; then
    echo "Suitable for subagent concurrent execution"
    echo "use_subagent=true"
else
    echo "Not suitable for concurrency; degrading to sequential execution"
    echo "use_subagent=false"
fi
