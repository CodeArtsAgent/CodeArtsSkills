# req-flow2 Orchestration Decision Record

## Original User Requirement

> Create a requirement development workflow for me, named req-flow2

Additional details after clarification:
- Engine: codearts-halo-engine (this time via the codearts-dynamic-orchestrator skill)
- Phases: streamlined 5 phases (requirement analysis → design → development → create MR → merge MR), removing code check
- How to run: `/req-flow2`
- Transitions: follow the req-flow style (requirement analysis / design / merge MR require manual confirmation; development / create MR advance automatically)

## Baseline

requirement-dev v3.0.0 (9 phases)

## Decisions

| Operation | Object | Description | Rationale |
|------|------|------|------|
| REMOVE | code-check | Remove the code check phase | User specified removing code check |
| REMOVE | testing | Remove the test validation phase | The streamlined 5 phases do not include testing |
| REMOVE | review | Remove the code review phase | The streamlined 5 phases do not include review |
| REMOVE | archive | Remove the archive phase | The streamlined 5 phases do not include archiving |
| KEEP | requirement | flow_type=ask_confirm | Baseline / req-flow style |
| KEEP | design | flow_type=ask_confirm | Baseline / req-flow style |
| MODIFY | development | flow_type: ask_confirm → auto_continue | req-flow style (development advances automatically) |
| MODIFY | mr-create | flow_type: ask_confirm → auto_continue; gate: test-validation.yaml → dev-validation.yaml | req-flow style + dependency-chain fix (testing removed) |
| MODIFY | mr-merge | gate: merge-log.md → mr-summary.md | Dependency-chain fix (archive removed) |

## Dependency Chain Fixes

- mr-create.gate: originally checked the testing artifact `test-validation.yaml`; after testing was removed, it checks the development artifact `dev-validation.yaml` instead.
- mr-merge.gate: originally checked the archive artifact `merge-log.md`; after archive was removed, it checks the mr-create artifact `mr-summary.md` instead.
- development.loop.break_on: points to its own artifact `dev-validation.yaml`, unaffected.

## Story Push Enhancement (2026-11-26)

Requirement: after requirement analysis completes and before asking whether to enter design, add the ability to "ask whether to push the Story to CodeArts Req".

Key mechanism constraints (investigation conclusions):
- Each step in req-flow2 carries `type: agent`, and at runtime it goes through the engine's **v1.1 path** (`computeNextStepV11 → handleAgentStepV11 → buildAgentWorkInstruction`).
- That path only reads the step's `prompt` / `phase_description` / `products` / `verify` / `gate`; it **does not read `skill_calls`, nor `flow_type`**.
- Therefore `skill_calls` (skill-bindings.yaml) is ineffective for req-flow2; the native `flow_type: ask_confirm` also does not take effect under v1.1 (the flow is in fact fully automatic).

Implementation approach (user's choice: merge into the requirement phase, no new phase added):
- Within the `requirement` phase, add `story_push_step` after `requirement_step` (`type: agent`, `skill_ref: codearts-req-workitem`).
- `story_push_step`: first use AskUserQuestion to ask whether to push; if confirmed, follow the codearts-req-workitem flow to identify the project/model and create the Story (Scrum: `CreateIssueV4`, tracker_id=7=Story; IPD: `CreateIpdProjectIssue`/`BatchCreateIssuesV2`), and generate `story-push-report.md`; if declined, record "skipped".
- gate: proposal.md / delta-spec.md exist; verify: story-push-report.md exists and contains "推送结果" (push result, kept in Chinese as a matching contract).
- Under v1.1, multiple steps in the same phase execute in order (supported by `advanceToNextStepV11`), so adding a step within requirement achieves "analysis complete → push prompt → enter design".

Not addressed for now: the issue that the 3 ask_confirm manual confirmation points do not take effect under v1.1 (the user chose to keep the status quo and revisit later).

## Delivery

- QWP package: `{engine_root}/workflow/req-flow2/`
- Shortcut entry: `~/.codeartsdoer/skills/req-flow2/SKILL.md` (`/req-flow2`)
