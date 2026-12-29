# codeArts Dynamic Orchestrator

> Just say in plain words "I want to add a security scan", and it will rework the standard workflow for you, install it into the engine automatically, and it is ready to run.

---

## What it can do

On the codeArts standard workflows (requirement-dev / bug-fix, etc.), it does three things through **conversation**:

| Operation | Example |
|------|------|
| **Add** a phase | "Add a security scan after development" |
| **Replace** a phase | "Replace review with code-reviewer" |
| **Remove** a phase | "Doc changes don't need testing, remove testing" |

> ⚠️ It does not split existing phases. Parallelism happens at the step layer via `mode: concurrent`, not by splitting a phase.

---

## How to use it

### 1. Say it in plain words

```
/codearts-dynamic-orchestrator Based on the bug-fix workflow, I want to add a security audit phase
```

It's fine if you don't know YAML, don't know the DSL, and don't know what gate/verify are. Just say clearly what you want to do.

### 2. It asks, you answer

**One popup at a time**, one question per turn: which skill to use → which tool to pick → where to insert → whether the plan is right. It fills in whatever it can infer and only asks about what it can't.

### 3. Generate the QWP package into the engine's workflow directory

After validation passes, it **automatically** generates the complete QWP package into the engine's `workflow/` directory (dynamically discovering the latest version, not hard-coding the path). It copies the whole baseline package and then modifies it, rather than generating only a workflow.yaml. It includes workflow.yaml, codeagent-extension.json, agents/, commands/, validation/, templates/, install.js, so no file is missing and it can run.

### 4. Automatically copy skills to the engine's skills directory

If the package contains a `skills/` subdirectory, it **automatically** copies each skill into the engine's `skills/` directory (comparing by version number; higher versions overwrite lower ones, lower versions are skipped). You don't need to run install manually.

### 5. Run it

Once packaged, use the engine's run command, passing in a ticket number or description:

```
/codearts-halo-engine-run DTS-12345
```

The engine automatically matches a workflow by ticket prefix/keyword and executes in the phase order of workflow.yaml — gate checks, agent dispatch, verify validation, loop retries, all automatic. You can also force a specific one with `--workflow-type <package-name>`.

> ⚠️ The package's commands (e.g. `/fix-issue`) call the agent directly and **do not go through engine orchestration** (no gate/verify/loop). Only the engine run command executes in orchestrated phase order.

---

## Thinking process

```
Understand the request → decide the skill first → read SKILL.md to compare responsibilities (overlap analysis) → determine insertion point
→ derive gate/verify/products/agent → confirm one by one via popups → write the QWP package → validate (0 errors)
→ copy skills → deliver
```

> Multiple phases are processed one at a time, finishing one before starting the next. The overlap analysis for the Nth phase is based on the new flow after the first N-1 phases have been inserted.

---

## FAQ

| Question | Answer |
|------|------|
| Don't know where to insert? | It recommends based on the skill's responsibility and flow logic; you confirm or choose an alternative |
| The skill isn't in the engine? | Choose "provide path", send the SKILL.md path, and it automatically reads the references and copies them into the engine's skills/ directory |
| Where do products go? | Read from the baseline template, not hard-coded. Ones not in the standard directory automatically get a collection step added |
| Will it break the original workflow? | No, it copies one and modifies the copy, leaving the original template untouched; changes are recorded in orchestration-plan.md |
| Do replace/remove break downstream? | It automatically repairs gate/wait_for/products dependency chains |
| Command vs engine run? | A command calls the agent directly without orchestration; engine run has full gate/verify/loop |

---

## Installing the Skill

Place it under `~/.cac/skills/` and trigger it with `/codearts-dynamic-orchestrator`.

---

## Quick principles recap

✅ Only do three things: add, replace, remove
✅ Decide the skill first, then analyze overlap (read the SKILL.md content, not the name)
✅ Fill in everything inferable yourself, don't push it onto the user
✅ Ask one popup at a time, don't dump text
✅ Copy the whole baseline package and then modify it, no missing files
✅ Leave the original template untouched, the package is independent and reusable
✅ Every decision is recorded and traceable
✅ The package is automatically installed into the engine, no manual install needed
❌ Do not split existing phases
❌ Don't make the user fill in forms or run commands
