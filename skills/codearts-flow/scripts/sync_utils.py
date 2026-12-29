# Public edition: local identifiers, paths or packaging details adapted for distribution.
import os
from pathlib import Path
from datetime import datetime


def sync_to_full_documents(ticket_no: str, date: str):
    """
    Sync LLD and HLD documents to full specification and design documents.

    Args:
        ticket_no: Requirement ticket number (e.g., SR2000010100001)
        date: Date string (YYYY-MM-DD format)

    Returns:
        dict: Sync result with status and merged content
    """

    # Paths
    lld_path = Path(f".codearts-flow/lld/{date}/lld-{ticket_no}.md")
    hld_path = Path(f".codearts-flow/hld/{date}/hld-{ticket_no}.md")
    spec_path = Path(".codearts-flow/specs/spec.md")
    design_path = Path(".codearts-flow/specs/design.md")

    # Read artifacts
    if not lld_path.exists():
        return {"status": "skip", "reason": "LLD file not found"}

    if not hld_path.exists():
        return {"status": "skip", "reason": "HLD file not found"}

    lld_content = lld_path.read_text()
    hld_content = hld_path.read_text()

    # Read full documents
    spec_content = spec_path.read_text()
    design_content = design_path.read_text()

    # Append content (incremental merge)
    timestamp = datetime.utcnow().isoformat()

    # Update spec.md
    new_spec_entry = f"""
---

## Requirement: {ticket_no}

**Merge Date:** {timestamp}
**Source:** lld-{ticket_no}.md

{lld_content}

"""

    spec_content += new_spec_entry

    # Update design.md
    new_design_entry = f"""
---

## Requirement: {ticket_no}

**Merge Date:** {timestamp}
**Source:** hld-{ticket_no}.md

{hld_content}

"""

    design_content += new_design_entry

    # Update index tables (find table end and append)
    spec_index_entry = f"| {ticket_no} | lld-{ticket_no}.md | {timestamp} | Merged |\n"
    design_index_entry = (
        f"| {ticket_no} | hld-{ticket_no}.md | {timestamp} | Merged |\n"
    )

    # Find index table in spec.md and append new entry
    if "| (Initial) | - | - | Empty |" in spec_content:
        # Replace initial placeholder
        spec_content = spec_content.replace(
            "| (Initial) | - | - | Empty |", spec_index_entry.rstrip()
        )
    else:
        # Find table separator line and append after last data row
        lines = spec_content.split("\n")
        table_end_idx = -1
        for i, line in enumerate(lines):
            if line.startswith("|---------------"):
                # Found separator, look for last data row
                for j in range(i + 1, len(lines)):
                    if lines[j].startswith("| ") and lines[j].endswith(" |"):
                        table_end_idx = j
                    elif not lines[j].startswith("|") or lines[j] == "":
                        break
        if table_end_idx >= 0:
            # Insert new entry after last data row
            lines.insert(table_end_idx + 1, spec_index_entry.rstrip())
            spec_content = "\n".join(lines)

    # Find index table in design.md and append new entry
    if "| (Initial) | - | - | Empty |" in design_content:
        # Replace initial placeholder
        design_content = design_content.replace(
            "| (Initial) | - | - | Empty |", design_index_entry.rstrip()
        )
    else:
        # Find table separator line and append after last data row
        lines = design_content.split("\n")
        table_end_idx = -1
        for i, line in enumerate(lines):
            if line.startswith("|---------------"):
                # Found separator, look for last data row
                for j in range(i + 1, len(lines)):
                    if lines[j].startswith("| ") and lines[j].endswith(" |"):
                        table_end_idx = j
                    elif not lines[j].startswith("|") or lines[j] == "":
                        break
        if table_end_idx >= 0:
            # Insert new entry after last data row
            lines.insert(table_end_idx + 1, design_index_entry.rstrip())
            design_content = "\n".join(lines)

    # Write back
    spec_path.write_text(spec_content)
    design_path.write_text(design_content)

    return {
        "status": "success",
        "ticket_no": ticket_no,
        "spec_updated": True,
        "design_updated": True,
        "timestamp": timestamp,
    }


def detect_merge_conflicts(ticket_no: str, date: str) -> dict:
    """
    Detect merge conflicts before syncing to full documents.

    Args:
        ticket_no: Requirement ticket number
        date: Date string (YYYY-MM-DD format)

    Returns:
        dict: Conflict detection result
            {
                "status": "conflict_detected" | "no_conflict" | "skip",
                "conflicts": [
                    {
                        "type": "duplicate_entry" | "content_overlap" | "index_collision",
                        "location": "spec.md" | "design.md",
                        "existing_content": "...",
                        "new_content": "...",
                        "line_range": (start, end)
                    }
                ],
                "reason": "xxx" (if skip)
            }
    """
    lld_path = Path(f".codearts-flow/lld/{date}/lld-{ticket_no}.md")
    hld_path = Path(f".codearts-flow/hld/{date}/hld-{ticket_no}.md")
    spec_path = Path(".codearts-flow/specs/spec.md")
    design_path = Path(".codearts-flow/specs/design.md")

    if not lld_path.exists() or not hld_path.exists():
        return {"status": "skip", "reason": "Artifact files not found"}

    if not spec_path.exists() or not design_path.exists():
        return {"status": "skip", "reason": "Full document files not found"}

    conflicts = []

    lld_content = lld_path.read_text()
    hld_content = hld_path.read_text()
    spec_content = spec_path.read_text()
    design_content = design_path.read_text()

    if f"## Requirement: {ticket_no}" in spec_content:
        conflicts.append(
            {
                "type": "duplicate_entry",
                "location": "spec.md",
                "existing_content": f"Requirement {ticket_no} already exists in spec.md",
                "new_content": lld_content[:200],
                "line_range": None,
            }
        )

    if f"## Requirement: {ticket_no}" in design_content:
        conflicts.append(
            {
                "type": "duplicate_entry",
                "location": "design.md",
                "existing_content": f"Requirement {ticket_no} already exists in design.md",
                "new_content": hld_content[:200],
                "line_range": None,
            }
        )

    if f"| {ticket_no} |" in spec_content:
        conflicts.append(
            {
                "type": "index_collision",
                "location": "spec.md",
                "existing_content": f"Index entry for {ticket_no} already exists",
                "new_content": f"| {ticket_no} | lld-{ticket_no}.md | {datetime.utcnow().isoformat()} | Merged |",
                "line_range": None,
            }
        )

    if f"| {ticket_no} |" in design_content:
        conflicts.append(
            {
                "type": "index_collision",
                "location": "design.md",
                "existing_content": f"Index entry for {ticket_no} already exists",
                "new_content": f"| {ticket_no} | hld-{ticket_no}.md | {datetime.utcnow().isoformat()} | Merged |",
                "line_range": None,
            }
        )

    if conflicts:
        return {"status": "conflict_detected", "conflicts": conflicts}

    return {"status": "no_conflict", "conflicts": []}


def resolve_merge_conflict(
    ticket_no: str, date: str, resolution_strategy: str = "overwrite"
) -> dict:
    """
    Resolve merge conflict with specified strategy.

    Args:
        ticket_no: Requirement ticket number
        date: Date string (YYYY-MM-DD format)
        resolution_strategy: Strategy to resolve conflict
            - "overwrite": Remove existing entry and add new one
            - "append": Keep existing and append new (creates duplicate)
            - "skip": Skip this ticket (no merge)
            - "merge": Attempt content merge (manual review needed)

    Returns:
        dict: Resolution result
            {
                "status": "resolved" | "failed" | "manual_required",
                "strategy_used": "overwrite" | "append" | "skip" | "merge",
                "resolved_conflicts": [...],
                "manual_actions": [...] (if manual_required)
            }
    """
    conflict_result = detect_merge_conflicts(ticket_no, date)

    if conflict_result["status"] == "skip":
        return {"status": "failed", "reason": conflict_result["reason"]}

    if conflict_result["status"] == "no_conflict":
        return {"status": "resolved", "strategy_used": "none", "resolved_conflicts": []}

    conflicts = conflict_result["conflicts"]
    resolved_conflicts = []
    manual_actions = []

    lld_path = Path(f".codearts-flow/lld/{date}/lld-{ticket_no}.md")
    hld_path = Path(f".codearts-flow/hld/{date}/hld-{ticket_no}.md")
    spec_path = Path(".codearts-flow/specs/spec.md")
    design_path = Path(".codearts-flow/specs/design.md")

    lld_content = lld_path.read_text()
    hld_content = hld_path.read_text()
    spec_content = spec_path.read_text()
    design_content = design_path.read_text()

    if resolution_strategy == "overwrite":
        for conflict in conflicts:
            if conflict["type"] == "duplicate_entry":
                if conflict["location"] == "spec.md":
                    marker_start = f"## Requirement: {ticket_no}"
                    start_idx = spec_content.find(marker_start)
                    if start_idx != -1:
                        # Find next section marker or end of file
                        next_section_idx = spec_content.find(
                            "\n## ", start_idx + len(marker_start)
                        )
                        if next_section_idx == -1:
                            # No next section, remove to end of file
                            spec_content = spec_content[:start_idx].rstrip()
                        else:
                            # Remove until next section
                            spec_content = (
                                spec_content[:start_idx]
                                + spec_content[next_section_idx:]
                            )
                        resolved_conflicts.append(
                            {
                                "type": "duplicate_entry",
                                "location": "spec.md",
                                "action": "removed_existing",
                            }
                        )

                elif conflict["location"] == "design.md":
                    marker_start = f"## Requirement: {ticket_no}"
                    start_idx = design_content.find(marker_start)
                    if start_idx != -1:
                        # Find next section marker or end of file
                        next_section_idx = design_content.find(
                            "\n## ", start_idx + len(marker_start)
                        )
                        if next_section_idx == -1:
                            # No next section, remove to end of file
                            design_content = design_content[:start_idx].rstrip()
                        else:
                            # Remove until next section
                            design_content = (
                                design_content[:start_idx]
                                + design_content[next_section_idx:]
                            )
                        resolved_conflicts.append(
                            {
                                "type": "duplicate_entry",
                                "location": "design.md",
                                "action": "removed_existing",
                            }
                        )

            elif conflict["type"] == "index_collision":
                if conflict["location"] == "spec.md":
                    lines = spec_content.split("\n")
                    new_lines = [
                        line
                        for line in lines
                        if not line.startswith(f"| {ticket_no} |")
                    ]
                    spec_content = "\n".join(new_lines)
                    resolved_conflicts.append(
                        {
                            "type": "index_collision",
                            "location": "spec.md",
                            "action": "removed_index_entry",
                        }
                    )

                elif conflict["location"] == "design.md":
                    lines = design_content.split("\n")
                    new_lines = [
                        line
                        for line in lines
                        if not line.startswith(f"| {ticket_no} |")
                    ]
                    design_content = "\n".join(new_lines)
                    resolved_conflicts.append(
                        {
                            "type": "index_collision",
                            "location": "design.md",
                            "action": "removed_index_entry",
                        }
                    )

        spec_path.write_text(spec_content)
        design_path.write_text(design_content)

        sync_result = sync_to_full_documents(ticket_no, date)

        return {
            "status": "resolved",
            "strategy_used": "overwrite",
            "resolved_conflicts": resolved_conflicts,
            "sync_result": sync_result,
        }

    elif resolution_strategy == "append":
        sync_result = sync_to_full_documents(ticket_no, date)

        return {
            "status": "resolved",
            "strategy_used": "append",
            "resolved_conflicts": [
                {
                    "type": c["type"],
                    "location": c["location"],
                    "action": "appended_duplicate",
                }
                for c in conflicts
            ],
            "sync_result": sync_result,
            "warning": "Duplicate entries created in full documents",
        }

    elif resolution_strategy == "skip":
        return {
            "status": "resolved",
            "strategy_used": "skip",
            "resolved_conflicts": [
                {
                    "type": c["type"],
                    "location": c["location"],
                    "action": "skipped_merge",
                }
                for c in conflicts
            ],
            "warning": "Ticket not merged to full documents",
        }

    elif resolution_strategy == "merge":
        manual_actions.append(
            {
                "type": "manual_merge_required",
                "location": "spec.md",
                "reason": "Content overlap requires manual review and merge",
                "existing_content": conflicts[0]["existing_content"],
                "new_content": conflicts[0]["new_content"],
            }
        )

        return {
            "status": "manual_required",
            "strategy_used": "merge",
            "resolved_conflicts": [],
            "manual_actions": manual_actions,
        }

    return {"status": "failed", "reason": "Unknown resolution strategy"}


if __name__ == "__main__":
    # Test sync
    result = sync_to_full_documents("SR2000010100001", "2026-06-02")
    print(f"Sync result: {result}")

    # Test conflict detection
    conflict_result = detect_merge_conflicts("SR2000010100001", "2026-06-02")
    print(f"Conflict detection: {conflict_result}")

    # Test conflict resolution
    if conflict_result["status"] == "conflict_detected":
        resolution_result = resolve_merge_conflict(
            "SR2000010100001", "2026-06-02", resolution_strategy="overwrite"
        )
        print(f"Resolution: {resolution_result}")
