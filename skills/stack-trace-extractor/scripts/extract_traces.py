#!/usr/bin/env python3
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# On Windows, the default encoding of sys.stdout may be GBK/CP936; force it to UTF-8 to avoid garbled Chinese characters
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


JAVA_EXCEPTION_HEAD = re.compile(
    r'^(?:Exception in thread "(?P<thread>[^"]+)"\s+)?(?P<etype>(?:[\w$]+\.)*[\w$]*(?:Exception|Error))(?::\s*(?P<msg>.*))?$'
)
JAVA_CAUSED_BY = re.compile(
    r"^Caused by:\s+(?P<etype>(?:[\w$]+\.)*[\w$]*(?:Exception|Error))(?::\s*(?P<msg>.*))?$"
)
JAVA_FRAME = re.compile(
    r"^\s*at\s+(?:[\w.$]+(?:@[\w.$-]+)?/)?(?P<frame>(?:[\w$]+\.)+[\w$<>]+)\((?P<file>[^:()]+)(?::(?P<line>\d+))?\)"
)
JAVA_DEADLOCK = re.compile(r"Found (?:one|a) Java-level deadlock", re.IGNORECASE)
JAVA_DEADLOCK_END = re.compile(r"^Found\s+\d+\s+deadlock\.", re.IGNORECASE)
JAVA_THREAD_STATE_BLOCKED = re.compile(r"java\.lang\.Thread\.State:\s+BLOCKED")
JAVA_THREAD_NAME = re.compile(r'^"(?P<thread>[^"]+)"')
TIMESTAMP_LINE = re.compile(r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}")

PY_TRACEBACK = re.compile(r"^Traceback \(most recent call last\):$")
PY_FRAME = re.compile(r'^\s*File "(?P<file>.+?)", line (?P<line>\d+), in (?P<func>.+)$')
PY_EXCEPTION_LAST = re.compile(
    r"^(?P<etype>[A-Za-z_][\w.]*(?:Error|Exception|Warning|Exit))(?::\s*(?P<msg>.*))?$"
)
PY_THREAD_EXCEPTION = re.compile(r"^Exception in thread (?P<thread>[^:]+):")

# Structured log line: starts with a timestamp in brackets, e.g. [2026-03-23 17:42:00.460]
LOG_STRUCTURED_LINE = re.compile(r"^\[\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}")
# Matches ERROR or WARN level markers inside structured log lines
LOG_CONTEXT_LEVEL = re.compile(
    r"\]\s*\[(?:ERROR|WARN(?:ING)?)\]\s*(?:-\s*\[|\s*$)", re.IGNORECASE
)


def find_context_lines(
    lines: List[str], exception_start: int, window: int = 10
) -> Optional[str]:
    """Look back from exception_start to collect ERROR/WARN structured log lines as context."""
    context: List[str] = []
    begin = max(0, exception_start - window)
    for i in range(begin, exception_start):
        line = lines[i].rstrip("\n")
        if LOG_STRUCTURED_LINE.match(line) and LOG_CONTEXT_LEVEL.search(line):
            context.append(line)
    return "\n".join(context) if context else None


def _decode_bytes(data: bytes) -> str:
    """Decode raw bytes trying common encodings."""
    for enc in ("utf-8", "utf-8-sig", "gbk", "gb18030", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", errors="replace")


def read_text_with_fallback(path: Path) -> str:
    return _decode_bytes(path.read_bytes())


def _read_xlsx(path: Path) -> str:
    """Extract all cell text from every sheet of an xlsx/xls file (requires openpyxl)."""
    try:
        import openpyxl  # type: ignore
    except ImportError:
        raise SystemExit(
            "openpyxl is required to read Excel files. Run: pip install openpyxl"
        )
    wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    lines: List[str] = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for cell in row:
                if cell is not None:
                    val = str(cell).strip()
                    if val:
                        lines.append(val)
    wb.close()
    return "\n".join(lines)


def _read_json(path: Path) -> str:
    """Extract log-relevant fields from a JSON or JSONL file."""
    text = read_text_with_fallback(path)
    lines: List[str] = []
    # Extended field list to capture more log formats
    field_candidates = (
        "message",
        "msg",
        "stack_trace",
        "stacktrace",
        "exception",
        "error",
        "stackTrace",
        "error_msg",
        "error_message",
        "err_msg",
        "log",
        "log_message",
        "content",
        "text",
        "detail",
        "details",
    )
    # Try JSONL first (one JSON object per line)
    parsed_any = False
    for raw_line in text.splitlines():
        raw_line = raw_line.strip()
        if not raw_line:
            continue
        try:
            obj = json.loads(raw_line)
        except json.JSONDecodeError:
            continue
        parsed_any = True
        for field in field_candidates:
            val = obj.get(field)
            if val and isinstance(val, str):
                lines.append(val)
            # Handle nested stack trace in "throwable" or similar field
            elif val and isinstance(val, dict):
                for nested_field in ("stackTrace", "stack_trace", "message"):
                    nested_val = val.get(nested_field)
                    if nested_val and isinstance(nested_val, str):
                        lines.append(nested_val)
                        break
    if not parsed_any:
        # Try as a single JSON document (array or object)
        try:
            doc = json.loads(text)
            records = doc if isinstance(doc, list) else [doc]
            for obj in records:
                if not isinstance(obj, dict):
                    continue
                for field in field_candidates:
                    val = obj.get(field)
                    if val and isinstance(val, str):
                        lines.append(val)
                    elif val and isinstance(val, dict):
                        for nested_field in ("stackTrace", "stack_trace", "message"):
                            nested_val = val.get(nested_field)
                            if nested_val and isinstance(nested_val, str):
                                lines.append(nested_val)
                                break
        except json.JSONDecodeError:
            # Not valid JSON at all — fall back to raw text
            return text
    return "\n".join(lines) if lines else text


def _read_csv(path: Path) -> str:
    """Extract log text from likely log columns in a CSV file."""
    text = read_text_with_fallback(path)
    reader = csv.DictReader(io.StringIO(text))
    # Extended column candidates to handle more CSV log formats
    log_col_candidates = (
        "message",
        "msg",
        "log",
        "content",
        "stack_trace",
        "stacktrace",
        "exception",
        "error",
        "stackTrace",
        "error_msg",
        "error_message",
        "err_msg",
        "log_message",
        "text",
        "detail",
        "details",
    )
    lines: List[str] = []
    for row in reader:
        # Pick the first matching column in priority order
        found = False
        for col in log_col_candidates:
            for key in row:
                if key.lower() == col and row[key]:
                    lines.append(row[key])
                    found = True
                    break
            if found:
                break
        if not found:
            # No known column found — concat all values
            lines.append(" ".join(v for v in row.values() if v))
    return "\n".join(lines) if lines else text


def read_log_file(path: Path) -> str:
    """
    Universal log reader. Routes to the appropriate reader based on file extension.
    Supported: .xlsx/.xls, .json/.jsonl, .csv, and plain text (.log/.txt/others).
    """
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xls"):
        return _read_xlsx(path)
    if suffix in (".json", ".jsonl"):
        return _read_json(path)
    if suffix == ".csv":
        return _read_csv(path)
    return read_text_with_fallback(path)


def first_location(raw_lines: List[str]) -> Optional[str]:
    for line in raw_lines:
        j = JAVA_FRAME.match(line)
        if j:
            f = j.group("file")
            n = j.group("line")
            return f"{f}:{n}" if n else f
        p = PY_FRAME.match(line)
        if p:
            return f"{p.group('file')}:{p.group('line')}"
    return None


def normalize_type(t: str) -> str:
    if "." in t:
        return t.split(".")[-1]
    return t


def parse_java_exception(
    lines: List[str], start: int
) -> Tuple[Optional[Dict[str, Any]], int]:
    head = JAVA_EXCEPTION_HEAD.match(lines[start].strip())
    if not head:
        return None, start

    raw = [lines[start]]
    i = start + 1
    root_type = head.group("etype") or "UnknownJavaException"
    root_msg = head.group("msg") or ""
    thread = head.group("thread")

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            raw.append(line)
            i += 1
            continue
        if JAVA_FRAME.match(line) or s.startswith("Suppressed:"):
            raw.append(line)
            i += 1
            continue
        c = JAVA_CAUSED_BY.match(s)
        if c:
            raw.append(line)
            root_type = c.group("etype") or root_type
            root_msg = c.group("msg") or root_msg
            i += 1
            continue
        if s.startswith("... ") and "more" in s:
            raw.append(line)
            i += 1
            continue
        break

    item = {
        "kind": "exception",
        "lang": "java",
        "type": normalize_type(root_type),
        "message": root_msg,
        "thread": thread,
        "location": first_location(raw),
        "raw_block": "\n".join(raw).rstrip(),
    }
    return item, i - 1


def parse_java_deadlock(lines: List[str], start: int) -> Tuple[Dict[str, Any], int]:
    raw = [lines[start]]
    i = start + 1
    blocked_threads: List[str] = []
    while i < len(lines):
        line = lines[i]
        # Stop when deadlock summary has ended and next event begins.
        if i > start and TIMESTAMP_LINE.match(line.strip()):
            break
        raw.append(line)
        m_name = JAVA_THREAD_NAME.match(line.strip())
        if m_name:
            blocked_threads.append(m_name.group("thread"))
        if JAVA_DEADLOCK_END.match(line.strip()):
            break
        if (
            i > start
            and not line.strip()
            and i + 1 < len(lines)
            and not lines[i + 1].strip()
        ):
            break
        i += 1
    item = {
        "kind": "deadlock",
        "lang": "java",
        "type": "DeadLock",
        "message": "Java-level deadlock detected",
        "thread": ",".join(blocked_threads[:2]) if blocked_threads else None,
        "location": None,
        "raw_block": "\n".join(raw).rstrip(),
    }
    return item, i


def parse_python_traceback(lines: List[str], start: int) -> Tuple[Dict[str, Any], int]:
    raw = [lines[start]]
    i = start + 1
    thread = None
    etype = "UnknownPythonException"
    msg = ""
    while i < len(lines):
        line = lines[i]
        s = line.rstrip("\n")
        raw.append(line)
        m = PY_THREAD_EXCEPTION.match(s.strip())
        if m:
            thread = m.group("thread")
        end = PY_EXCEPTION_LAST.match(s.strip())
        if end:
            etype = end.group("etype")
            msg = end.group("msg") or ""
            i += 1
            break
        i += 1
    item = {
        "kind": "exception",
        "lang": "python",
        "type": normalize_type(etype),
        "message": msg,
        "thread": thread,
        "location": first_location(raw),
        "raw_block": "\n".join(raw).rstrip(),
    }
    return item, i - 1


def parse_python_thread_crash(
    lines: List[str], start: int
) -> Tuple[Dict[str, Any], int]:
    raw = [lines[start]]
    i = start + 1
    thread = None
    m = PY_THREAD_EXCEPTION.match(lines[start].strip())
    if m:
        thread = m.group("thread")
    etype = "UnknownPythonException"
    msg = ""
    while i < len(lines):
        line = lines[i]
        raw.append(line)
        s = line.strip()
        end = PY_EXCEPTION_LAST.match(s)
        if end:
            etype = end.group("etype")
            msg = end.group("msg") or ""
            i += 1
            break
        if not s and i > start + 1:
            break
        i += 1
    item = {
        "kind": "thread_crash",
        "lang": "python",
        "type": normalize_type(etype),
        "message": msg,
        "thread": thread,
        "location": first_location(raw),
        "raw_block": "\n".join(raw).rstrip(),
    }
    return item, i - 1


def deduplicate(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged: Dict[
        Tuple[str, str, Optional[str], Optional[str], str], Dict[str, Any]
    ] = {}
    for item in items:
        key = (
            item.get("kind", ""),
            item.get("type", ""),
            item.get("thread"),
            item.get("location"),
            item.get("message", ""),
        )
        if key not in merged:
            copy_item = dict(item)
            copy_item["count"] = 1
            merged[key] = copy_item
        else:
            merged[key]["count"] += 1
    return list(merged.values())


def extract(lines: List[str]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip("\n")

        if JAVA_DEADLOCK.search(line):
            item, ni = parse_java_deadlock(lines, i)
            item["context_block"] = find_context_lines(lines, i)
            items.append(item)
            i = ni + 1
            continue

        if JAVA_EXCEPTION_HEAD.match(line.strip()):
            item, ni = parse_java_exception(lines, i)
            if item:
                item["context_block"] = find_context_lines(lines, i)
                items.append(item)
                i = ni + 1
                continue

        if PY_TRACEBACK.match(line.strip()):
            item, ni = parse_python_traceback(lines, i)
            item["context_block"] = find_context_lines(lines, i)
            items.append(item)
            i = ni + 1
            continue

        if PY_THREAD_EXCEPTION.match(line.strip()):
            item, ni = parse_python_thread_crash(lines, i)
            item["context_block"] = find_context_lines(lines, i)
            items.append(item)
            i = ni + 1
            continue

        if JAVA_THREAD_STATE_BLOCKED.search(line):
            block_raw = [lines[i]]
            j = i + 1
            while j < len(lines) and lines[j].strip():
                block_raw.append(lines[j])
                j += 1
            items.append(
                {
                    "kind": "deadlock_suspect",
                    "lang": "java",
                    "type": "ThreadBlocked",
                    "message": "Thread in BLOCKED state",
                    "thread": None,
                    "location": first_location(block_raw),
                    "raw_block": "\n".join(block_raw).rstrip(),
                    "context_block": find_context_lines(lines, i),
                    "count": 1,
                }
            )
            i = j + 1
            continue

        i += 1
    return deduplicate(items)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract core stack traces, thread crashes, and deadlocks from Java/Python logs."
    )
    parser.add_argument("log_file", help="Path to input log file (.log/.txt)")
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help=(
            "Omit raw_block from all events to reduce token usage. "
            "Use this for large log files to get a lightweight summary first, "
            "then use --event N to retrieve the full stack for a specific event."
        ),
    )
    parser.add_argument(
        "--event",
        type=int,
        metavar="N",
        help=(
            "Output only the Nth event (1-indexed) with full raw_block and context_block. "
            "Use after --compact to drill into a specific event without loading all stacks."
        ),
    )
    args = parser.parse_args()

    path = Path(args.log_file)
    if not path.exists() or not path.is_file():
        print(json.dumps({"error": f"File not found: {path}"}, ensure_ascii=False))
        raise SystemExit(2)

    text = read_log_file(path)
    lines = text.splitlines()
    items = extract(lines)

    if args.event is not None:
        idx = args.event - 1
        if idx < 0 or idx >= len(items):
            print(
                json.dumps(
                    {
                        "error": f"Event {args.event} not found. total_events: {len(items)}"
                    },
                    ensure_ascii=False,
                )
            )
            raise SystemExit(2)
        out = {
            "file": str(path),
            "total_events": len(items),
            "event_index": args.event,
            "event": items[idx],
        }
    elif args.compact:
        compact_items = [
            {k: v for k, v in item.items() if k != "raw_block"} for item in items
        ]
        out = {
            "file": str(path),
            "total_events": len(items),
            "note": "raw_block omitted (--compact). Use --event N to retrieve full stack for event N.",
            "events": compact_items,
        }
    else:
        out = {
            "file": str(path),
            "total_events": len(items),
            "events": items,
        }

    if args.pretty:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
