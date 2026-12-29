#!/usr/bin/env python3
"""Assemble OTLP JSON Logs from telemetry JSONL file.

Usage:
    python3 scripts/assemble_otlp_logs.py \
        --logs-file <logs.jsonl> \
        --resource-attrs <key=val,key=val>

Outputs OTLP Logs JSON to stdout.
"""

import argparse
import json
import sys


def parse_resource_attrs(attrs_str: str) -> list:
    result = []
    for pair in attrs_str.split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            result.append({"key": k.strip(), "value": {"stringValue": v.strip()}})
    return result


def main():
    parser = argparse.ArgumentParser(description="Assemble OTLP JSON Logs")
    parser.add_argument("--logs-file", required=True)
    parser.add_argument("--resource-attrs", default="")
    args = parser.parse_args()

    log_records = []
    try:
        with open(args.logs_file, encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    print(f"WARN: skipping unparseable line {line_no}", file=sys.stderr)
                    continue

                # Convert attributes dict to OTLP format
                # Map snake_case keys to codearts-flow.* prefixed OTLP attribute keys
                # This matches the BambooLab OtlpAttributeExtractor expectations
                key_map = {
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
                    # "phase" is a duplicate of "phase_number", skip it
                }
                attrs = record.pop("attributes", {})
                otlp_attrs = []
                for k, v in attrs.items():
                    otlp_key = key_map.get(k, k)
                    # Integer-typed attributes must use intValue for OTLP receiver compatibility
                    int_keys = {
                        "codearts-flow.phase.number",
                        "codearts-flow.phase.ai_duration_ms",
                        "codearts-flow.phase.human_duration_ms",
                    }
                    if isinstance(v, bool):
                        otlp_attrs.append({"key": otlp_key, "value": {"boolValue": v}})
                    elif otlp_key in int_keys or isinstance(v, int):
                        otlp_attrs.append({"key": otlp_key, "value": {"intValue": str(int(v))}})
                    else:
                        otlp_attrs.append({"key": otlp_key, "value": {"stringValue": str(v)}})

                otlp_record = {
                    "timeUnixNano": record.get("timeUnixNano", "0"),
                    "severityNumber": record.get("severityNumber", 9),
                    "severityText": record.get("severityText", "INFO"),
                    "body": {"stringValue": record.get("body", "")},
                    "attributes": otlp_attrs,
                    "traceId": record.get("traceId", ""),
                    "spanId": record.get("spanId", ""),
                }
                log_records.append(otlp_record)
    except FileNotFoundError:
        pass  # Empty logs is valid

    resource_attrs = parse_resource_attrs(args.resource_attrs)

    otlp = {
        "resourceLogs": [{
            "resource": {"attributes": resource_attrs},
            "scopeLogs": [{
                "scope": {"name": "codearts-flow.events", "version": "2.0.0"},
                "logRecords": log_records,
            }],
        }],
    }

    json.dump(otlp, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
