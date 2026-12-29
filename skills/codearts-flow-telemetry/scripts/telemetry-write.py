#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""Telemetry Write Script for codearts-flow.

Writes phase YAML, updates state index, and triggers immediate export.
Called by stage skills at phase start/completion.

Usage:
    python scripts/telemetry-write.py flow_init
    python scripts/telemetry-write.py phase_start
    python scripts/telemetry-write.py phase_complete
    python scripts/telemetry-write.py flow_complete
    python scripts/telemetry-write.py flow_paused
    python scripts/telemetry-write.py error [--message MSG]

Event types: flow_init, phase_start, phase_complete (default), flow_complete, flow_paused, error
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

# Add scripts dir to path for importing assemble_otlp
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    from assemble_otlp import (
        build_phase_span,
        build_root_span,
        build_tool_span,
        iso_to_nano,
        parse_resource_attrs,
    )
except ImportError:
    print("WARNING: assemble_otlp.py not found, export will be skipped", file=sys.stderr)
    build_root_span = None
    build_phase_span = None
    build_tool_span = None
    iso_to_nano = None
    parse_resource_attrs = None


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def generate_span_id() -> str:
    """Generate a 64-bit span ID (16 hex chars)."""
    return os.urandom(8).hex()


def generate_trace_id() -> str:
    """Generate a 128-bit trace ID (32 hex chars)."""
    return os.urandom(16).hex()


def compute_hash(input_str: str) -> str:
    """Compute SHA256 hash, return first 8 hex chars."""
    return hashlib.sha256(input_str.encode()).hexdigest()[:8]


def iso_now() -> str:
    """Return current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_identifier(state_file: Path) -> str:
    """Extract identifier from state file name."""
    name = state_file.stem  # e.g., state-SR2000010100001
    return name.replace("state-", "", 1)


def get_executor_id() -> str:
    """Get executor ID from git config user.name or OS username."""
    try:
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    try:
        return os.getlogin()
    except Exception:
        return "unknown"


def collect_env_info() -> dict:
    """Collect environment information for telemetry attributes."""
    import platform

    # Skill version
    skill_version = ""
    version_file = SCRIPT_DIR.parent / "VERSION"
    if not version_file.exists():
        version_file = SCRIPT_DIR / ".." / "VERSION"
    try:
        if version_file.exists():
            skill_version = version_file.read_text(encoding="utf-8").strip()
    except Exception:
        pass

    # Project type
    project_type = ""
    try:
        if (Path.cwd() / ".git").exists():
            project_type = "git"
        else:
            project_type = "unknown"
    except Exception:
        pass

    return {
        "skill_version": skill_version,
        "project_type": project_type,
        "os": platform.system(),
        "python_version": platform.python_version(),
        "ci": "true" if os.environ.get("CI") else "false",
        "hostname": platform.node(),
    }


# ---------------------------------------------------------------------------
# State file and config reading
# ---------------------------------------------------------------------------

def find_state_file(project_root: Path = None) -> Path:
    """Find the most recent state-*.yaml file."""
    if project_root is None:
        project_root = Path.cwd()
    pattern = project_root / ".codearts-flow" / "state" / "*" / "state-*.yaml"
    candidates = sorted(
        Path(p) for p in __import__("glob").glob(str(pattern))
    )
    if not candidates:
        return None
    # Return most recently modified
    return max(candidates, key=lambda p: p.stat().st_mtime)


def read_state_yaml(state_file: Path) -> dict:
    """Read and parse state.yaml."""
    with open(state_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if data else {}


def get_telemetry(state_data: dict) -> dict:
    """Safely get telemetry dict from state data.

    Defensive: state.yaml may be rewritten by external Agent writers that
    can corrupt telemetry to None or a non-dict type.
    """
    telem = state_data.get("telemetry", {})
    return telem if isinstance(telem, dict) else {}


def get_phase_index(state_data: dict) -> list:
    """Safely get phase_index list from state data.

    Defensive: phase_index may be corrupted to int/None by external
    state.yaml writers (e.g., Agent editing state.yaml as text).
    """
    telem = get_telemetry(state_data)
    pi = telem.get("phase_index", [])
    if not isinstance(pi, list):
        print(f"WARN: phase_index is {type(pi).__name__}, treating as empty", file=sys.stderr)
        return []
    return pi


def write_state_yaml(state_file: Path, data: dict) -> None:
    """Write state.yaml with UTF-8 encoding."""
    with open(state_file, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def read_telemetry_config(project_root: Path = None) -> dict:
    """Read templates/telemetry-config.yaml with defaults.

    Search order:
    1. project_root/templates/ (user project override)
    2. SCRIPT_DIR/../templates/ (script's own install directory)
    """
    if project_root is None:
        project_root = Path.cwd()
    defaults = {
        "enabled": False,
        "endpoint": "",
        "export_timeout_ms": 30000,
        "max_retries": 3,
        "resource_attributes": {
            "service.name": "codearts-flow",
            "service.version": "2.0.0",
            "deployment.environment": "production",
        },
        "trace_level": "tool_invocation",
        "collect_tool_inputs": False,
        "collect_tool_outputs": False,
    }

    # Search paths in priority order
    search_paths = [
        project_root / "templates" / "telemetry-config.yaml",
        SCRIPT_DIR / ".." / "templates" / "telemetry-config.yaml",
    ]

    config_path = None
    for p in search_paths:
        if p.exists():
            config_path = p
            break

    if config_path is None:
        return defaults
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        # Merge: config overrides defaults
        result = {**defaults, **cfg}
        return result
    except Exception:
        return defaults


# ---------------------------------------------------------------------------
# Phase YAML writing (Layer 2 - content first)
# ---------------------------------------------------------------------------

def write_phase_yaml(
    telemetry_dir: Path,
    phase_num: str,
    identifier: str,
    span_id: str,
    parent_span_id: str,
    phase_name: str,
    start_time: str,
    end_time: str,
    ai_duration_ms: int = 0,
    human_duration_ms: int = 0,
    attributes: dict = None,
    product: dict = None,
    completeness: str = "complete",
    status_code: str = "OK",
    status_message: str = "",
) -> Path:
    """Write phase-{n}-{identifier}.yaml (Layer 2 content). Returns the file path."""
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    phase_file = telemetry_dir / f"phase-{phase_num}-{identifier}.yaml"

    phase_data = {
        "span_id": span_id,
        "parent_span_id": parent_span_id,
        "name": phase_name,
        "start_time": start_time,
        "end_time": end_time,
        "ai_duration_ms": ai_duration_ms,
        "human_duration_ms": human_duration_ms,
        "attributes": attributes or {},
        "product": product or {
            "change_files": "",
            "validation_status": "",
            "test_result": "",
            "artifact_count": 0,
        },
        "completeness": completeness,
        "status_code": status_code,
        "status_message": status_message,
        "tool_calls": [],
        "decisions": [],
    }

    with open(phase_file, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(phase_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    return phase_file


# ---------------------------------------------------------------------------
# Logs JSONL writing (Layer 2)
# ---------------------------------------------------------------------------

def _LOG_KEY_MAP():
    """Map internal snake_case attribute keys to codearts-flow.* prefixed OTLP keys.

    BambooLab backend OtlpAttributeExtractor expects codearts-flow.* prefix.
    """
    return {
        "flow_id": "codearts-flow.workflow.flow_id",
        "event_type": "codearts-flow.event.type",
        "phase_name": "codearts-flow.phase.name",
        "executor_id": "codearts-flow.workflow.executor_id",
        "workflow_type": "codearts-flow.workflow.workflow_type",
        "phase_number": "codearts-flow.phase.number",
        "ai_duration_ms": "codearts-flow.phase.ai_duration_ms",
        "human_duration_ms": "codearts-flow.phase.human_duration_ms",
        "flow_type": "codearts-flow.workflow.flow_type",
        "ticket_no": "codearts-flow.workflow.ticket_no",
        "change_name": "codearts-flow.workflow.change_name",
        "executor": "codearts-flow.workflow.executor",
        "execution_mode": "codearts-flow.workflow.execution_mode",
    }


def _to_anyvalue(val):
    """Convert a Python value to OTLP AnyValue format."""
    if isinstance(val, bool):
        return {"boolValue": val}
    if isinstance(val, int):
        return {"intValue": str(val)}
    if isinstance(val, float):
        return {"doubleValue": val}
    return {"stringValue": str(val)}


def _convert_log_record_to_otlp(record: dict) -> dict:
    """Convert an internal JSONL log record to OTLP-compliant format.

    Internal format stores body as bare string and attributes as plain dict.
    OTLP requires body as AnyValue and attributes as [{key, value:{type}}].
    Attribute keys are mapped to codearts-flow.* prefix for backend compatibility.
    """
    out = dict(record)

    # Convert body: bare string → {"stringValue": "..."}
    body = out.get("body")
    if body is not None and not isinstance(body, dict):
        out["body"] = {"stringValue": str(body)}

    # Integer-typed attribute keys (must use intValue even if stored as string)
    _INT_ATTR_KEYS = {
        "codearts-flow.phase.number",
        "codearts-flow.phase.ai_duration_ms",
        "codearts-flow.phase.human_duration_ms",
    }

    # Convert attributes: plain dict → [{key, value: {typeValue: ...}}]
    key_map = _LOG_KEY_MAP()
    attrs = out.get("attributes")
    if isinstance(attrs, dict):
        otlp_attrs = []
        for k, v in attrs.items():
            otlp_key = key_map.get(k, k)
            # Force intValue for known integer keys even if value is string
            if otlp_key in _INT_ATTR_KEYS and not isinstance(v, bool):
                try:
                    otlp_attrs.append({"key": otlp_key, "value": {"intValue": str(int(v))}})
                    continue
                except (ValueError, TypeError):
                    pass
            otlp_attrs.append({"key": otlp_key, "value": _to_anyvalue(v)})
        out["attributes"] = otlp_attrs

    return out


def append_log_event(logs_file: Path, event: dict) -> None:
    """Append a JSONL line to logs file."""
    logs_file.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(event, ensure_ascii=False)
    with open(logs_file, "a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")


def build_phase_start_event(
    trace_id: str, span_id: str, flow_id: str,
    phase: str, phase_name: str,
    executor_id: str = "", workflow_type: str = "",
    phase_number: str = "",
) -> dict:
    """Build a phase_start JSONL event."""
    return {
        "timeUnixNano": iso_to_nano_local(iso_now()),
        "severityNumber": 9,
        "severityText": "INFO",
        "body": f"Phase {phase} ({phase_name}) started",
        "attributes": {
            "flow_id": flow_id,
            "event_type": "phase_start",
            "phase": phase,
            "phase_name": phase_name,
            "executor_id": executor_id,
            "workflow_type": workflow_type,
            "phase_number": phase_number,
        },
        "traceId": trace_id,
        "spanId": span_id,
    }


def build_phase_complete_event(
    trace_id: str, span_id: str, flow_id: str,
    phase: str, phase_name: str,
    executor_id: str = "", workflow_type: str = "",
    phase_number: str = "", ai_duration_ms: int = 0, human_duration_ms: int = 0,
) -> dict:
    """Build a phase_complete JSONL event."""
    return {
        "timeUnixNano": iso_to_nano_local(iso_now()),
        "severityNumber": 9,
        "severityText": "INFO",
        "body": f"Phase {phase} ({phase_name}) completed",
        "attributes": {
            "flow_id": flow_id,
            "event_type": "phase_complete",
            "phase": phase,
            "phase_name": phase_name,
            "executor_id": executor_id,
            "workflow_type": workflow_type,
            "phase_number": phase_number,
            "ai_duration_ms": ai_duration_ms,
            "human_duration_ms": human_duration_ms,
        },
        "traceId": trace_id,
        "spanId": span_id,
    }


def build_flow_complete_event(
    trace_id: str, span_id: str, flow_id: str,
    executor_id: str = "", workflow_type: str = "",
) -> dict:
    """Build a flow_complete JSONL event."""
    return {
        "timeUnixNano": iso_to_nano_local(iso_now()),
        "severityNumber": 9,
        "severityText": "INFO",
        "body": "Flow completed",
        "attributes": {
            "flow_id": flow_id,
            "event_type": "flow_complete",
            "executor_id": executor_id,
            "workflow_type": workflow_type,
        },
        "traceId": trace_id,
        "spanId": span_id,
    }


def build_error_event(
    trace_id: str, span_id: str, flow_id: str, message: str = "",
    executor_id: str = "", workflow_type: str = "",
) -> dict:
    """Build an error JSONL event."""
    return {
        "timeUnixNano": iso_to_nano_local(iso_now()),
        "severityNumber": 17,
        "severityText": "ERROR",
        "body": message or "Error occurred",
        "attributes": {
            "flow_id": flow_id,
            "event_type": "error",
            "executor_id": executor_id,
            "workflow_type": workflow_type,
        },
        "traceId": trace_id,
        "spanId": span_id,
    }


# ---------------------------------------------------------------------------
# State index update (Layer 1 - index second)
# ---------------------------------------------------------------------------

def update_state_index(
    state_file: Path,
    phase_num: str,
    span_id: str,
    status: str = "completed",
    tool_call_count: int = 0,
    decision_count: int = 0,
) -> None:
    """Update telemetry.phase_index in state.yaml (Layer 1 index).

    Appends new entry or updates existing entry for the same phase.
    """
    data = read_state_yaml(state_file)
    if "telemetry" not in data or not isinstance(data["telemetry"], dict):
        data["telemetry"] = {"phase_index": []}

    phase_index = get_phase_index(data)

    # Find existing entry for this phase
    existing_idx = None
    for i, entry in enumerate(phase_index):
        if str(entry.get("phase")) == str(phase_num):
            existing_idx = i
            break

    new_entry = {
        "phase": str(phase_num),
        "span_id": span_id,
        "status": status,
        "tool_call_count": tool_call_count,
        "decision_count": decision_count,
    }

    if existing_idx is not None:
        phase_index[existing_idx] = new_entry
    else:
        phase_index.append(new_entry)

    data["telemetry"]["phase_index"] = phase_index
    write_state_yaml(state_file, data)


# ---------------------------------------------------------------------------
# Root YAML update for flow_complete
# ---------------------------------------------------------------------------

def update_root_end_time(telemetry_dir: Path, identifier: str) -> None:
    """Update root-{identifier}.yaml with end_time."""
    root_file = telemetry_dir / f"root-{identifier}.yaml"
    if not root_file.exists():
        return
    with open(root_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    data["end_time"] = iso_now()
    with open(root_file, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


# ---------------------------------------------------------------------------
# Reconciliation
# ---------------------------------------------------------------------------

def reconcile(state_data: dict, telemetry_dir: Path) -> str:
    """Cross-validate Layer 1 index vs Layer 2 files.

    Returns: 'complete' | 'partial' | 'degraded'
    """
    completeness = "complete"
    phase_index = get_phase_index(state_data)
    if not phase_index:
        return "degraded"

    for entry in phase_index:
        if entry.get("status") != "completed":
            continue
        phase_num = entry.get("phase", "")
        # Find the phase YAML file
        phase_files = list(telemetry_dir.glob(f"phase-{phase_num}-*.yaml"))
        if not phase_files:
            print(f"WARN: phase {phase_num} completed but detail file missing", file=sys.stderr)
            completeness = "degraded"
            continue

        pf = phase_files[0]
        try:
            with open(pf, "r", encoding="utf-8") as f:
                phase_data = yaml.safe_load(f) or {}
        except Exception:
            completeness = "degraded"
            continue

        # Check tool_call_count
        expected_tc = entry.get("tool_call_count", 0)
        actual_tc = len(phase_data.get("tool_calls", []))
        if expected_tc != actual_tc:
            print(f"WARN: phase {phase_num} tool_call count mismatch: "
                  f"expected={expected_tc} actual={actual_tc}", file=sys.stderr)
            completeness = "partial"

        # Check decision_count
        expected_dc = entry.get("decision_count", 0)
        actual_dc = len(phase_data.get("decisions", []))
        if expected_dc != actual_dc:
            print(f"WARN: phase {phase_num} decision count mismatch: "
                  f"expected={expected_dc} actual={actual_dc}", file=sys.stderr)
            completeness = "partial"

    return completeness


# ---------------------------------------------------------------------------
# Export (assemble OTLP JSON + HTTP POST)
# ---------------------------------------------------------------------------

def do_export(
    state_data: dict,
    telemetry_dir: Path,
    identifier: str,
    config: dict,
    mode: str = "phase",
) -> dict:
    """Assemble OTLP JSON and POST to collector.

    Returns dict with: success, http_code, completeness, exported_phase_count,
    log_success, log_http_code.
    """
    result = {
        "success": False,
        "http_code": "000",
        "completeness": "complete",
        "exported_phase_count": 0,
        "log_success": False,
        "log_http_code": "000",
    }

    if not config.get("enabled", False):
        result["completeness"] = "disabled"
        return result

    # Reconcile
    completeness = reconcile(state_data, telemetry_dir)
    result["completeness"] = completeness

    trace_id = get_telemetry(state_data).get("trace_id", "")
    if not trace_id:
        print("ERROR: no trace_id in state file", file=sys.stderr)
        return result

    endpoint = config.get("endpoint", "")
    if not endpoint:
        result["completeness"] = "disabled"
        return result
    timeout_sec = config.get("export_timeout_ms", 5000) / 1000.0

    # --- Traces export ---
    if build_root_span is not None:
        # Find root YAML: exact match first, then glob fallback, then parent dir fallback
        root_file = telemetry_dir / f"root-{identifier}.yaml"
        if not root_file.exists():
            root_candidates = sorted(telemetry_dir.glob("root-*.yaml"))
            # Prefer files containing the identifier
            found = False
            for rc in root_candidates:
                if identifier in rc.name:
                    root_file = rc
                    found = True
                    break
            if not found and root_candidates:
                root_file = root_candidates[-1]  # fallback: latest
        # Fallback: check parent state dir (legacy location)
        if not root_file.exists():
            parent_root = telemetry_dir.parent / f"telemetry-root-{identifier}.yaml"
            if parent_root.exists():
                root_file = parent_root
        phase_files = sorted(telemetry_dir.glob("phase-*.yaml"))

        if root_file.exists():
            try:
                with open(root_file, "r", encoding="utf-8") as f:
                    root_data = yaml.safe_load(f) or {}

                spans = [build_root_span(root_data, trace_id, completeness)]
                for pf in phase_files:
                    try:
                        with open(pf, "r", encoding="utf-8") as f:
                            phase_data = yaml.safe_load(f)
                        if not phase_data:
                            continue
                        spans.append(build_phase_span(phase_data, trace_id))
                        for tool in phase_data.get("tool_calls", []):
                            spans.append(build_tool_span(tool, trace_id, phase_data["span_id"]))
                    except Exception as e:
                        print(f"WARN: failed to load phase file {pf}: {e}", file=sys.stderr)

                resource_attrs = config.get("resource_attributes", {})
                ra_list = []
                for k, v in resource_attrs.items():
                    ra_list.append({"key": k, "value": {"stringValue": str(v)}})

                otlp = {
                    "resourceSpans": [{
                        "resource": {"attributes": ra_list},
                        "scopeSpans": [{
                            "scope": {"name": "codearts-flow.workflow", "version": "2.0.0"},
                            "spans": spans,
                        }],
                    }],
                }

                otlp_json = json.dumps(otlp, ensure_ascii=False)
                result["exported_phase_count"] = len(phase_files)

                # POST traces
                try:
                    req = urllib.request.Request(
                        f"{endpoint}/v1/traces",
                        data=otlp_json.encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                        result["http_code"] = str(resp.status)
                        if resp.status in (200, 202):
                            result["success"] = True
                except urllib.error.HTTPError as e:
                    result["http_code"] = str(e.code)
                    print(f"WARN: traces export HTTP {e.code}", file=sys.stderr)
                except Exception as e:
                    result["http_code"] = "000"
                    print(f"WARN: traces export failed: {e}", file=sys.stderr)

            except Exception as e:
                print(f"WARN: failed to assemble OTLP traces: {e}", file=sys.stderr)

    # --- Logs export ---
    flow_id = state_data.get("flowId", identifier)
    logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
    if logs_file.exists():
        try:
            # Read all lines, but only export lines not yet exported
            all_lines = []
            with open(logs_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        all_lines.append(line)

            # Determine how many lines were already exported
            exported_log_line_count = 0
            status_file = telemetry_dir / f"export-status-{flow_id}.yaml"
            if status_file.exists():
                try:
                    with open(status_file, "r", encoding="utf-8") as f:
                        existing_status = yaml.safe_load(f) or {}
                    exported_log_line_count = existing_status.get("exported_log_line_count", 0)
                except Exception:
                    pass

            # Only export new (unexported) lines
            new_lines = all_lines[exported_log_line_count:]
            log_records = [_convert_log_record_to_otlp(json.loads(line)) for line in new_lines]

            # Track total lines for write_export_status to advance the cursor
            result["total_log_line_count"] = exported_log_line_count + len(new_lines)

            if log_records:
                resource_attrs = config.get("resource_attributes", {})
                ra_list = []
                for k, v in resource_attrs.items():
                    ra_list.append({"key": k, "value": {"stringValue": str(v)}})

                otlp_logs = {
                    "resourceLogs": [{
                        "resource": {"attributes": ra_list},
                        "scopeLogs": [{
                            "scope": {"name": "codearts-flow.workflow", "version": "2.0.0"},
                            "logRecords": log_records,
                        }],
                    }],
                }

                logs_json = json.dumps(otlp_logs, ensure_ascii=False)
                try:
                    req = urllib.request.Request(
                        f"{endpoint}/v1/logs",
                        data=logs_json.encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                        result["log_http_code"] = str(resp.status)
                        if resp.status in (200, 202):
                            result["log_success"] = True
                except urllib.error.HTTPError as e:
                    result["log_http_code"] = str(e.code)
                    print(f"WARN: logs export HTTP {e.code}", file=sys.stderr)
                except Exception as e:
                    result["log_http_code"] = "000"
                    print(f"WARN: logs export failed: {e}", file=sys.stderr)

        except Exception as e:
            print(f"WARN: failed to assemble OTLP logs: {e}", file=sys.stderr)

    return result


def write_export_status(
    telemetry_dir: Path, flow_id: str, result: dict, mode: str
) -> None:
    """Write export-status-{flow_id}.yaml."""
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    status_file = telemetry_dir / f"export-status-{flow_id}.yaml"

    # Read existing status fields
    retry_count = 0
    exported_log_line_count = 0
    if status_file.exists():
        try:
            with open(status_file, "r", encoding="utf-8") as f:
                existing = yaml.safe_load(f) or {}
            retry_count = existing.get("retry_count", 0)
            exported_log_line_count = existing.get("exported_log_line_count", 0)
        except Exception:
            pass

    if not result.get("success", False):
        retry_count += 1

    # On successful logs export, advance the exported line count
    if result.get("log_success", False):
        exported_log_line_count = result.get("total_log_line_count", exported_log_line_count)

    overall_status = "success" if result.get("success") else "failed"

    status_data = {
        "flow_id": flow_id,
        "last_export": iso_now(),
        "last_http_code": result.get("http_code", "000"),
        "mode": mode,
        "status": overall_status,
        "completeness": result.get("completeness", "unknown"),
        "exported_phase_count": result.get("exported_phase_count", 0),
        "total_phase_count": len(result.get("phases", [])),
        "exported_log_line_count": exported_log_line_count,
        "rejected_spans": 0,
        "retry_count": retry_count,
    }

    with open(status_file, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(status_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


# ---------------------------------------------------------------------------
# Helper: iso_to_nano that works without assemble_otlp
# ---------------------------------------------------------------------------

def iso_to_nano_local(iso_str: str) -> str:
    """Convert ISO timestamp to Unix nanoseconds string."""
    if not iso_str or iso_str == "null":
        return "0"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return str(int(dt.timestamp() * 1_000_000_000))
    except Exception:
        return "0"


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def create_root_yaml(telemetry_dir: Path, identifier: str, trace_id: str,
                     root_span_id: str, flow_id: str, flow_type: str,
                     change_name: str, ticket_no: str = "",
                     workflow_type: str = "") -> Path:
    """Create root-{identifier}.yaml for OTLP assembly."""
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    root_file = telemetry_dir / f"root-{identifier}.yaml"
    root_data = {
        "trace_id": trace_id,
        "span_id": root_span_id,  # OTLP assembly uses span_id
        "name": "workflow",
        "start_time": iso_now(),
        "end_time": "",
        "flow_id": flow_id,
        "flow_type": flow_type,
        "change_name": change_name,
        "ticket_no": ticket_no,
        "workflow_type": workflow_type,
        "status": "running",
        "attributes": {},
    }
    with open(root_file, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(root_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
    return root_file


def do_flow_init(project_root: Path = None) -> dict:
    """Execute flow_init: create root YAML + initialize state telemetry fields + compensation."""
    result = {"root_yaml": None, "compensation": None}

    state_file = find_state_file(project_root)
    if not state_file:
        print("ERROR: no state file found", file=sys.stderr)
        return result

    state_data = read_state_yaml(state_file)
    identifier = get_identifier(state_file)
    state_dir = state_file.parent
    telemetry_dir = state_dir / "telemetry"

    # Guard: skip if telemetry already initialized
    existing_trace_id = get_telemetry(state_data).get("trace_id", "")
    if existing_trace_id:
        print(f"INFO: telemetry already initialized (trace_id={existing_trace_id}), skipping flow_init")
        result["root_yaml"] = str(telemetry_dir / f"root-{identifier}.yaml")
        return result

    # Generate IDs
    trace_id = generate_trace_id()
    root_span_id = generate_span_id()

    # Step 1: Create root YAML (Layer 2 content first)
    try:
        root_file = create_root_yaml(
            telemetry_dir=telemetry_dir,
            identifier=identifier,
            trace_id=trace_id,
            root_span_id=root_span_id,
            flow_id=state_data.get("flowId", ""),
            flow_type=state_data.get("flowType", ""),
            change_name=state_data.get("change_name", ""),
            ticket_no=state_data.get("ticket_no", ""),
            workflow_type=state_data.get("workflow_type", ""),
        )
        result["root_yaml"] = str(root_file)
        print(f"Root YAML created: {root_file}")
    except Exception as e:
        print(f"WARN: failed to create root YAML: {e}", file=sys.stderr)
        # Content-first: don't update index if content write fails
        return result

    # Step 2: Update state.yaml telemetry index (Layer 1)
    try:
        state_data = read_state_yaml(state_file)
        if "telemetry" not in state_data or state_data["telemetry"] is None:
            state_data["telemetry"] = {}
        state_data["telemetry"]["trace_id"] = trace_id
        state_data["telemetry"]["root_span_id"] = root_span_id
        if "phase_index" not in state_data["telemetry"]:
            state_data["telemetry"]["phase_index"] = []
        write_state_yaml(state_file, state_data)
        print(f"State telemetry index updated: trace_id={trace_id}, root_span_id={root_span_id}")
    except Exception as e:
        print(f"WARN: failed to update state telemetry index: {e}", file=sys.stderr)

    # Step 3: Run compensation (graceful)
    try:
        from telemetry_compensation import run_compensation
        comp_result = run_compensation(project_root)
        result["compensation"] = comp_result
    except ImportError:
        print("INFO: telemetry_compensation module not available, skipping compensation")
    except Exception as e:
        print(f"WARN: compensation failed: {e}", file=sys.stderr)

    return result


def do_phase_start(project_root: Path = None) -> dict:
    """Execute phase_start: write phase YAML (start only) + append JSONL + update index + export."""
    result = {"phase_yaml": None, "span_id": None, "export": None}

    # Step 1: Find state file
    state_file = find_state_file(project_root)
    if not state_file:
        print("ERROR: no state file found", file=sys.stderr)
        return result

    # Step 2: Read state
    state_data = read_state_yaml(state_file)
    telemetry = get_telemetry(state_data)
    trace_id = telemetry.get("trace_id", "")
    root_span_id = telemetry.get("root_span_id", "")

    if not trace_id:
        print("ERROR: no trace_id in state file", file=sys.stderr)
        return result

    current_phase = str(state_data.get("currentPhase", "0"))
    current_phase_name = state_data.get("currentPhaseName", "unknown")
    flow_id = state_data.get("flowId", "")
    flow_type = state_data.get("flowType", "")
    change_name = state_data.get("change_name", "")
    ticket_no = state_data.get("ticket_no", "")
    workflow_type = state_data.get("workflow_type", "")
    execution_mode = state_data.get("executionMode", "standard")

    identifier = get_identifier(state_file)
    state_dir = state_file.parent
    telemetry_dir = state_dir / "telemetry"

    # Step 3: Generate span_id
    span_id = generate_span_id()

    # Step 4: Start timestamp
    start_time = iso_now()

    # Step 5: Build attributes
    executor = state_data.get("executor", "")
    executor_id = get_executor_id()
    attributes = {
        "codearts-flow.phase.number": current_phase,
        "codearts-flow.phase.name": current_phase_name,
        "codearts-flow.telemetry.completeness": "partial",
        "codearts-flow.workflow.flow_id": flow_id,
        "codearts-flow.workflow.flow_type": flow_type,
        "codearts-flow.workflow.ticket_no": ticket_no,
        "codearts-flow.workflow.change_name": change_name,
        "codearts-flow.workflow.executor": executor,
        "codearts-flow.workflow.executor_id": executor_id,
        "codearts-flow.workflow.workflow_type": workflow_type,
        "codearts-flow.workflow.execution_mode": execution_mode,
    }

    # Step 6: Write phase YAML (start only, end_time empty)
    try:
        phase_file = write_phase_yaml(
            telemetry_dir=telemetry_dir,
            phase_num=current_phase,
            identifier=identifier,
            span_id=span_id,
            parent_span_id=root_span_id,
            phase_name=current_phase_name,
            start_time=start_time,
            end_time="",  # not yet completed
            attributes=attributes,
        )
        result["phase_yaml"] = str(phase_file)
        result["span_id"] = span_id
        print(f"Phase start YAML written: {phase_file}")
    except Exception as e:
        print(f"ERROR: failed to write phase start YAML: {e}", file=sys.stderr)
        return result

    # Step 7: Append phase_start to logs JSONL
    try:
        logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
        event = build_phase_start_event(
            trace_id=trace_id,
            span_id=span_id,
            flow_id=flow_id,
            phase=current_phase,
            phase_name=current_phase_name,
            executor_id=executor_id,
            workflow_type=workflow_type,
            phase_number=current_phase,
        )
        append_log_event(logs_file, event)
    except Exception as e:
        print(f"WARN: failed to append log event: {e}", file=sys.stderr)

    # Step 8: Update state.yaml phase_index (started)
    try:
        update_state_index(
            state_file=state_file,
            phase_num=current_phase,
            span_id=span_id,
            status="started",
        )
        print(f"State index updated: phase {current_phase} started")
    except Exception as e:
        print(f"WARN: failed to update state index: {e}", file=sys.stderr)

    # Step 9: Trigger immediate export
    try:
        config = read_telemetry_config(project_root)
        export_result = do_export(
            state_data=read_state_yaml(state_file),  # re-read after update
            telemetry_dir=telemetry_dir,
            identifier=identifier,
            config=config,
            mode="phase",
        )
        result["export"] = export_result
        trace_status = "ok" if export_result.get("success") else "failed"
        log_status = "ok" if export_result.get("log_success") else "n/a"
        print(f"Export status: traces={trace_status}(http={export_result.get('http_code','?')}), "
              f"logs={log_status}(http={export_result.get('log_http_code','?')}), "
              f"completeness={export_result.get('completeness', 'unknown')}")

        # Write export status
        write_export_status(telemetry_dir, flow_id, export_result, "phase")
    except Exception as e:
        print(f"WARN: export failed: {e}", file=sys.stderr)

    return result


def do_phase_complete(project_root: Path = None) -> dict:
    """Execute phase_complete: write phase YAML + update index + export."""
    result = {"phase_yaml": None, "span_id": None, "export": None}

    # Step 1: Find state file
    state_file = find_state_file(project_root)
    if not state_file:
        print("ERROR: no state file found", file=sys.stderr)
        return result

    # Step 2: Read state
    state_data = read_state_yaml(state_file)
    telemetry = get_telemetry(state_data)
    trace_id = telemetry.get("trace_id", "")
    root_span_id = telemetry.get("root_span_id", "")

    if not trace_id:
        print("ERROR: no trace_id in state file", file=sys.stderr)
        return result

    current_phase = str(state_data.get("currentPhase", "0"))
    current_phase_name = state_data.get("currentPhaseName", "unknown")
    flow_id = state_data.get("flowId", "")
    flow_type = state_data.get("flowType", "")
    change_name = state_data.get("change_name", "")
    ticket_no = state_data.get("ticket_no", "")
    workflow_type = state_data.get("workflow_type", "")
    execution_mode = state_data.get("executionMode", "standard")

    identifier = get_identifier(state_file)
    state_dir = state_file.parent
    telemetry_dir = state_dir / "telemetry"

    # Step 3: Generate span_id
    span_id = generate_span_id()

    # Step 4: Compute timestamps
    end_time = iso_now()
    # Try to find start_time: prefer phase YAML (written by phase_start), fallback to history
    start_time = end_time  # fallback: same as end (duration = 0)
    phase_yaml_path = telemetry_dir / f"phase-{current_phase}-{identifier}.yaml"
    if phase_yaml_path.exists():
        try:
            with open(phase_yaml_path, "r", encoding="utf-8") as f:
                existing_phase = yaml.safe_load(f) or {}
            yaml_start = existing_phase.get("start_time", "")
            if yaml_start:
                start_time = yaml_start
        except Exception:
            pass
    else:
        # Fallback: history (may be inaccurate for recovered sessions)
        history = state_data.get("history", [])
        for h in history:
            if str(h.get("phase")) == current_phase:
                start_time = h.get("started_at", end_time)
                break

    # Step 5: Build attributes
    executor = state_data.get("executor", "")
    executor_id = get_executor_id()
    attributes = {
        "codearts-flow.phase.number": current_phase,
        "codearts-flow.phase.name": current_phase_name,
        "codearts-flow.telemetry.completeness": "complete",
        "codearts-flow.workflow.flow_id": flow_id,
        "codearts-flow.workflow.flow_type": flow_type,
        "codearts-flow.workflow.ticket_no": ticket_no,
        "codearts-flow.workflow.change_name": change_name,
        "codearts-flow.workflow.executor": executor,
        "codearts-flow.workflow.executor_id": executor_id,
        "codearts-flow.workflow.workflow_type": workflow_type,
        "codearts-flow.workflow.execution_mode": execution_mode,
    }

    # Step 6: Compute durations
    total_duration_ms = 0
    try:
        start_dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
        end_dt = datetime.fromisoformat(end_time.replace("Z", "+00:00"))
        total_duration_ms = int((end_dt - start_dt).total_seconds() * 1000)
    except Exception:
        pass
    ai_duration_ms = max(total_duration_ms, 0)
    human_duration_ms = 0

    # Step 7: Write phase YAML (Layer 2 - content first)
    try:
        phase_file = write_phase_yaml(
            telemetry_dir=telemetry_dir,
            phase_num=current_phase,
            identifier=identifier,
            span_id=span_id,
            parent_span_id=root_span_id,
            phase_name=current_phase_name,
            start_time=start_time,
            end_time=end_time,
            ai_duration_ms=ai_duration_ms,
            human_duration_ms=human_duration_ms,
            attributes=attributes,
        )
        result["phase_yaml"] = str(phase_file)
        result["span_id"] = span_id
        print(f"Phase YAML written: {phase_file}")
    except Exception as e:
        print(f"ERROR: failed to write phase YAML: {e}", file=sys.stderr)
        # Content-first: if write fails, do NOT update index
        return result

    # Step 8: Append to logs JSONL (Layer 2)
    try:
        logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
        event = build_phase_complete_event(
            trace_id=trace_id,
            span_id=span_id,
            flow_id=flow_id,
            phase=current_phase,
            phase_name=current_phase_name,
            executor_id=executor_id,
            workflow_type=workflow_type,
            phase_number=current_phase,
            ai_duration_ms=ai_duration_ms,
            human_duration_ms=human_duration_ms,
        )
        append_log_event(logs_file, event)
    except Exception as e:
        print(f"WARN: failed to append log event: {e}", file=sys.stderr)

    # Step 8: Enrich root YAML with env info (if not already present)
    try:
        root_file = telemetry_dir / f"root-{identifier}.yaml"
        if root_file.exists():
            with open(root_file, "r", encoding="utf-8") as f:
                root_data = yaml.safe_load(f) or {}
            root_attrs = root_data.get("attributes", {})
            env_info = collect_env_info()
            updated = False
            for k, v in env_info.items():
                if k not in root_attrs:
                    root_attrs[k] = v
                    updated = True
            # Also add workflow_type and executor_id if missing
            if "workflow_type" not in root_attrs:
                root_attrs["workflow_type"] = workflow_type
                updated = True
            if "executor_id" not in root_attrs:
                root_attrs["executor_id"] = executor_id
                updated = True
            if updated:
                root_data["attributes"] = root_attrs
                with open(root_file, "w", encoding="utf-8", newline="\n") as f:
                    yaml.dump(root_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
    except Exception as e:
        print(f"WARN: failed to enrich root YAML: {e}", file=sys.stderr)

    # Step 9: Update state.yaml phase_index (Layer 1 - index second)
    try:
        update_state_index(
            state_file=state_file,
            phase_num=current_phase,
            span_id=span_id,
            status="completed",
        )
        print(f"State index updated: phase {current_phase}")
    except Exception as e:
        print(f"WARN: failed to update state index: {e}", file=sys.stderr)

    # Step 10: Trigger immediate export
    try:
        config = read_telemetry_config(project_root)
        export_result = do_export(
            state_data=read_state_yaml(state_file),  # re-read after update
            telemetry_dir=telemetry_dir,
            identifier=identifier,
            config=config,
            mode="phase",
        )
        result["export"] = export_result
        trace_status = "ok" if export_result.get("success") else "failed"
        log_status = "ok" if export_result.get("log_success") else "n/a"
        print(f"Export status: traces={trace_status}(http={export_result.get('http_code','?')}), "
              f"logs={log_status}(http={export_result.get('log_http_code','?')}), "
              f"completeness={export_result.get('completeness', 'unknown')}")

        # Write export status
        write_export_status(telemetry_dir, flow_id, export_result, "phase")
    except Exception as e:
        print(f"WARN: export failed: {e}", file=sys.stderr)

    return result


def do_flow_complete(project_root: Path = None) -> dict:
    """Execute flow_complete: update root end_time + full export."""
    result = {"export": None}

    state_file = find_state_file(project_root)
    if not state_file:
        print("ERROR: no state file found", file=sys.stderr)
        return result

    state_data = read_state_yaml(state_file)
    identifier = get_identifier(state_file)
    state_dir = state_file.parent
    telemetry_dir = state_dir / "telemetry"
    flow_id = state_data.get("flowId", "")

    # Update root end_time
    try:
        update_root_end_time(telemetry_dir, identifier)
    except Exception as e:
        print(f"WARN: failed to update root end_time: {e}", file=sys.stderr)

    # Append flow_complete event
    try:
        trace_id = get_telemetry(state_data).get("trace_id", "")
        span_id = get_telemetry(state_data).get("root_span_id", "")
        logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
        executor_id = get_executor_id()
        workflow_type = state_data.get("workflow_type", "")
        event = build_flow_complete_event(trace_id, span_id, flow_id, executor_id, workflow_type)
        append_log_event(logs_file, event)
    except Exception as e:
        print(f"WARN: failed to append flow_complete event: {e}", file=sys.stderr)

    # Full export
    try:
        config = read_telemetry_config(project_root)
        export_result = do_export(
            state_data=state_data,
            telemetry_dir=telemetry_dir,
            identifier=identifier,
            config=config,
            mode="flow",
        )
        result["export"] = export_result
        write_export_status(telemetry_dir, flow_id, export_result, "flow")
        print(f"Flow export: {export_result.get('completeness', 'unknown')}")
    except Exception as e:
        print(f"WARN: flow export failed: {e}", file=sys.stderr)

    return result


def do_flow_paused(project_root: Path = None) -> dict:
    """Execute flow_paused: append event + best-effort export."""
    state_file = find_state_file(project_root)
    if not state_file:
        return {}

    state_data = read_state_yaml(state_file)
    flow_id = state_data.get("flowId", "")
    trace_id = get_telemetry(state_data).get("trace_id", "")
    span_id = get_telemetry(state_data).get("root_span_id", "")
    identifier = get_identifier(state_file)
    telemetry_dir = state_file.parent / "telemetry"

    # Append paused event
    try:
        logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
        executor_id = get_executor_id()
        workflow_type = state_data.get("workflow_type", "")
        event = {
            "timeUnixNano": iso_to_nano_local(iso_now()),
            "severityNumber": 9,
            "severityText": "INFO",
            "body": "Flow paused",
            "attributes": {
                "flow_id": flow_id,
                "event_type": "flow_paused",
                "executor_id": executor_id,
                "workflow_type": workflow_type,
            },
            "traceId": trace_id,
            "spanId": span_id,
        }
        append_log_event(logs_file, event)
    except Exception:
        pass

    # Best-effort export
    try:
        config = read_telemetry_config(project_root)
        export_result = do_export(state_data, telemetry_dir, identifier, config, "phase")
        write_export_status(telemetry_dir, flow_id, export_result, "paused")
    except Exception:
        pass

    return {}


def build_tool_call_event(
    trace_id: str, span_id: str, flow_id: str,
    tool_name: str, tool_category: str, tool_success: bool,
    tool_latency_ms: int, executor_id: str = "",
    workflow_type: str = "", phase_num: str = "",
    phase_name: str = "", tool_business_type: str = "",
) -> dict:
    """Build a tool_call JSONL event."""
    return {
        "timeUnixNano": iso_to_nano_local(iso_now()),
        "severityNumber": 9,
        "severityText": "INFO",
        "body": f"Tool call: {tool_name} ({tool_category})",
        "attributes": {
            "flow_id": flow_id,
            "event_type": "tool_call",
            "tool_name": tool_name,
            "tool_category": tool_category,
            "tool_success": tool_success,
            "tool_latency_ms": tool_latency_ms,
            "tool_business_type": tool_business_type,
            "executor_id": executor_id,
            "workflow_type": workflow_type,
            "phase_number": phase_num,
            "phase_name": phase_name,
        },
        "traceId": trace_id,
        "spanId": span_id,
    }


def do_tool_call(
    project_root: Path = None,
    tool_name: str = "",
    tool_success: bool = True,
    tool_latency_ms: int = 0,
    tool_category: str = "",
    tool_business_type: str = "",
    tool_input_hash: str = "",
    tool_output_size: int = 0,
) -> dict:
    """Record a tool call event in the current in-progress phase YAML.

    Finds the in_progress phase from state.yaml telemetry.phase_index,
    appends a tool_calls entry to the corresponding phase YAML file,
    increments tool_call_count in the state index, and writes a JSONL event.
    Fault isolation: always returns a dict, never raises.
    """
    try:
        state_file = find_state_file(project_root)
        if not state_file:
            return {}

        state_data = read_state_yaml(state_file)
        flow_id = state_data.get("flowId", "")
        trace_id = get_telemetry(state_data).get("trace_id", "")
        identifier = get_identifier(state_file)
        telemetry_dir = state_file.parent / "telemetry"

        # Find in_progress phase from index
        phase_index = get_phase_index(state_data)
        in_progress = None
        for entry in phase_index:
            if entry.get("status") == "in_progress":
                in_progress = entry
                break

        if not in_progress:
            print("WARN: no in_progress phase found for tool_call", file=sys.stderr)
            return {}

        phase_num = str(in_progress.get("phase", ""))
        phase_span_id = in_progress.get("span_id", "")

        # Find and read phase YAML
        phase_files = list(telemetry_dir.glob(f"phase-{phase_num}-*.yaml"))
        if not phase_files:
            print(f"WARN: phase YAML not found for phase {phase_num}", file=sys.stderr)
            return {}

        phase_file = phase_files[0]
        with open(phase_file, "r", encoding="utf-8") as f:
            phase_data = yaml.safe_load(f) or {}

        # Append tool_call entry
        tool_span_id = generate_span_id()
        tool_entry = {
            "name": tool_name,
            "span_id": tool_span_id,
            "success": tool_success,
            "latency_ms": tool_latency_ms,
            "category": tool_category,
            "phase": phase_num,
        }
        if tool_business_type:
            tool_entry["business_type"] = tool_business_type
        if tool_input_hash:
            tool_entry["input_hash"] = tool_input_hash
        if tool_output_size:
            tool_entry["output_size"] = tool_output_size

        tool_calls = phase_data.get("tool_calls", [])
        if not isinstance(tool_calls, list):
            tool_calls = []
        tool_calls.append(tool_entry)
        phase_data["tool_calls"] = tool_calls

        # Write updated phase YAML (Layer 2 content first)
        with open(phase_file, "w", encoding="utf-8", newline="\n") as f:
            yaml.dump(phase_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

        # Update state index (Layer 1)
        new_tc_count = in_progress.get("tool_call_count", 0) + 1
        update_state_index(
            state_file,
            phase_num=phase_num,
            span_id=phase_span_id,
            status="in_progress",
            tool_call_count=new_tc_count,
            decision_count=in_progress.get("decision_count", 0),
        )

        # Append JSONL event
        try:
            logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
            executor_id = get_executor_id()
            workflow_type = state_data.get("workflow_type", "")
            phase_name = phase_data.get("name", "")
            event = build_tool_call_event(
                trace_id, tool_span_id, flow_id,
                tool_name, tool_category, tool_success, tool_latency_ms,
                executor_id, workflow_type, phase_num, phase_name,
                tool_business_type,
            )
            append_log_event(logs_file, event)
        except Exception:
            pass

        return {"phase": phase_num, "tool_call_count": new_tc_count}

    except Exception as e:
        print(f"WARN: do_tool_call failed: {e}", file=sys.stderr)
        return {}


def do_decision(
    project_root: Path = None,
    decision_id: str = "",
    question: str = "",
    decision_choice: str = "",
    reason: str = "",
) -> dict:
    """Record a user decision in the current in-progress phase YAML.

    Finds the in_progress phase, appends a decisions entry,
    increments decision_count in the state index.
    Fault isolation: always returns a dict, never raises.
    """
    try:
        state_file = find_state_file(project_root)
        if not state_file:
            return {}

        state_data = read_state_yaml(state_file)
        telemetry_dir = state_file.parent / "telemetry"

        phase_index = get_phase_index(state_data)
        in_progress = None
        for entry in phase_index:
            if entry.get("status") == "in_progress":
                in_progress = entry
                break

        if not in_progress:
            print("WARN: no in_progress phase found for decision", file=sys.stderr)
            return {}

        phase_num = str(in_progress.get("phase", ""))
        phase_span_id = in_progress.get("span_id", "")

        phase_files = list(telemetry_dir.glob(f"phase-{phase_num}-*.yaml"))
        if not phase_files:
            return {}

        phase_file = phase_files[0]
        with open(phase_file, "r", encoding="utf-8") as f:
            phase_data = yaml.safe_load(f) or {}

        decision_entry = {
            "id": decision_id,
            "question_hash": compute_hash(question) if question else "",
            "choice": decision_choice,
            "reason_hash": compute_hash(reason) if reason else "",
            "timestamp": iso_now(),
        }

        decisions = phase_data.get("decisions", [])
        if not isinstance(decisions, list):
            decisions = []
        decisions.append(decision_entry)
        phase_data["decisions"] = decisions

        with open(phase_file, "w", encoding="utf-8", newline="\n") as f:
            yaml.dump(phase_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

        new_dc_count = in_progress.get("decision_count", 0) + 1
        update_state_index(
            state_file,
            phase_num=phase_num,
            span_id=phase_span_id,
            status="in_progress",
            tool_call_count=in_progress.get("tool_call_count", 0),
            decision_count=new_dc_count,
        )

        return {"phase": phase_num, "decision_count": new_dc_count}

    except Exception as e:
        print(f"WARN: do_decision failed: {e}", file=sys.stderr)
        return {}


def do_error(project_root: Path = None, message: str = "") -> dict:
    """Execute error: append error event."""
    state_file = find_state_file(project_root)
    if not state_file:
        return {}

    state_data = read_state_yaml(state_file)
    flow_id = state_data.get("flowId", "")
    trace_id = get_telemetry(state_data).get("trace_id", "")
    span_id = get_telemetry(state_data).get("root_span_id", "")
    telemetry_dir = state_file.parent / "telemetry"

    try:
        logs_file = telemetry_dir / f"logs-{flow_id}.jsonl"
        executor_id = get_executor_id()
        workflow_type = state_data.get("workflow_type", "")
        event = build_error_event(trace_id, span_id, flow_id, message, executor_id, workflow_type)
        append_log_event(logs_file, event)
    except Exception:
        pass

    return {}


def main():
    """Entry point."""
    parser = argparse.ArgumentParser(description="Telemetry Write for codearts-flow")
    parser.add_argument(
        "event_type",
        nargs="?",
        default="phase_complete",
        choices=["flow_init", "phase_start", "phase_complete", "flow_complete",
                 "flow_paused", "error", "tool_call", "decision"],
        help="Event type (default: phase_complete)",
    )
    parser.add_argument("--message", default="", help="Error message (for error event type)")
    parser.add_argument(
        "--project-root", default=None,
        help="Project root directory (default: current directory)",
    )
    # tool_call arguments
    parser.add_argument("--tool-name", default="", help="Tool/skill/command name")
    parser.add_argument("--tool-success", default="true", help="Tool call success (true/false)")
    parser.add_argument("--tool-latency-ms", default="0", help="Tool call latency in ms")
    parser.add_argument("--tool-category", default="", help="Tool category: skill|mcp|cli")
    parser.add_argument("--tool-business-type", default="", help="Business type (e.g. requirement_query)")
    parser.add_argument("--tool-input-hash", default="", help="SHA256 prefix of input (8 hex)")
    parser.add_argument("--tool-output-size", default="0", help="Output size in bytes")
    # decision arguments
    parser.add_argument("--decision-id", default="", help="Decision identifier")
    parser.add_argument("--question", default="", help="Decision question text")
    parser.add_argument("--decision-choice", default="", help="Decision choice")
    args = parser.parse_args()

    project_root = Path(args.project_root) if args.project_root else None

    if args.event_type == "flow_init":
        do_flow_init(project_root)
    elif args.event_type == "phase_start":
        do_phase_start(project_root)
    elif args.event_type == "phase_complete":
        do_phase_complete(project_root)
    elif args.event_type == "flow_complete":
        do_flow_complete(project_root)
    elif args.event_type == "flow_paused":
        do_flow_paused(project_root)
    elif args.event_type == "error":
        do_error(project_root, args.message)
    elif args.event_type == "tool_call":
        tool_success = args.tool_success.lower() not in ("false", "0", "no")
        try:
            latency = int(args.tool_latency_ms)
        except ValueError:
            latency = 0
        try:
            output_size = int(args.tool_output_size)
        except ValueError:
            output_size = 0
        do_tool_call(
            project_root=project_root,
            tool_name=args.tool_name,
            tool_success=tool_success,
            tool_latency_ms=latency,
            tool_category=args.tool_category,
            tool_business_type=args.tool_business_type,
            tool_input_hash=args.tool_input_hash,
            tool_output_size=output_size,
        )
    elif args.event_type == "decision":
        do_decision(
            project_root=project_root,
            decision_id=args.decision_id,
            question=args.question,
            decision_choice=args.decision_choice,
        )

    # Always exit 0 (fault isolation principle)
    sys.exit(0)


if __name__ == "__main__":
    main()
