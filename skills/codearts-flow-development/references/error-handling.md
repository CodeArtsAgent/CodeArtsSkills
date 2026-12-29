# Development phase error handling

## brainstorming failure

**Failure strategy**: record the error and ask the user whether to continue

```python
try:
    brainstorming_result = skill(name='codearts-flow-brainstorming')
except Exception:
    log_error("brainstorming failed")
    user_choice = question("Requirement exploration failed. Continue?", ["continue flow", "terminate flow"])
    if user_choice == "terminate flow":
        raise SystemExit("Phase 3 failed at brainstorming")
```

## write-plan failure

**Failure strategy**: record the error and ask the user whether to continue

```python
try:
    write_plan_result = skill(name='codearts-flow-write-plan')
except Exception:
    log_error("write-plan failed")
    user_choice = question("Plan authoring failed. Continue?", ["continue flow", "terminate flow"])
    if user_choice == "terminate flow":
        raise SystemExit("Phase 3 failed at write-plan")
```

## exec-plan failure

**Failure strategy**: record the error and ask the user whether to continue

```python
try:
    exec_plan_result = skill(name='codearts-flow-exec-plan')
except Exception:
    log_error("exec-plan failed")
    user_choice = question("TDD execution failed. Continue?", ["continue flow", "terminate flow"])
    if user_choice == "terminate flow":
        raise SystemExit("Phase 3 failed at exec-plan")
```

## dev-validation.yaml status is Fail

**Failure strategy**: output a warning and ask the user whether to continue

```python
if validation_status == "Fail":
    output("⚠️ Development validation failed, dev-validation.yaml status: Fail")
    user_choice = question("Validation failed. Continue to the next phase?", ["continue flow", "terminate flow"])
    if user_choice == "terminate flow":
        raise SystemExit("Phase 3 validation failed")
```

## State file update failure

**Failure strategy**: output a warning and continue the flow (non-blocking)

```python
try:
    skill(name='codearts-flow-state', action='write', data=state_update)
except Exception:
    output("⚠️ State file update failed; continuing the flow")
```
