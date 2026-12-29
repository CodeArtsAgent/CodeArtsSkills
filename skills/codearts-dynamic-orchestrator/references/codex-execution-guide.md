# Guide to Having Codex Execute the Orchestration Itself

When there is no Halo Engine, Codex acts as the orchestrator and executes the derived `orchestration.yaml` itself. This guide ensures that Codex running it itself and the engine execution share the same orchestration semantics, and that artifacts still land in the standard `codespec/changes/<change_name>/` path.

## Execution model

Codex plays the Conductor role: it advances in the order of `workflow.phases`, dispatches subagents in parallel when encountering `parallel_group`, skips when encountering `condition`, and retries when encountering `loop`. The actual work of each phase is delegated to subagents (Codex's subagent capability), and skills are mapped to the responsibilities of the corresponding `codearts-flow-*` skills.

## Advancement rules

1. **Parse the phases sequence**: read `workflow.phases` of `orchestration.yaml`.
2. **condition check**: evaluate `condition` for each phase; if false, skip it and record in the log.
3. **gate check**: check all `gate` rules before execution — `product_exists` uses a file existence check; `command` uses a shell execution to check the exit code; if it does not pass, pause and ask the user.
4. **Dispatch execution**:
   - `dispatch_mode: inline` → Codex calls the corresponding skill within the current session to execute.
   - `dispatch_mode: subagent` or multiple agents in `steps` → start a Codex subagent, isolated per the isolation semantics (worktree=new branch, readonly=read-only, inline=same context).
   - `parallel_group` → start multiple subagents in parallel for phases in the same group; a phase with `wait_for` waits for the corresponding group to fully complete before executing.
5. **verify check**: check the `verification` rules after execution — `product_exists` + `content_rule` (`contains`) use a file read check; if `severity: error` does not pass, trigger a loop retry.
6. **loop handling**: when a phase has `loop`, retry if verify fails; if it still fails after counting up to `max_iterations`, follow `on_exhaust` (default `manual` → pause and ask the user). If `break_on` is satisfied, exit early. Selective retry only reruns the phase specified by `retry_targets`.
7. **Artifact persistence**: all artifacts are written to the corresponding filenames under `codespec/changes/<change_name>/` (consistent with the products declaration).

## Subagent dispatch details

- **Sequential**: after the previous one completes and passes verify, start the next.
- **Concurrent** (`agents` with multiple roles): start in parallel once the same `depends_on` is satisfied; use subagents to run in parallel, and continue after all complete.
- **Handoff**: the main agent evaluates `handoff_rules.condition` to decide the handoff target; `target: self` means do not spawn.
- **GroupChat**: start the coordinator + participants; the coordinator controls the rounds, which exchange via a shared file (blackboard); terminate when `max_rounds` is reached or consensus is achieved.
- **Magentic**: start the manager; the manager autonomously decides to spawn workers (within the whitelist); destroy them when done.

## Blackboard and context passing

When there is no engine, use files to simulate the blackboard:
- Each agent's `outputs` are written to `codespec/changes/<change_name>/<output_name>` or a declared path.
- A downstream agent reads the upstream artifact file as input at startup (equivalent to `read_blackboard`).
- On completion, write the artifact file (equivalent to `report_result`).

## Resuming and idempotency

Before execution, first scan the existing artifacts under `codespec/changes/<change_name>/`. For phases whose gate is already satisfied (the upstream artifact exists) and whose verify has already passed (its own artifact exists and the content is compliant), skip execution. Resume from the first incomplete phase after an interruption.

## Execution log

Record in `codespec/changes/<change_name>/orchestration-run.md`: the start/end time of each phase, condition evaluation results, gate/verify results, loop iteration counts, subagent dispatch status, and skip reasons. This facilitates review and troubleshooting.

## Equivalence with the engine version

| Engine mechanism | Codex self-run equivalent |
|---------|---------------|
| Conductor schedules phases | Codex advances in the phases sequence |
| spawn SubAgent | Start a Codex subagent |
| Blackboard read/write | File system read/write of artifacts |
| Stop Hook GVR | Codex performs a verify check after execution |
| break_on evaluation | Codex reads the file to check contains |
| Condition Evaluator | Codex evaluates the condition expression |
| Parallel spawn | Codex parallel subagents |
