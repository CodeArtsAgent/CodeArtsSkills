#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
Semantic snapshot manager
Responsible for creating, reading, and validating semantic snapshot files

Snapshot types:
- phase_transition: Phase transition snapshot
- user_decision: User decision snapshot
- flow_pause: Flow pause snapshot
"""

import os
import yaml
import json
from datetime import datetime
from pathlib import Path


class SnapshotManager:
    """Semantic snapshot manager"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.snapshot_base_dir = self.project_root / ".codearts-flow" / "semantic-snapshots"

    def create_phase_snapshot(
        self,
        flowId: str,
        flowType: str,
        currentPhase: int,
        currentPhaseName: str,
        nextPhase: int,
        stateFileLocation: str,
        user_decisions: list,
        flow_definition_version: str = "v1.0.0"
    ) -> str:
        """
        Create a phase transition snapshot

        Args:
            flowId: Unique flow identifier
            flowType: Flow type (requirement_dev | bug_fix)
            currentPhase: Current phase number
            currentPhaseName: Current phase name
            nextPhase: Next phase number
            stateFileLocation: State file path
            user_decisions: User decision history
            flow_definition_version: Flow definition version

        Returns:
            Snapshot file path
        """
        snapshot_dir = self.snapshot_base_dir / flowId
        snapshot_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
        snapshot_file = snapshot_dir / f"snapshot-{timestamp}-phase.yaml"

        # Build the snapshot content
        snapshot_content = {
            "flowId": flowId,
            "snapshot_time": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "snapshot_type": "phase_transition",
            "flow_definition": {
                "flowType": flowType,
                "current_phase": currentPhase,
                "current_phase_name": currentPhaseName,
                "flow_definition_version": flow_definition_version
            },
            "current_phase_rules": {
                "constraint_refs": [
                    f"references/constraint-enforcement.md#PHASE-{currentPhase:02d}"
                ],
                "key_rules": [
                    "Checkpoint validation must be executed",
                    "Artifact files must exist"
                ]
            },
            "next_phase_rules": {
                "phase": nextPhase,
                "constraint_refs": [
                    f"references/constraint-enforcement.md#PHASE-{nextPhase:02d}"
                ],
                "key_rules": [
                    "The phase pre-check must pass"
                ]
            },
            "constraint_snapshot": {
                "hard_gates": [
                    "GLOBAL-01: Prohibited to skip initialization",
                    "GLOBAL-02: Prohibited to skip Welink validation",
                    "GLOBAL-03: Prohibited to use a non-standard reason",
                    "GLOBAL-04: Prohibited to accept unverified artifacts",
                    "GLOBAL-05: Prohibited to skip checkpoints"
                ],
                "standard_values": {
                    "notification_disabled_reason": [
                        "CLI not installed",
                        "not authenticated",
                        "configuration missing",
                        "disabled by user",
                        "network unreachable"
                    ],
                    "flowType": ["requirement_dev", "bug_fix"],
                    "executionMode": ["full_auto", "standard", "interactive"]
                }
            },
            "user_decisions": user_decisions,
            "recovery_instructions": {
                "greeting_message": f"An unfinished flow was detected (Phase {currentPhase}: {currentPhaseName}). Last paused at {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}.",
                "suggested_action": f"Continue {currentPhaseName} or start over?",

                "context_files": [stateFileLocation]
            }
        }

        # Write the snapshot file
        with open(snapshot_file, 'w', encoding='utf-8') as f:
            yaml.dump(snapshot_content, f, allow_unicode=True, default_flow_style=False)

        return str(snapshot_file)

    def create_decision_snapshot(
        self,
        flowId: str,
        question: str,
        answer: str,
        context: str,
        impact: list,
        affected_phases: list
    ) -> str:
        """
        Create a user decision snapshot

        Args:
            flowId: Unique flow identifier
            question: The decision question
            answer: The user's answer
            context: Decision context
            impact: The scope of impact of the decision
            affected_phases: List of affected phases

        Returns:
            Snapshot file path
        """
        snapshot_dir = self.snapshot_base_dir / flowId
        snapshot_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
        snapshot_file = snapshot_dir / f"snapshot-{timestamp}-decision.yaml"

        # Build the snapshot content
        snapshot_content = {
            "flowId": flowId,
            "snapshot_time": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "snapshot_type": "user_decision",
            "decision_record": {
                "question": question,
                "answer": answer,
                "context": context,
                "impact": impact
            },
            "impact_scope": {
                "affected_phases": affected_phases,
                "affected_constraints": [
                    f"PHASE-{phase:02d} constraints may be adjusted" for phase in affected_phases
                ]
            },
            "constraint_adjustment": {
                "removed_rules": [],
                "added_rules": []
            }
        }

        # Write the snapshot file
        with open(snapshot_file, 'w', encoding='utf-8') as f:
            yaml.dump(snapshot_content, f, allow_unicode=True, default_flow_style=False)

        return str(snapshot_file)

    def create_pause_snapshot(
        self,
        flowId: str,
        flowType: str,
        currentPhase: int,
        currentPhaseName: str,
        total_phases: int,
        completed_phases: list,
        stateFileLocation: str,
        products: dict,
        pending_tasks: list,
        user_decisions_summary: dict,
        flow_definition_version: str = "v1.0.0"
    ) -> str:
        """
        Create a flow pause snapshot

        Args:
            flowId: Unique flow identifier
            flowType: Flow type
            currentPhase: Current phase number
            currentPhaseName: Current phase name
            total_phases: Total phase count
            completed_phases: List of completed phases
            stateFileLocation: State file path
            products: Artifact file dictionary
            pending_tasks: List of tasks to be executed
            user_decisions_summary: Summary of user decisions
            flow_definition_version: Flow definition version

        Returns:
            Snapshot file path
        """
        snapshot_dir = self.snapshot_base_dir / flowId
        snapshot_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
        snapshot_file = snapshot_dir / f"snapshot-{timestamp}-pause.yaml"

        # Build the snapshot content
        snapshot_content = {
            "flowId": flowId,
            "snapshot_time": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "snapshot_type": "flow_pause",
            "flow_definition": {
                "flowType": flowType,
                "current_phase": currentPhase,
                "current_phase_name": currentPhaseName,
                "total_phases": total_phases,
                "completed_phases": completed_phases,
                "flow_definition_version": flow_definition_version
            },
            "current_state": {
                "state_file": stateFileLocation,
                "products": products,
                "pending_tasks": pending_tasks
            },
            "constraint_snapshot": {
                "hard_gates": [
                    "GLOBAL-01", "GLOBAL-02", "GLOBAL-03", "GLOBAL-04", "GLOBAL-05"
                ],
                "phase_specific": [f"PHASE-{currentPhase:02d}"],
                "standard_values_complete": True
            },
            "user_decisions_summary": user_decisions_summary,
            "recovery_instructions": {
                "greeting_message": f"An unfinished flow was detected (Phase {currentPhase}: {currentPhaseName}). Last paused at {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}. Completed Phase {','.join(map(str, completed_phases))}.",
                "suggested_action": f"Continue {currentPhaseName} or view progress?",

                "context_files": [
                    stateFileLocation,
                    *products.values()
                ]
            }
        }

        # Write the snapshot file
        with open(snapshot_file, 'w', encoding='utf-8') as f:
            yaml.dump(snapshot_content, f, allow_unicode=True, default_flow_style=False)

        return str(snapshot_file)

    def read_latest_snapshot(self, flowId: str) -> dict:
        """
        Read the latest snapshot

        Args:
            flowId: Unique flow identifier

        Returns:
            Snapshot content dictionary; returns None if it does not exist
        """
        snapshot_dir = self.snapshot_base_dir / flowId
        if not snapshot_dir.exists():
            return None

        # Find the latest snapshot file
        snapshot_files = list(snapshot_dir.glob("snapshot-*.yaml"))
        if not snapshot_files:
            return None

        latest_snapshot = max(snapshot_files, key=lambda f: f.stat().st_mtime)

        # Read the snapshot content
        with open(latest_snapshot, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def validate_snapshot_consistency(
        self,
        snapshot: dict,
        current_flow_version: str,
        current_constraints: list
    ) -> dict:
        """
        Validate snapshot consistency

        Args:
            snapshot: Snapshot content
            current_flow_version: Current flow definition version
            current_constraints: List of current constraint rules

        Returns:
            Validation result dictionary {is_valid: bool, warnings: list}
        """
        warnings = []

        # Validate flow definition version consistency
        snapshot_version = snapshot.get("flow_definition", {}).get("flow_definition_version")
        if snapshot_version != current_flow_version:
            warnings.append(
                f"Flow definition version mismatch (snapshot: {snapshot_version}, current: {current_flow_version})"
            )

        # Validate constraint rule consistency
        snapshot_constraints = snapshot.get("constraint_snapshot", {}).get("hard_gates", [])
        if set(snapshot_constraints) != set(current_constraints):
            warnings.append("Constraint rules have been updated; reinitialization is recommended")

        return {
            "is_valid": len(warnings) == 0,
            "warnings": warnings
        }

    def get_recovery_context(self, flowId: str) -> dict:
        """
        Get the recovery context

        Args:
            flowId: Unique flow identifier

        Returns:
            Recovery context dictionary
        """
        snapshot = self.read_latest_snapshot(flowId)
        if not snapshot:
            return None

        # Extract the recovery instructions
        recovery_instructions = snapshot.get("recovery_instructions", {})

        # Extract the flow definition
        flow_definition = snapshot.get("flow_definition", {})

        # Extract the constraint snapshot
        constraint_snapshot = snapshot.get("constraint_snapshot", {})

        # Extract the user decisions
        user_decisions = snapshot.get("user_decisions", [])

        return {
            "flowId": flowId,
            "flowType": flow_definition.get("flowType"),
            "currentPhase": flow_definition.get("current_phase"),
            "currentPhaseName": flow_definition.get("current_phase_name"),
            "snapshot_time": snapshot.get("snapshot_time"),
            "greeting_message": recovery_instructions.get("greeting_message"),
            "suggested_action": recovery_instructions.get("suggested_action"),
            "context_files": recovery_instructions.get("context_files", []),
            "current_phase_rules": snapshot.get("current_phase_rules", {}),
            "constraint_snapshot": constraint_snapshot,
            "user_decisions": user_decisions
        }


if __name__ == "__main__":
    # Test the snapshot manager
    manager = SnapshotManager(".")

    # Test the phase transition snapshot
    phase_snapshot_path = manager.create_phase_snapshot(
        flowId="codearts-flow-20260606-1430",
        flowType="requirement_dev",
        currentPhase=2,
        currentPhaseName="Design phase",
        nextPhase=3,
        stateFileLocation=".codearts-flow/state/2026-06-06/state-SR2000010100001.yaml",
        user_decisions=[
            {"timestamp": "2026-06-06T13:00:00Z", "question": "Enable Welink notifications?", "answer": "Enable"}
        ]
    )
    print(f"Phase snapshot created: {phase_snapshot_path}")

    # Test the user decision snapshot
    decision_snapshot_path = manager.create_decision_snapshot(
        flowId="codearts-flow-20260606-1430",
        question="Skip the code check phase?",
        answer="Skip",
        context="The user chose quick iteration mode",
        impact=["phase_4_skipped=true"],
        affected_phases=[4, 5, 6]
    )
    print(f"Decision snapshot created: {decision_snapshot_path}")

    # Test the flow pause snapshot
    pause_snapshot_path = manager.create_pause_snapshot(
        flowId="codearts-flow-20260606-1430",
        flowType="requirement_dev",
        currentPhase=3,
        currentPhaseName="Development phase",
        total_phases=8,
        completed_phases=[1, 2],
        stateFileLocation=".codearts-flow/state/2026-06-06/state-SR2000010100001.yaml",
        products={"proposal.md": "codespec/changes/20260603-SR2000010100001/proposal.md"},
        pending_tasks=["Generate tasks.md", "Execute development tasks"],
        user_decisions_summary={"total_decisions": 5, "key_decisions": ["Enable Welink notifications"]}
    )
    print(f"Pause snapshot created: {pause_snapshot_path}")

    # Test reading the latest snapshot
    latest_snapshot = manager.read_latest_snapshot("codearts-flow-20260606-1430")
    print(f"Latest snapshot type: {latest_snapshot.get('snapshot_type')}")

    # Test getting the recovery context
    recovery_context = manager.get_recovery_context("codearts-flow-20260606-1430")
    print(f"Recovery greeting: {recovery_context.get('greeting_message')}")
