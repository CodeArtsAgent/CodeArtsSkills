#!/usr/bin/env python3
"""Step 6 Audit Script — Validates post-processing compliance for codearts-flow v3.0.

Checks that all 8 sub-steps (6.1-6.8) of the central post-processing phase
have produced the expected artifacts. Outputs a structured audit result.

Exit codes:
  0 = All checks pass
  1 = Blocking items missing (6.1/6.2/6.3)
  2 = Non-blocking items missing (6.4-6.8)
"""

import sys
import os
import glob
import yaml
from pathlib import Path


def find_state_file() -> Path | None:
    """Find the most recent state.yaml file."""
    state_dir = Path(".codearts-flow/state")
    if not state_dir.exists():
        return None
    candidates = sorted(state_dir.rglob("state-*.yaml"), key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None


def find_codespec(change_name: str) -> Path | None:
    """Find .codespec.yaml for the given change_name."""
    codespec = Path(f"codespec/changes/{change_name}/.codespec.yaml")
    return codespec if codespec.exists() else None


def check_state_yaml(state_path: Path) -> dict:
    """Check 6.1: state.yaml updated with phase-specific fields."""
    result = {"step": "6.1", "name": "state.yaml update", "blocking": True}
    if not state_path or not state_path.exists():
        result["status"] = "fail"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    required_fields = ["flowId", "currentPhase", "currentPhaseName", "history", "workflow_type"]
    missing = [f for f in required_fields if f not in state]
    if missing:
        result["status"] = "fail"
        result["detail"] = f"Missing fields: {missing}"
    else:
        result["status"] = "pass"
        result["detail"] = f"currentPhase={state.get('currentPhase')}"
    return result


def check_telemetry(state_path: Path) -> dict:
    """Check 6.2: telemetry phase YAML file exists."""
    result = {"step": "6.2", "name": "telemetry write", "blocking": True}
    if not state_path or not state_path.exists():
        result["status"] = "fail"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    current_phase = state.get("currentPhase", 0)
    # Look for phase YAML in telemetry/ directory
    telemetry_dir = Path("telemetry")
    if not telemetry_dir.exists():
        result["status"] = "fail"
        result["detail"] = f"telemetry/ directory not found"
        return result

    phase_files = list(telemetry_dir.glob(f"phase-{current_phase}-*.yaml"))
    if not phase_files:
        # Also check previous phase (since currentPhase may have been incremented)
        prev_phase = max(0, current_phase - 1)
        phase_files = list(telemetry_dir.glob(f"phase-{prev_phase}-*.yaml"))

    if phase_files:
        result["status"] = "pass"
        result["detail"] = f"Found {phase_files[0].name}"
    else:
        result["status"] = "fail"
        result["detail"] = f"No phase-{current_phase}-*.yaml found in telemetry/"
    return result


def check_codespec(state_path: Path) -> dict:
    """Check 6.3: .codespec.yaml updated."""
    result = {"step": "6.3", "name": ".codespec.yaml update", "blocking": True}
    if not state_path or not state_path.exists():
        result["status"] = "fail"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    change_name = state.get("change_name", "")
    codespec_path = find_codespec(change_name)
    if not codespec_path:
        result["status"] = "fail"
        result["detail"] = f".codespec.yaml not found for change_name={change_name}"
        return result

    with open(codespec_path, "r", encoding="utf-8") as f:
        codespec = yaml.safe_load(f)

    phases = codespec.get("phases", {})
    completed_phases = [k for k, v in phases.items() if v == "completed"]
    if completed_phases:
        result["status"] = "pass"
        result["detail"] = f"Completed phases: {completed_phases}"
    else:
        result["status"] = "warning"
        result["detail"] = "No completed phases in .codespec.yaml"
    return result


def check_memory_mcp(state_path: Path) -> dict:
    """Check 6.4: Memory MCP updated (non-blocking, best-effort check)."""
    result = {"step": "6.4", "name": "Memory MCP update", "blocking": False}
    # Memory MCP is external; we can only check if state.yaml has the flowId
    if not state_path or not state_path.exists():
        result["status"] = "skip"
        result["detail"] = "state.yaml not found, cannot verify"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    if state.get("flowId"):
        result["status"] = "pass"
        result["detail"] = f"flowId={state['flowId']} present (MCP update assumed)"
    else:
        result["status"] = "warning"
        result["detail"] = "flowId missing in state.yaml"
    return result


def check_notification(state_path: Path) -> dict:
    """Check 6.5: Notification sent or skipped (non-blocking)."""
    result = {"step": "6.5", "name": "notification sending", "blocking": False}
    if not state_path or not state_path.exists():
        result["status"] = "skip"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    notification_enabled = state.get("notification_enabled", False)
    if notification_enabled:
        result["status"] = "pass"
        result["detail"] = "notification_enabled=true (assumed sent)"
    else:
        reason = state.get("notification_disabled_reason", "unknown")
        result["status"] = "pass"
        result["detail"] = f"notification_enabled=false, reason={reason}"
    return result


def check_semantic_snapshot(state_path: Path) -> dict:
    """Check 6.6: Semantic snapshot created (non-blocking)."""
    result = {"step": "6.6", "name": "semantic snapshot creation", "blocking": False}
    if not state_path or not state_path.exists():
        result["status"] = "skip"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    flow_id = state.get("flowId", "")
    snapshot_dir = Path(f".codearts-flow/semantic-snapshots/{flow_id}")
    if snapshot_dir.exists():
        snapshots = list(snapshot_dir.glob("snapshot-*.yaml"))
        if snapshots:
            result["status"] = "pass"
            result["detail"] = f"Found {len(snapshots)} snapshot(s)"
        else:
            result["status"] = "warning"
            result["detail"] = "Snapshot directory exists but no snapshots found"
    else:
        result["status"] = "warning"
        result["detail"] = "Snapshot directory not found"
    return result


def check_core_memory(state_path: Path) -> dict:
    """Check 6.7: core_memory updated (non-blocking)."""
    result = {"step": "6.7", "name": "core_memory update", "blocking": False}
    if not state_path or not state_path.exists():
        result["status"] = "skip"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    core_memory = state.get("core_memory", "")
    if core_memory and len(core_memory) > 0:
        result["status"] = "pass"
        result["detail"] = f"core_memory present ({len(core_memory)} chars)"
    else:
        result["status"] = "warning"
        result["detail"] = "core_memory empty or missing"
    return result


def check_compaction_snapshot(state_path: Path) -> dict:
    """Check 6.8: Compaction recovery snapshot created (non-blocking)."""
    result = {"step": "6.8", "name": "compaction snapshot", "blocking": False}
    if not state_path or not state_path.exists():
        result["status"] = "skip"
        result["detail"] = "state.yaml not found"
        return result

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    flow_id = state.get("flowId", "")
    snapshot_dir = Path(f".codearts-flow/semantic-snapshots/{flow_id}")
    if snapshot_dir.exists():
        compaction_snapshots = list(snapshot_dir.glob("snapshot-*-compaction.yaml"))
        if compaction_snapshots:
            result["status"] = "pass"
            result["detail"] = f"Found {len(compaction_snapshots)} compaction snapshot(s)"
        else:
            result["status"] = "warning"
            result["detail"] = "No compaction snapshots found"
    else:
        result["status"] = "warning"
        result["detail"] = "Snapshot directory not found"
    return result


def main():
    state_path = find_state_file()
    if not state_path:
        print("## Step 6 Audit: FAILED")
        print("- state.yaml not found in .codearts-flow/state/")
        sys.exit(1)

    with open(state_path, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)

    current_phase = state.get("currentPhase", "?")
    current_phase_name = state.get("currentPhaseName", "?")

    checks = [
        check_state_yaml(state_path),
        check_telemetry(state_path),
        check_codespec(state_path),
        check_memory_mcp(state_path),
        check_notification(state_path),
        check_semantic_snapshot(state_path),
        check_core_memory(state_path),
        check_compaction_snapshot(state_path),
    ]

    # Print audit report
    print(f"## Step 6 Audit: Phase {current_phase} ({current_phase_name})")
    print(f"  State file: {state_path}")
    print()

    blocking_fail = False
    non_blocking_fail = False
    pass_count = 0

    for check in checks:
        step = check["step"]
        name = check["name"]
        status = check["status"]
        detail = check["detail"]
        blocking = check["blocking"]

        if status == "pass":
            symbol = "\u2713"
            pass_count += 1
        elif status == "warning":
            symbol = "\u26a0"
            if blocking:
                blocking_fail = True
            else:
                non_blocking_fail = True
        else:  # fail
            symbol = "\u2717"
            if blocking:
                blocking_fail = True
            else:
                non_blocking_fail = True

        print(f"- [{step}] {name}: {symbol} {detail}")

    print()
    total = len(checks)
    print(f"Result: {pass_count}/{total} complete", end="")
    missing = [c["step"] for c in checks if c["status"] != "pass"]
    if missing:
        print(f", missing: {', '.join(missing)}")
    else:
        print()

    if blocking_fail:
        sys.exit(1)
    elif non_blocking_fail:
        sys.exit(2)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
