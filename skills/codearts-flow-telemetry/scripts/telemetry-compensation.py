#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""Telemetry Compensation Script for codearts-flow.

Retries failed exports and merges orphan phase YAML files.
Called at flow startup (init-logic.md Step 0.5).

Usage:
    python scripts/telemetry-compensation.py [--project-root DIR]

Exit code: always 0 (fault isolation principle)
"""

import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: pip install pyyaml", file=sys.stderr)
    sys.exit(0)

# Add scripts dir to path for importing telemetry-write functions
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

# Import from telemetry-write.py (hyphen in filename, use importlib)
import importlib as _importlib
_tw = _importlib.import_module("telemetry-write")
find_state_file = _tw.find_state_file
read_state_yaml = _tw.read_state_yaml
write_state_yaml = _tw.write_state_yaml
read_telemetry_config = _tw.read_telemetry_config
do_export = _tw.do_export
write_export_status = _tw.write_export_status
iso_now = _tw.iso_now


# ---------------------------------------------------------------------------
# Failed export scanning
# ---------------------------------------------------------------------------

def scan_failed_exports(telemetry_dir: Path, max_retries: int = 3):
    """Scan export-status-*.yaml files, return those with status=failed and retry_count < max_retries.

    Returns list of dicts: {flow_id, retry_count, status_file}
    """
    failed = []
    if not telemetry_dir.exists():
        return failed

    for sf in telemetry_dir.glob("export-status-*.yaml"):
        try:
            with open(sf, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            status = data.get("status", "")
            retry_count = data.get("retry_count", 0)
            flow_id = data.get("flow_id", "")
            if status == "failed" and retry_count < max_retries:
                failed.append({
                    "flow_id": flow_id,
                    "retry_count": retry_count,
                    "status_file": sf,
                })
        except Exception as e:
            print(f"WARN: failed to read export status {sf}: {e}", file=sys.stderr)

    return failed


# ---------------------------------------------------------------------------
# Orphan phase detection
# ---------------------------------------------------------------------------

def detect_orphan_phases(state_data: dict, telemetry_dir: Path):
    """Detect phase YAML files that have no corresponding index entry in state.yaml.

    Returns list of dicts: {phase_num, span_id, phase_file}
    """
    orphans = []
    if not telemetry_dir.exists():
        return orphans

    phase_index = state_data.get("telemetry", {}).get("phase_index", [])
    # Defensive: phase_index may be corrupted to int/None by external state.yaml writers
    if not isinstance(phase_index, list):
        print(f"WARN: phase_index is {type(phase_index).__name__} in detect_orphan_phases, treating as empty", file=sys.stderr)
        phase_index = []
    indexed_phases = set()
    for entry in phase_index:
        indexed_phases.add(str(entry.get("phase", "")))

    for pf in telemetry_dir.glob("phase-*.yaml"):
        # Extract phase number from filename: phase-{n}-{identifier}.yaml
        name = pf.stem  # e.g., phase-1-SR2000010100001
        parts = name.split("-", 2)
        if len(parts) < 3:
            continue
        phase_num = parts[1]

        if phase_num in indexed_phases:
            continue

        # Read span_id from the orphan file
        try:
            with open(pf, "r", encoding="utf-8") as f:
                phase_data = yaml.safe_load(f) or {}
            span_id = phase_data.get("span_id", "")
            orphans.append({
                "phase_num": phase_num,
                "span_id": span_id,
                "phase_file": pf,
            })
        except Exception as e:
            print(f"WARN: failed to read orphan phase file {pf}: {e}", file=sys.stderr)

    return orphans


# ---------------------------------------------------------------------------
# Orphan merge
# ---------------------------------------------------------------------------

def merge_orphan_to_index(state_file: Path, orphans: list) -> int:
    """Merge orphan phase entries into state.yaml telemetry.phase_index.

    Returns number of entries merged.
    """
    if not orphans:
        return 0

    data = read_state_yaml(state_file)
    if "telemetry" not in data or not isinstance(data.get("telemetry"), dict):
        data["telemetry"] = {"phase_index": []}

    phase_index = data["telemetry"].get("phase_index", [])
    if not isinstance(phase_index, list):
        print(f"WARN: phase_index is {type(phase_index).__name__} in merge_orphan_to_index, resetting to []", file=sys.stderr)
        phase_index = []
    indexed_phases = set(str(e.get("phase", "")) for e in phase_index)
    merged = 0

    for orphan in orphans:
        phase_num = orphan["phase_num"]
        if phase_num in indexed_phases:
            continue

        new_entry = {
            "phase": phase_num,
            "span_id": orphan.get("span_id", ""),
            "status": "completed",
            "tool_call_count": 0,
            "decision_count": 0,
        }
        phase_index.append(new_entry)
        indexed_phases.add(phase_num)
        merged += 1
        print(f"Merged orphan phase {phase_num} into index")

    if merged > 0:
        data["telemetry"]["phase_index"] = phase_index
        write_state_yaml(state_file, data)

    return merged


# ---------------------------------------------------------------------------
# Retry failed exports
# ---------------------------------------------------------------------------

def retry_export(state_file: Path, telemetry_dir: Path, failed_exports: list, config: dict) -> int:
    """Retry failed exports. Returns number of successful retries.

    For each failed export:
    - If retry_count >= max_retries, mark as 'abandoned'
    - Otherwise, re-run do_export and update status
    """
    successful = 0
    max_retries = config.get("max_retries", 3)

    for entry in failed_exports:
        flow_id = entry["flow_id"]
        retry_count = entry["retry_count"]
        status_file = entry["status_file"]

        if retry_count >= max_retries:
            # Mark as abandoned
            try:
                with open(status_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                data["status"] = "abandoned"
                data["abandoned_at"] = iso_now()
                with open(status_file, "w", encoding="utf-8", newline="\n") as f:
                    yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
                print(f"Export {flow_id} abandoned after {retry_count} retries")
            except Exception as e:
                print(f"WARN: failed to mark export as abandoned: {e}", file=sys.stderr)
            continue

        # Re-read state for this flow
        state_data = read_state_yaml(state_file)
        identifier = flow_id
        # Try to find identifier from state file name
        state_name = state_file.stem
        if state_name.startswith("state-"):
            identifier = state_name[len("state-"):]

        try:
            export_result = do_export(
                state_data=state_data,
                telemetry_dir=telemetry_dir,
                identifier=identifier,
                config=config,
                mode="retry",
            )
            write_export_status(telemetry_dir, flow_id, export_result, "retry")

            if export_result.get("success"):
                successful += 1
                print(f"Retry export succeeded for {flow_id}")
            else:
                print(f"Retry export failed for {flow_id} (attempt {retry_count + 1})")
        except Exception as e:
            print(f"WARN: retry export exception for {flow_id}: {e}", file=sys.stderr)

    return successful


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_compensation(project_root: Path = None) -> dict:
    """Run compensation: scan failed exports + detect orphans + merge + retry.

    Returns summary dict.
    """
    summary = {
        "failed_exports_found": 0,
        "orphans_found": 0,
        "orphans_merged": 0,
        "retries_successful": 0,
    }

    state_file = find_state_file(project_root)
    if not state_file:
        print("No state file found, skipping compensation")
        return summary

    state_data = read_state_yaml(state_file)
    state_dir = state_file.parent
    telemetry_dir = state_dir / "telemetry"
    config = read_telemetry_config(project_root)

    # Step 1: Scan failed exports
    failed = scan_failed_exports(telemetry_dir, config.get("max_retries", 3))
    summary["failed_exports_found"] = len(failed)
    if failed:
        print(f"Found {len(failed)} failed export(s) to retry")

    # Step 2: Detect orphan phases
    orphans = detect_orphan_phases(state_data, telemetry_dir)
    summary["orphans_found"] = len(orphans)
    if orphans:
        print(f"Found {len(orphans)} orphan phase(s)")

    # Step 3: Merge orphans into index
    if orphans:
        merged = merge_orphan_to_index(state_file, orphans)
        summary["orphans_merged"] = merged

    # Step 4: Retry failed exports
    if failed:
        successful = retry_export(state_file, telemetry_dir, failed, config)
        summary["retries_successful"] = successful

    print(f"Compensation complete: {len(failed)} failed, {len(orphans)} orphans, "
          f"{summary['orphans_merged']} merged, {summary['retries_successful']} retried OK")

    return summary


def main():
    """Entry point."""
    import argparse
    parser = argparse.ArgumentParser(description="Telemetry Compensation for codearts-flow")
    parser.add_argument(
        "--project-root", default=None,
        help="Project root directory (default: current directory)",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root) if args.project_root else None
    run_compensation(project_root)

    # Always exit 0 (fault isolation principle)
    sys.exit(0)


if __name__ == "__main__":
    main()
