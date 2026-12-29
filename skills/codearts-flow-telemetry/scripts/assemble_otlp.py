#!/usr/bin/env python3
"""Assemble OTLP JSON Traces from telemetry YAML files.

Usage:
    python3 scripts/assemble_otlp.py \
        --trace-id <trace_id> \
        --root-span-file <root.yaml> \
        [--phase-span-files <phase1.yaml> <phase2.yaml> ...] \
        [--logs-file <logs.jsonl>] \
        --completeness <complete|partial|degraded> \
        --resource-attrs <key=val,key=val>

Outputs OTLP JSON to stdout.
"""

import argparse
import json
import sys
from datetime import datetime

import yaml


def iso_to_nano(iso_str: str) -> str:
    """Convert ISO timestamp to Unix nanoseconds string."""
    if not iso_str or iso_str == "null":
        return "0"
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return str(int(dt.timestamp() * 1_000_000_000))


def str_attr(key: str, value: str) -> dict:
    return {"key": key, "value": {"stringValue": str(value)}}


def int_attr(key: str, value: int) -> dict:
    return {"key": key, "value": {"intValue": str(value)}}


def bool_attr(key: str, value: bool) -> dict:
    return {"key": key, "value": {"boolValue": value}}


def _safe_nano_pair(start_iso: str, end_iso: str) -> tuple:
    """Return (startNano, endNano) with fallbacks for missing/empty times.

    Rules:
    - If both present: use as-is
    - If end missing: end = start (duration = 0, avoids negative)
    - If start missing: start = end (duration = 0)
    - If both missing: both = "0"
    """
    start_nano = iso_to_nano(start_iso)
    end_nano = iso_to_nano(end_iso)
    if start_nano == "0" and end_nano != "0":
        start_nano = end_nano
    elif end_nano == "0" and start_nano != "0":
        end_nano = start_nano
    return start_nano, end_nano


def build_root_span(root_data: dict, trace_id: str, completeness: str) -> dict:
    attrs = root_data.get("attributes", {})
    start_nano, end_nano = _safe_nano_pair(
        root_data.get("start_time", ""), root_data.get("end_time", ""))
    span = {
        "traceId": trace_id,
        "spanId": root_data.get("span_id") or root_data.get("root_span_id", ""),
        "parentSpanId": "",
        "name": root_data.get("name", "dev-flow-workflow"),
        "kind": root_data.get("kind", 2),
        "startTimeUnixNano": start_nano,
        "endTimeUnixNano": end_nano,
        "attributes": [
            str_attr("codearts-flow.workflow.flow_id", attrs.get("flow_id", "")),
            str_attr("codearts-flow.workflow.flow_type", attrs.get("flow_type", "")),
            str_attr("codearts-flow.workflow.ticket_no", attrs.get("ticket_no", "")),
            str_attr("codearts-flow.workflow.change_name", attrs.get("change_name", "")),
            str_attr("codearts-flow.workflow.executor", attrs.get("executor", "")),
            str_attr("codearts-flow.workflow.execution_mode", attrs.get("execution_mode", "")),
            str_attr("codearts-flow.workflow.workflow_type", attrs.get("workflow_type", "")),
            str_attr("codearts-flow.workflow.executor_id", attrs.get("executor_id", "")),
            str_attr("codearts-flow.env.skill_version", attrs.get("skill_version", "")),
            str_attr("codearts-flow.env.project_type", attrs.get("project_type", "")),
            str_attr("codearts-flow.env.os", attrs.get("os", "")),
            str_attr("codearts-flow.env.python_version", attrs.get("python_version", "")),
            str_attr("codearts-flow.env.ci", attrs.get("ci", "")),
            str_attr("codearts-flow.env.hostname", attrs.get("hostname", "")),
            str_attr("codearts-flow.telemetry.completeness", completeness),
        ],
        "status": {},
    }
    return span


def build_phase_span(phase_data: dict, trace_id: str) -> dict:
    p_attrs = phase_data.get("attributes", {})
    product = phase_data.get("product", {})
    start_nano, end_nano = _safe_nano_pair(
        phase_data.get("start_time", ""), phase_data.get("end_time", ""))
    span = {
        "traceId": trace_id,
        "spanId": phase_data["span_id"],
        "parentSpanId": phase_data.get("parent_span_id", ""),
        "name": phase_data.get("name", ""),
        "kind": 1,  # INTERNAL
        "startTimeUnixNano": start_nano,
        "endTimeUnixNano": end_nano,
        "attributes": [
            int_attr("codearts-flow.phase.number", int(p_attrs.get("phase_number") or phase_data.get("phase_number") or 0)),
            str_attr("codearts-flow.phase.name", phase_data.get("name", "")),
            int_attr("codearts-flow.phase.ai_duration_ms", phase_data.get("ai_duration_ms", 0)),
            int_attr("codearts-flow.phase.human_duration_ms", phase_data.get("human_duration_ms", 0)),
            # Workflow context
            str_attr("codearts-flow.workflow.flow_id", p_attrs.get("flow_id", "")),
            str_attr("codearts-flow.workflow.flow_type", p_attrs.get("flow_type", "")),
            str_attr("codearts-flow.workflow.ticket_no", p_attrs.get("ticket_no", "")),
            str_attr("codearts-flow.workflow.change_name", p_attrs.get("change_name", "")),
            str_attr("codearts-flow.workflow.executor", p_attrs.get("executor", "")),
            str_attr("codearts-flow.workflow.executor_id", p_attrs.get("executor_id", "")),
            str_attr("codearts-flow.workflow.workflow_type", p_attrs.get("workflow_type", "")),
            str_attr("codearts-flow.workflow.execution_mode", p_attrs.get("execution_mode", "")),
            # Product
            str_attr("codearts-flow.product.change_files", product.get("change_files", "")),
            str_attr("codearts-flow.product.validation_status", product.get("validation_status", "")),
            str_attr("codearts-flow.product.test_result", product.get("test_result", "")),
            int_attr("codearts-flow.product.artifact_count", product.get("artifact_count", 0)),
            # Telemetry
            str_attr("codearts-flow.telemetry.completeness", phase_data.get("completeness", "complete")),
        ],
        "status": {
            "code": phase_data.get("status_code", ""),
            "message": phase_data.get("status_message", ""),
        },
    }

    # Add decision events
    events = []
    for dec in phase_data.get("decisions", []):
        event = {
            "timeUnixNano": iso_to_nano(dec.get("timestamp", "")),
            "name": "decision",
            "attributes": [
                str_attr("codearts-flow.decision.id", dec.get("id", "")),
                str_attr("codearts-flow.decision.question_hash", dec.get("question_hash", "")),
                str_attr("codearts-flow.decision.options", dec.get("options", "")),
                str_attr("codearts-flow.decision.choice", dec.get("choice", "")),
                str_attr("codearts-flow.decision.reason", dec.get("reason_hash", "")),
            ],
        }
        events.append(event)
    if events:
        span["events"] = events

    return span


def build_tool_span(tool_data: dict, trace_id: str, parent_span_id: str,
                    parent_start_nano: str = "0") -> dict:
    """Build a tool span. Uses tool_data start/end_time if available,
    otherwise derives from parent_start_nano and latency_ms."""
    attrs = [
        str_attr("codearts-flow.tool.name", tool_data.get("name", "")),
        bool_attr("codearts-flow.tool.success", tool_data.get("success", False)),
        int_attr("codearts-flow.tool.latency_ms", tool_data.get("latency_ms", 0)),
        str_attr("codearts-flow.tool.category", tool_data.get("category", "")),
        str_attr("codearts-flow.tool.phase", tool_data.get("phase", "")),
        str_attr("codearts-flow.tool.business_type", tool_data.get("business_type", "")),
    ]
    if tool_data.get("input_hash"):
        attrs.append(str_attr("codearts-flow.tool.input_hash", tool_data["input_hash"]))
    if tool_data.get("output_size") is not None:
        attrs.append(int_attr("codearts-flow.tool.output_size", tool_data["output_size"]))

    # Compute timestamps: prefer tool_data's own times, fall back to parent + latency
    start_nano, end_nano = _safe_nano_pair(
        tool_data.get("start_time", ""), tool_data.get("end_time", ""))
    if start_nano == "0" and parent_start_nano != "0":
        latency_ns = tool_data.get("latency_ms", 0) * 1_000_000
        start_nano = parent_start_nano
        end_nano = str(int(parent_start_nano) + latency_ns) if latency_ns else parent_start_nano

    return {
        "traceId": trace_id,
        "spanId": tool_data.get("span_id", ""),
        "parentSpanId": parent_span_id,
        "name": f"tool:{tool_data.get('name', '')}",
        "kind": 3,  # CLIENT
        "startTimeUnixNano": start_nano,
        "endTimeUnixNano": end_nano,
        "attributes": attrs,
        "status": {},
    }


def parse_resource_attrs(attrs_str: str) -> list:
    result = []
    for pair in attrs_str.split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            result.append(str_attr(k.strip(), v.strip()))
    return result


def main():
    parser = argparse.ArgumentParser(description="Assemble OTLP JSON Traces")
    parser.add_argument("--trace-id", required=True)
    parser.add_argument("--root-span-file", required=True)
    parser.add_argument("--phase-span-files", nargs="*", default=[])
    parser.add_argument("--logs-file", default=None)
    parser.add_argument("--completeness", default="complete",
                        choices=["complete", "partial", "degraded"])
    parser.add_argument("--resource-attrs", default="")
    args = parser.parse_args()

    # Load root span
    with open(args.root_span_file, encoding="utf-8") as f:
        root_data = yaml.safe_load(f)

    spans = [build_root_span(root_data, args.trace_id, args.completeness)]

    # Load phase spans + tool spans
    for pf in args.phase_span_files:
        with open(pf, encoding="utf-8") as f:
            phase_data = yaml.safe_load(f)
        if not phase_data:
            continue
        spans.append(build_phase_span(phase_data, args.trace_id))
        phase_start_nano, _ = _safe_nano_pair(
            phase_data.get("start_time", ""), phase_data.get("end_time", ""))
        for tool in phase_data.get("tool_calls", []):
            spans.append(build_tool_span(tool, args.trace_id, phase_data["span_id"], phase_start_nano))

    resource_attrs = parse_resource_attrs(args.resource_attrs)

    otlp = {
        "resourceSpans": [{
            "resource": {"attributes": resource_attrs},
            "scopeSpans": [{
                "scope": {"name": "codearts-flow.workflow", "version": "2.0.0"},
                "spans": spans,
            }],
        }],
    }

    json.dump(otlp, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
