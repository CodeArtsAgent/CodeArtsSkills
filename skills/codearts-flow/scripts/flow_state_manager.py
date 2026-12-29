#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
Codearts Flow state manager
Responsible for reading, writing, and updating flow state files
"""

import os
import json
from datetime import datetime
from pathlib import Path

STATE_DIR = ".superpower-with-files"
TASK_PLAN_FILE = "task_plan.md"
PROGRESS_FILE = "progress.md"
FINDINGS_FILE = "findings.md"
HANDOFF_FILE = "handoff.md"


class FlowStateManager:
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.state_dir = self.project_root / STATE_DIR

    def init_flow(self, flow_id: str, requirement_no: str = None):
        """Initialize the flow state files"""
        self.state_dir.mkdir(parents=True, exist_ok=True)

        # Create task_plan.md
        task_plan_content = self._generate_task_plan(flow_id, requirement_no)
        (self.state_dir / TASK_PLAN_FILE).write_text(
            task_plan_content, encoding="utf-8"
        )

        # Create progress.md
        progress_content = self._generate_progress_header(flow_id)
        (self.state_dir / PROGRESS_FILE).write_text(progress_content, encoding="utf-8")

        # Create findings.md
        (self.state_dir / FINDINGS_FILE).write_text(
            "# Research findings and decision records\n\n", encoding="utf-8"
        )

        return True

    def _generate_task_plan(self, flow_id: str, requirement_no: str = None) -> str:
        """Generate the task_plan.md content"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return f"""# Codearts Flow Task Plan

## Flow information
- Flow ID: {flow_id}
- Start time: {now}
- Current phase: Requirement analysis
- Requirement ticket: {requirement_no or "to be entered"}
- Branch name: to be created

## Phase progress
| # | Phase | Status | Start time | Completion time | Artifact path |
|---|------|------|----------|----------|----------|
| 1 | Requirement analysis | 🔄 In progress | {now} | - | docs/product/PRODUCT.md |
| 2 | Design | ⏳ Not started | - | - | docs/architecture/ARCHITECTURE.md |
| 3 | Development | ⏳ Not started | - | - | - |
| 4 | Code check | ⏳ Not started | - | - | - |
| 5 | Review | ⏳ Not started | - | - | - |
| 6 | MR | ⏳ Not started | - | - | - |
| 7 | Testing | ⏳ Not started | - | - | - |

## Document sync status
- Product document: ⏳ To be updated
- Architecture document: ⏳ To be updated
- Document consistency: ⏳ To be checked

## Confirmation checkpoint records
- [{now}] Flow started

---
*Last Updated: {now}*
"""

    def _generate_progress_header(self, flow_id: str) -> str:
        """Generate the progress.md content"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return f"""# Codearts Flow Execution Progress

## Flow ID: {flow_id}

---

### [{now}] Flow started

---
*Last Updated: {now}*
"""

    def update_phase_status(
        self,
        phase_num: int,
        status: str,
        start_time: str = None,
        complete_time: str = None,
        product_path: str = None,
    ):
        """Update the phase status"""
        task_plan_path = self.state_dir / TASK_PLAN_FILE
        content = task_plan_path.read_text(encoding="utf-8")

        # Update the corresponding phase row
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.startswith(f"| {phase_num} |"):
                parts = line.split("|")
                parts[2] = f" {status} "
                if start_time:
                    parts[4] = f" {start_time} "
                if complete_time:
                    parts[5] = f" {complete_time} "
                if product_path:
                    parts[6] = f" {product_path} "
                lines[i] = "|".join(parts)
                break

        task_plan_path.write_text("\n".join(lines), encoding="utf-8")

    def append_progress(self, message: str):
        """Append a progress log"""
        progress_path = self.state_dir / PROGRESS_FILE
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        content = progress_path.read_text(encoding="utf-8")
        content += f"\n### [{now}] {message}\n\n---\n*Last Updated: {now}*\n"
        progress_path.write_text(content, encoding="utf-8")

    def record_checkpoint(self, checkpoint_num: int, result: str):
        """Record the confirmation checkpoint result"""
        task_plan_path = self.state_dir / TASK_PLAN_FILE
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        content = task_plan_path.read_text(encoding="utf-8")
        content += f"\n- [{now}] Confirmation checkpoint {checkpoint_num}: {result}\n"
        task_plan_path.write_text(content, encoding="utf-8")

    def get_current_phase(self) -> int:
        """Get the current phase"""
        task_plan_path = self.state_dir / TASK_PLAN_FILE
        if not task_plan_path.exists():
            return 0
        content = task_plan_path.read_text(encoding="utf-8")
        for line in content.split("\n"):
            if "Current phase:" in line:
                phase_name = line.split(":")[1].strip()
                phase_map = {
                    "Requirement analysis": 1,
                    "Design": 2,
                    "Development": 3,
                    "Code check": 4,
                    "Review": 5,
                    "MR": 6,
                    "Testing": 7,
                }
                return phase_map.get(phase_name, 0)
        return 0

    def flow_exists(self) -> bool:
        """Check whether the flow exists"""
        return (self.state_dir / TASK_PLAN_FILE).exists()


if __name__ == "__main__":
    # Test
    manager = FlowStateManager(".")
    manager.init_flow("hw-flow-20260513-1020", "SR2000010100001")
    print("State files created successfully")
