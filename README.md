# CodeArts Skills

Custom skills for the [CodeArts](https://www.huaweicloud.com/intl/en-us/product/codearts.html) coding assistant.

## Installation

```bash
npx skills add https://github.com/codeartsagent/codeartsskills --skill <skill-name>
```

Then restart CodeArts. The skill will be available in your next session.

---

## Skills

### skill-installer

Single entry point to install, update, delete, or check the status of any supported CodeArts skill/tool. Consolidates four installers behind one skill — **superpowers**, **office-mcp**, **playwright-cli**, and **openspec** — as internal adapter modules. Specify the target via `--target <name>` (or positionally). 

**Installation:**

```bash
npx skills add https://github.com/codeartsagent/codeartsskills --skill skill-installer -a codearts-agent
```

**Usage:**

```bash
node skills/skill-installer/scripts/installer.js list
node skills/skill-installer/scripts/installer.js init   --target <name> [--project|--user]
node skills/skill-installer/scripts/installer.js update --target <name> [--project|--user]
node skills/skill-installer/scripts/installer.js delete --target <name> [--project|--user]
node skills/skill-installer/scripts/installer.js status [--target <name>] [--project|--user]
```

Positional shorthand: `init openspec` ≡ `init --target openspec`.

**Example — install openspec globally (CLI or natural language):**

```bash
node skills/skill-installer/scripts/installer.js init --target openspec --user
```
Or just tell CodeArts: *"install openspec globally"* / *"安装 openspec 到用户级别"*.

| Command | Description |
|---------|-------------|
| `list` | List supported targets with scopes, commands, and descriptions |
| `init --target <name>` | Install the target into the resolved scope |
| `update --target <name>` | Regenerate/refresh the target from latest source |
| `delete --target <name>` | Uninstall the target (clean; manifest-tracked where applicable) |
| `status [--target <name>]` | Health of one target, or all targets if `--target` omitted |

**Supported targets:**

| Target | Scopes | Commands | Source | Installs |
|--------|--------|----------|--------|----------|
| `superpowers` | project, user | init, update, delete | [obra/superpowers](https://github.com/obra/superpowers) | 14 Superpowers skills + bootstrap |
| `office-mcp` | project | init, update, delete, status | [claude-office-skills/skills](https://github.com/claude-office-skills/skills/tree/main/mcp-servers/office-mcp) | MCP server (39 Word/Excel/PPT/PDF/OCR tools) + skill + MCP config |
| `playwright-cli` | project, user | init, update, delete, status | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) | playwright-cli skill + `@playwright/cli` + chromium |
| `openspec` | project, user | init, update, delete, status | [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) | OpenSpec SDD skills (propose/explore/apply/sync/archive) |

Capability gating rejects unsupported combos up front — e.g. `init --target office-mcp --user` errors (project scope only); `status --target superpowers` errors (no status command).

**Scope:**

| Flag | Scope | Skills Path | Status File |
|------|-------|-------------|-------------|
| `--project` | Single project | `<project>/.codeartsdoer/skills/` | `ProjectSkillStatus.txt` |
| `--user` | All projects | `~/.codeartsdoer/skills/` | `UserSkillStatus.txt` |
| _(omit)_ | Auto-detect | Project if `.codeartsdoer/` exists in cwd, else user | — |

**ALSO, YOU CAN USE NATURAL LANGUAGE TO LET THIS SKILL INSTALL/UPDATE/DELETE any supported target for you** — just name the target (e.g. "install openspec", "更新 office-mcp", "uninstall superpowers").

**Requirements:** Node.js (≥ 20.19.0 for openspec; ≥ 18 otherwise), npm, and git — all already required by CodeArts. Individual targets may install global packages (openspec CLI, `@playwright/cli`) or download browsers automatically. Works on Windows, Linux, and macOS.

**Verify:** after install + restart, ask CodeArts something target-specific — e.g. "Propose a new feature using OpenSpec", "Read the Excel file at ./data.xlsx", "Tell me about your superpowers", or "Open https://example.com with playwright-cli".

**Testing:** the skill ships with a zero-dependency test suite:

```bash
node skills/skill-installer/scripts/test/run.js            # fast: dispatcher + lib + openspec E2E
node skills/skill-installer/scripts/test/run.js --e2e      # + superpowers
node skills/skill-installer/scripts/test/run.js --all      # + office-mcp, playwright-cli (heavy)
```

---

### code-arena-cn

评测/对比基于同一需求的多个Agent代码实现并打分。按两套独立 rubric（通用 Basic /100 + 本轮需求 Round /100，各加最高 +10 动态加分）评测，产出中英双语报告，覆盖 API / 视觉 / SAST / 架构 / 治理 / 覆盖率评测。

请将需要评测的多个项目放在同一个工作空间下，并使用任意Code Agent打开

> **当前仅支持基于 Node.js 技术栈的评测。**

**Installation:**

```bash
npx skills add https://github.com/codeartsagent/codeartsskills --skill code-arena-cn
```

**Usage — 在 CodeArts 中输入以下指令即可触发：**

```
开始一轮评测
评估项目 <name1>的<branch1>,<name1>的<branch2>,<name2>的<branch2>,<name3>的<branch3>
原始需求为 <raw prompt>
```

**评测工具：**

Skill 会自动检测评测所需工具是否已安装，如缺失会自动安装，无需手动配置。覆盖工具包括：semgrep、dependency-cruiser、eslint、jscpd、license-checker、cloc、Playwright+Chromium、playwright-cli skill。

---

### code-arena-en

Evaluate, score, and compare multiple implementations of the same requirement — different builds of multi code agents. Uses two independent rubrics (Basic /100 + Round /100, each up to +10 dynamic bonus), produces bilingual (EN + CN) reports, covering API / visual / SAST / architecture / governance / coverage checks.

Please put multi projects in the same workspace and open with one code agent tool(e.g. Claude Code, Codex, Trae, Qoder, Cursor, CodeArts, etc.)

> **Currently only supports Node.js tech stack evaluation.**

**Installation:**

```bash
npx skills add https://github.com/codeartsagent/codeartsskills --skill code-arena-en
```

**Usage — trigger in CodeArts with:**

```
Start an evaluation round
Evaluate project <name1>的<branch1>,<name1>的<branch2>,<name2>的<branch2>,<name3>的<branch3>
Raw Requirement <raw prompt>
```

**Evaluation tools:**

The skill auto-detects whether required evaluation tools are installed and installs missing ones automatically — no manual setup needed. Covers: semgrep, dependency-cruiser, eslint, jscpd, license-checker, cloc, Playwright+Chromium, playwright-cli skill.

---

### CodeArts SDLC skills

These 49 skills support requirements analysis, development, debugging, testing and review in CodeArts Agent. Select a skill by its directory name.

**Try a standalone skill**

```bash
npx skills add https://github.com/CodeArtsAgent/CodeArtsSkills --skill verification-before-completion
```

Restart the agent and ask it to verify the latest change, run the relevant checks and show the evidence before reporting success. Review the selected skill and its prerequisites before allowing access to a repository or cloud account.

**Skill directory**

#### Planning and specifications

[`acceptance-criteria-generator`](skills/acceptance-criteria-generator/SKILL.md), [`api-spec-designer`](skills/api-spec-designer/SKILL.md), [`spec-story-generator`](skills/spec-story-generator/SKILL.md), [`sdd-validate-code`](skills/sdd-validate-code/SKILL.md), [`writing-plans`](skills/writing-plans/SKILL.md)

#### Workflow orchestration

[`codearts-dynamic-orchestrator`](skills/codearts-dynamic-orchestrator/SKILL.md), [`req-flow2`](skills/req-flow2/SKILL.md), [`codearts-flow`](skills/codearts-flow/SKILL.md), [`codearts-flow-compose`](skills/codearts-flow-compose/SKILL.md), [`codearts-flow-dry-run`](skills/codearts-flow-dry-run/SKILL.md), [`codearts-flow-telemetry`](skills/codearts-flow-telemetry/SKILL.md)

#### Development phases

[`codearts-flow-archive`](skills/codearts-flow-archive/SKILL.md), [`codearts-flow-brainstorming`](skills/codearts-flow-brainstorming/SKILL.md), [`codearts-flow-code-check`](skills/codearts-flow-code-check/SKILL.md), [`codearts-flow-design`](skills/codearts-flow-design/SKILL.md), [`codearts-flow-development`](skills/codearts-flow-development/SKILL.md), [`codearts-flow-doc-init`](skills/codearts-flow-doc-init/SKILL.md), [`codearts-flow-exec-plan`](skills/codearts-flow-exec-plan/SKILL.md), [`codearts-flow-mr`](skills/codearts-flow-mr/SKILL.md), [`codearts-flow-requirement`](skills/codearts-flow-requirement/SKILL.md), [`codearts-flow-review`](skills/codearts-flow-review/SKILL.md), [`codearts-flow-testing`](skills/codearts-flow-testing/SKILL.md), [`codearts-flow-write-plan`](skills/codearts-flow-write-plan/SKILL.md)

#### Defect investigation and fixes

[`bug-fix-summary`](skills/bug-fix-summary/SKILL.md), [`cross-repo-issue-relevance-analysis`](skills/cross-repo-issue-relevance-analysis/SKILL.md), [`dynamic-root-cause-localization`](skills/dynamic-root-cause-localization/SKILL.md), [`fix-build-command`](skills/fix-build-command/SKILL.md), [`issue-analysis`](skills/issue-analysis/SKILL.md), [`issue-download`](skills/issue-download/SKILL.md), [`issue-reproduction`](skills/issue-reproduction/SKILL.md), [`patch-generation`](skills/patch-generation/SKILL.md), [`stack-trace-extractor`](skills/stack-trace-extractor/SKILL.md), [`static-root-cause-localization`](skills/static-root-cause-localization/SKILL.md)

#### Review and testing

[`code-reviewer`](skills/code-reviewer/SKILL.md), [`code-smell-detector`](skills/code-smell-detector/SKILL.md), [`huawei-java-coding-standards`](skills/huawei-java-coding-standards/SKILL.md), [`java-ut-generator`](skills/java-ut-generator/SKILL.md), [`test-driven-development`](skills/test-driven-development/SKILL.md), [`test-edge-case-analyzer`](skills/test-edge-case-analyzer/SKILL.md), [`unit-test-fixer`](skills/unit-test-fixer/SKILL.md), [`verification-before-completion`](skills/verification-before-completion/SKILL.md)

#### Project context and implementation

[`codebase-structure`](skills/codebase-structure/SKILL.md), [`html-report-exporter`](skills/html-report-exporter/SKILL.md), [`image-analyze-improvement`](skills/image-analyze-improvement/SKILL.md), [`legacy-code-summarizer`](skills/legacy-code-summarizer/SKILL.md), [`ng-devui-practices`](skills/ng-devui-practices/SKILL.md), [`obsidian-search`](skills/obsidian-search/SKILL.md), [`subagent-driven-development`](skills/subagent-driven-development/SKILL.md), [`vue-devui-practices`](skills/vue-devui-practices/SKILL.md)

#### Workflow prerequisites

- The workflow skills coordinate other skills by name. Check the project’s available skills and [dependency list](skills/codearts-flow/dependencies.yaml) before starting a multi-stage run. Native Python helpers, Bash scripts and Java tools have their own prerequisites. Windows users need Git Bash or WSL for shell helpers.
- The dynamic orchestrator and `/req-flow2` expect a compatible Halo engine installed separately. The [five-stage workflow](skills/req-flow2/workflow/req-flow2/workflow.yaml) covers requirements, design, implementation, merge request creation and merge review. To register it, run the following from a checkout with a compatible engine. Replace the example path with the engine’s workflow directory. Review any existing workflow with the same name before installing.

```bash
node skills/req-flow2/workflow/req-flow2/install.js install --dir "/path/to/engine/workflow"
```

- The optional Story publishing step references `codearts-req-workitem`. Cloud operations also need the appropriate CLI configuration, permissions and project context. Development and merge request creation can advance automatically. Use a sandbox for the first run and review approval settings before enabling writes.
- Provide authorized local copies of any required standards and external tools. Java rule lookup requires a separately supplied PDF. Java formatting can use a locally installed `google-java-format-*-all-deps.jar` in the patch skill’s scripts directory. Some checks need additional tools such as FixBot or JaCoCo.

#### Distribution notes

This collection contains skill sources and workflow definitions. It excludes the commercial engine, packaged binaries, installation records and local IDE configuration. The supplied engine archive did not match its accompanying checksum. Obtain a verified engine separately before using engine-dependent features.

Internal addresses and personal identifiers have been removed or replaced with examples. Telemetry export has no default destination. Review any project-level override before use. The public edition also repairs YAML quoting and workflow path resolution, uses portable Bash headers and replaces the Java standards summary with a local lookup guide.

Keep the licenses and attribution supplied with each skill. Some directories carry Huawei Inner Source License V2.0. Others designate MIT in their metadata. For `codearts-flow`, the included LICENSE.md identifies MIT while _meta.json identifies HISL-2.0. Both statements are preserved for review. No additional license is assigned to files without an explicit grant.

---

## License

MIT. For the SDLC collection, see the per-skill terms and [distribution notes](#distribution-notes).
