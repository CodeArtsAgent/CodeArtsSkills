#!/usr/bin/env python3
"""validate_orchestration.py - validate workflow.yaml against DSL v1.1 rules.

Checks:
  - phase id unique
  - step id unique within phase
  - skill_ref / agent / agents references exist
  - parallel_group / wait_for pairing
  - governance.holder is a known role or in agents pool
  - subagent parent points to type=agent (if agents have type)
  - path prefix consistency (all gate/verify paths use same variable + dir prefix)
Exit: 0=pass, 1=fail.

Usage: python validate_orchestration.py <path/to/workflow.yaml>
"""
import os
import re
import sys

import yaml


BUILTIN_PREFIX = "codearts-flow-"
ROLE_HOLDERS = {"engine", "agent", "human", "system", "user", "reviewer", "manager"}
PATH_VAR_RE = re.compile(r'\{\{variables\.(\w+)\}\}')


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _collect_names(items, key="name"):
    """Return a set of values for *key* across *items* that contain it."""
    return {item[key] for item in items if key in item}


def _check_agent_refs(step, agent_names, pid, sid, errors):
    """Validate all agent references declared on a single step."""
    a = step.get("agent")
    if a and a not in agent_names:
        errors.append(f"phase `{pid}` step `{sid}` agent not found: {a}")
    for a in (step.get("agents") or []):
        if a not in agent_names:
            errors.append(f"phase `{pid}` step `{sid}` agents not found: {a}")
    for r in (step.get("handoff_rules") or []):
        t = r.get("target")
        if t and t != "self" and t not in agent_names:
            errors.append(f"phase `{pid}` step `{sid}` handoff target not found: {t}")
    gc = step.get("group_chat")
    if gc:
        c = gc.get("coordinator")
        if c and c not in agent_names:
            errors.append(f"phase `{pid}` step `{sid}` group_chat.coordinator not found: {c}")
        for pp in (gc.get("participants") or []):
            if pp not in agent_names:
                errors.append(f"phase `{pid}` step `{sid}` group_chat.participants not found: {pp}")
    mg = step.get("magentic")
    if mg:
        m = mg.get("manager")
        if m and m not in agent_names:
            errors.append(f"phase `{pid}` step `{sid}` magentic.manager not found: {m}")
        for w in (mg.get("workers") or []):
            if w not in agent_names:
                errors.append(f"phase `{pid}` step `{sid}` magentic.workers not found: {w}")


def _validate_step(step, agent_names, skill_exists, pid, errors, warnings):
    sid = step.get("id")
    ref = step.get("skill_ref")
    if ref and not skill_exists(ref):
        warnings.append(
            f"phase `{pid}` step `{sid}` skill_ref non-builtin: {ref} (confirm installed)"
        )
    _check_agent_refs(step, agent_names, pid, sid, errors)
    return sid


def validate(doc):
    errors = []
    warnings = []

    phases = doc.get("phases") or []
    agents = doc.get("agents") or []
    skills = doc.get("skills") or []
    governance = doc.get("governance") or []

    skill_names = _collect_names(skills)
    agent_names = _collect_names(agents)

    def skill_exists(name):
        return name in skill_names or name.startswith(BUILTIN_PREFIX)

    # 1. phase id unique
    phase_ids = []
    seen = set()
    for p in phases:
        pid = p.get("id")
        if pid:
            if pid in seen:
                errors.append(f"phase id duplicate: {pid}")
            seen.add(pid)
            phase_ids.append(pid)

    # 2. per-phase: step id unique + step references
    for p in phases:
        pid = p.get("id", "?")
        steps = p.get("steps") or []
        step_seen = set()
        for s in steps:
            sid = s.get("id")
            if sid:
                if sid in step_seen:
                    errors.append(f"phase `{pid}` step id duplicate: {sid}")
                step_seen.add(sid)
            _validate_step(s, agent_names, skill_exists, pid, errors, warnings)

    # 3. parallel_group / wait_for pairing
    declared_groups = {p["parallel_group"] for p in phases if p.get("parallel_group")}
    for p in phases:
        for g in (p.get("wait_for") or []):
            if g not in declared_groups:
                errors.append(f"phase `{p.get('id')}` wait_for references undeclared parallel_group: {g}")

    # 4. depends_on
    phase_id_set = set(phase_ids)
    for p in phases:
        for d in (p.get("depends_on") or []):
            if d not in phase_id_set:
                errors.append(f"phase `{p.get('id')}` depends_on not found: {d}")

    # 5. governance.holder — holder can be a role name (engine/agent/human/etc.)
    #    or an agent name from the agents pool. Only validate if it is NOT a
    #    known role name AND not in the agents pool.
    for g in governance:
        h = g.get("holder")
        if h and agents and h not in agent_names and h not in ROLE_HOLDERS:
            warnings.append(f"governance holder not in agents pool or known roles: {h}")

    # 6. agents parent (if type=subagent declared)
    for a in agents:
        if a.get("type") == "subagent" or a.get("parent"):
            parent = a.get("parent")
            if not parent:
                errors.append(f"subagent `{a.get('name')}` missing parent")
            elif parent not in agent_names:
                errors.append(f"subagent `{a.get('name')}` parent not found: {parent}")

    return errors, warnings


def check_path_consistency(doc):
    """Check that gate/verify paths use the base template's product dir prefix,
    not a hardcoded one. Detects mismatched prefixes across phases."""
    errors = []
    warnings = []
    phases = doc.get("phases") or []

    # Extract all (dir_prefix, var_name) pairs from gate/verify across all phases
    prefixes = set()
    for p in phases:
        pid = p.get("id", "?")
        steps = p.get("steps") or []
        for s in steps:
            for check_type in ("gate", "verify"):
                for item in (s.get(check_type) or []):
                    path = item.get("path") if isinstance(item, dict) else None
                    if path and "{{variables." in path:
                        m = PATH_VAR_RE.search(path)
                        if m:
                            var_name = m.group(1)
                            idx = path.find("{{variables.")
                            prefix = path[:idx] if idx > 0 else ""
                            prefixes.add((prefix, var_name))

    # If multiple different prefixes or variable names found, warn
    var_names = {v for _, v in prefixes}
    if len(var_names) > 1:
        warnings.append(
            f"Multiple variable names in paths: {var_names}. "
            "Paths should use the base template's variable consistently."
        )
    dir_prefixes = {p for p, _ in prefixes}
    if len(dir_prefixes) > 1:
        warnings.append(
            f"Multiple directory prefixes in paths: {dir_prefixes}. "
            "Paths should use the base template's product dir prefix consistently."
        )

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python validate_orchestration.py <workflow.yaml>")
    path = sys.argv[1]
    if not os.path.isfile(path):
        sys.exit(f"file not found: {path}")
    doc = load(path)
    errors, warnings = validate(doc)
    p_errors, p_warnings = check_path_consistency(doc)
    warnings.extend(p_warnings)
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}")
    if errors:
        sys.exit(1)
    print(f"OK: {path} (errors=0, warnings={len(warnings)})")
    sys.exit(0)


if __name__ == "__main__":
    main()
