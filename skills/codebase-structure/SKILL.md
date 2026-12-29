---
name: codebase-structure
description: "Only the bug-fix sub-agent can use this skill to analyze a project and generate or improve the codebase-structure.md required by the bug-fix workflow. Use this skill when a structured project overview is needed, including tech stack, directory structure, build/test commands, and key modules. Supports Java, TypeScript, JavaScript, Python, C, and C++. Do NOT use for general code documentation or README generation."
---

# Codebase Structure Document Generation

## Overview

Generates a `codebase-structure.md` (and optional sub-documents) that captures a project's tech stack, directory hierarchy, and verified dev commands. Supports Java, TypeScript, JavaScript, Python, C, and C++. The output is always documentation — never source code.

## Quick Reference

| Situation | Action |
|-----------|--------|
| Single module, primary source tree ≤ 40 lines when expanded | One file: `codebase-structure.md` |
| Single module, primary source tree > 40 lines when expanded | Main doc + `codebase-docs/[project]-src-structure.md` |
| Multi-module (≥ 3 modules) OR any module > 40 lines | Main doc + one sub-doc per oversized module |
| Existing `codebase-structure.md` found at `$ARGUMENTS` path | Improve in place, preserve existing accurate content |

---

## Step 0 — Detect Project Language

- **YOU MUST complete this step before any other step. YOU MUST NOT assume a language without checking the filesystem for the decisive files listed below.**

Before anything else, identify the project's primary language by checking for the presence of these files, in priority order. A project may have secondary languages (e.g., a Java backend with JS frontend); document both but designate one as primary.

| Language | Decisive Files |
|----------|---------------|
| **Java** | `pom.xml`, `build.gradle`, `build.gradle.kts` |
| **TypeScript** | `tsconfig.json` + `package.json` |
| **JavaScript** | `package.json` (no `tsconfig.json`), `.js` entry points |
| **Python** | `pyproject.toml`, `setup.py`, `setup.cfg`, `poetry.lock`, `Pipfile` |
| **C++** | `CMakeLists.txt` with `CXX`/`cpp`, `*.cpp`/`*.cc` files in `src/` |
| **C** | `CMakeLists.txt` with C only, `Makefile`, `*.c` files in `src/`, no `*.cpp` |

If multiple indicators exist (e.g., `package.json` + `tsconfig.json`), treat it as TypeScript. If a `Makefile` exists alongside a `CMakeLists.txt`, prefer CMake as the authoritative build system.

---

## Step 1 — Gather Project Facts

- **YOU MUST collect every fact listed below directly from project files before writing any output. YOU MUST NOT infer or fabricate version numbers, dependencies, or commands — mark any fact not found in project files as "unknown".**

Collect these facts per language **before writing anything**. Never infer — if a fact cannot be found in project files, mark it as unknown.

### Java

```
pom.xml / build.gradle        → exact Java version, framework/dependency versions
README.md / README.adoc       → build/test/run commands (highest priority)
Makefile / Taskfile           → secondary command source
.github/workflows/            → fallback command source
src/main/java/**              → full package tree (folders only, no .java files)
src/main/resources/           → resource types (do NOT expand sub-dirs)
src/test/java/                → test coverage scope
```

### TypeScript / JavaScript

```
package.json (root + all sub-packages)
                              → exact Node version (engines field), all dependencies,
                                 scripts block (primary command source for each package)
tsconfig.json                 → TS version, target/module/strict settings (TS only)
.nvmrc / .node-version        → Node version override
vite.config.* / webpack.config.* / next.config.* / nuxt.config.*
                              → bundler / framework version
jest.config.* / vitest.config.* → test framework
src/ or app/ or lib/          → full directory tree (folders only, no .ts/.js files)
tests/ or __tests__ or spec/  → test coverage scope
```

> **README multi-path scanning (TypeScript / JavaScript specific)**
>
> README files of TypeScript/JavaScript projects may be scattered across multiple directories. **YOU MUST** check them one by one in the following order and aggregate the dev commands from all the READMEs found; you must not read only the root README:
>
> 1. Project root directory: `README.md` / `README.adoc` / `README.rst`
> 2. Sub-package / workspace root directories (such as `packages/*/README.md`, `apps/*/README.md`, `libs/*/README.md`)
> 3. Documentation directories: `docs/README.md`, `docs/development.md`, `docs/getting-started.md` (and any Markdown files in the same level containing the keywords "build", "dev", "start", "run", "deploy")
> 4. `CONTRIBUTING.md` under `.github/`
>
> When reading each README, focus on extracting lines or code blocks containing the following keywords: `install`, `build`, `dev`, `start`, `test`, `lint`, `run`, `deploy`, `compile`, `generate`. If multiple READMEs provide the same kind of command (e.g., all have build), use the README **closest to the corresponding source directory** as authoritative, and note the source path in a comment.

> **JSON file command extraction (TypeScript / JavaScript specific)**
>
> Executable commands and build configuration of TypeScript/JavaScript projects are often distributed across various JSON files. **YOU MUST** check all of the following JSON files and extract their script and command definitions; **do not miss any of them**:
>
> | File | Extraction Target |
> |------|---------|
> | `package.json` (root) | All key-value pairs under the `scripts` field; `engines.node` / `engines.npm` |
> | `packages/*/package.json` (each workspace sub-package) | The independent `scripts` field of each sub-package; note the differences from the root `scripts` |
> | `apps/*/package.json` / `libs/*/package.json` | Same as above |
> | `nx.json` | Target commands defined in `targetDefaults`, `namedInputs`, and `tasksRunnerOptions` |
> | `turbo.json` | `dependsOn`, `outputs`, and `command` of each task under the `pipeline` (or `tasks`) field |
> | `lerna.json` | Script references in `command.run.npmClient` and `command.bootstrap` |
> | `angular.json` / `project.json` (Nx Angular) | `projects.[name].architect.[target].options.scripts` and the `builder` field |
> | `.vscode/tasks.json` | `tasks[].command` / `tasks[].script` |
>
> Extraction rules:
> - You **MUST** record the complete invocation of each command (e.g., `npm run build:prod`, `npx nx build my-app`, `npx turbo run test`)
> - You **MUST** note the source file and field path in a comment (e.g., `Source: turbo.json > pipeline.build`)
> - If multiple JSON files define a task with the same name (e.g., `build`), take the final command by the following priority: `turbo.json` / `nx.json` orchestration layer > each sub-package `package.json` > root `package.json`
> - When a `scripts` entry references other scripts (e.g., `"build": "npm run clean && npm run compile"`), you **MUST** trace and expand all reference chains until you obtain the actual executable command

### Python

```
pyproject.toml                → Python version (requires-python), all dependencies,
                                 build backend (setuptools / poetry / hatchling / flit)
setup.py / setup.cfg          → legacy metadata, version, packages
poetry.lock / Pipfile.lock    → locked dependency versions
requirements*.txt             → runtime / dev / test dependencies
tox.ini / pytest.ini / .flake8 → test and lint configuration
src/[package]/ or [package]/  → full package tree (folders only, no .py files)
tests/ or test/               → test coverage scope
```

### C / C++

```
CMakeLists.txt (root)         → cmake_minimum_required, project() name, language,
                                 CMAKE_CXX_STANDARD / CMAKE_C_STANDARD,
                                 find_package() calls (external libs)
Makefile                      → targets and compiler flags (if no CMake)
meson.build                   → project name, language, dependency() calls
conanfile.txt / conanfile.py  → third-party library versions
vcpkg.json                    → manifest-mode dependency versions
README.md / INSTALL           → build/test/run commands (highest priority)
.github/workflows/ etc.       → fallback command source
src/ or source/ or lib/       → full directory tree (folders only, no source files)
include/                      → public header layout (folders only)
tests/ or test/               → test framework and coverage scope
```

---

## Step 2 — Apply Directory Tree Rules

- **YOU MUST NOT include any source filenames (`.java`, `.ts`, `.py`, `.cpp`, `.h`, `.c`, etc.) anywhere in the directory tree.**
- **YOU MUST write a business-context comment on every folder node; a generic label alone (e.g., "controllers") is not acceptable.**
- **YOU MUST NOT expand `resources/`, `assets/`, `static/`, or `public/` sub-directories — write a one-line summary only.**

### Primary Source Path per Language

| Language | Primary Source Path | Header Path | Test Path |
|----------|--------------------|-----------|----|
| Java | `src/main/java/` | — | `src/test/java/` |
| TypeScript / JS | `src/` (or `app/`, `lib/`) | — | `tests/` or `src/__tests__/` |
| Python | `src/[package]/` or `[package]/` | — | `tests/` or `test/` |
| C++ | `src/` or `source/` | `include/` | `tests/` |
| C | `src/` or `source/` | `include/` | `tests/` |

### TypeScript / JavaScript specific — Actual hierarchy expansion rules

**YOU MUST** base the expansion on the project's **current actual** directory hierarchy, rather than applying a preset template. Specific rules:

1. **Go by the actual structure**: First use `find . -maxdepth 3 -type d -not -path '*/node_modules/*' -not -path '*/.git/*'` (or an equivalent method) to scan the real directory layout, and expand according to the **actually existing hierarchy**. You must **not** assume the standard monorepo layout (such as `packages/` / `apps/` / `libs/`) definitely exists, and you must **not** complete directories that do not actually exist based on a template
2. **git submodules / sub-repositories**: If the project brings in external repository content via `git submodule`, `git subtree`, or `.gitmodules`, and this content resides under the main project source path and assumes business responsibilities (rather than being a pure third-party dependency), you **MUST** expand it according to its actual hierarchy
3. **External repositories pulled in by workspaces**: If the monorepo links or pulls the content of other git repositories into the main project directory via `pnpm workspace` / `yarn workspaces` / `turbo` / `lerna`, and these directories carry business source code, you **MUST** expand them
4. **Criterion for "whether to expand"**: The criterion is whether the directory **contains business code maintained or integrated by the project itself** — not the origin of the directory (own / git-pulled / third-party). As long as it assumes business responsibilities, it must be expanded
5. **Mandatory no-expand**: The following directories are **forbidden** to expand; give only a one-line summary:
   - `node_modules/`, `.git/`, `.pnpm-store/`
   - Build artifacts: `dist/` / `build/` / `out/` / `.next/` / `.nuxt/` / `.turbo/` / `.svelte-kit/`
   - Cache and coverage: `coverage/` / `.cache/` / `.parcel-cache/` / `.vite/`
6. **Multi-level workspace nesting**: If a monorepo sub-package in turn contains workspaces (e.g., `packages/foo/packages/bar`), you **MUST** expand layer by layer down to the actual leaf nodes, and must not truncate at an intermediate level

### ✅ Correct — folders only, with business-context comments

```
├── controller/        # RESTful endpoints for user auth, order management, and product search
├── service/           # Business logic for the above domains
│   └── impl/         # Concrete implementations of service interfaces
```

```
├── components/        # Reusable UI widgets: Button, Modal, DataTable, FormField
├── pages/             # Route-level views: Dashboard, UserProfile, Settings
│   └── auth/         # Login, Register, and password-reset flows
```

```
├── src/
│   ├── handlers/      # Request validation: user, order, and inventory endpoints
│   ├── models/        # Include: User, Order, Product header declarations
│   └── utils/         # String processing, date formatting, error helpers
├── include/           # Public API headers exposed to downstream consumers
```

### ❌ Wrong — listing source files

```
├── controller/
│   ├── UserController.java     ← NEVER
│   ├── user_controller.py      ← NEVER
│   └── userController.ts       ← NEVER
```

**Rules:**
- Primary source path → expand every directory level, folders only, each with a detailed business-context comment
- `resources/`, `assets/`, `static/`, `public/` → single line, one-sentence summary, do NOT expand sub-dirs
- `include/` (C/C++) → expand folder levels, describe what the headers expose, no filenames
- Comments must describe **business content** ("user auth, role assignment, permission checks"), not generic labels ("controllers")

---

## Step 3 — Decide Split Strategy

- **YOU MUST count the expanded primary source tree lines before writing any output. YOU MUST split when the count exceeds 40 lines, and YOU MUST NOT split when it is 40 lines or fewer.**

Evaluate the expanded **primary source path** tree line count **before writing**:

```
≤ 40 lines  →  no split, include inline in main doc
> 40 lines  →  split: main doc shows summary + pointer, full tree goes to sub-doc
```

**Multi-module / multi-package project** (≥ 3 top-level modules or any module > 40 lines):
- Each oversized module → `codebase-docs/[module-name]-structure.md`
- Main doc shows one-liner + `# 📄 See details: codebase-docs/[module-name]-structure.md`

**Single-module with oversized source tree:**

```
├── src/           # Core business code spanning N domains (user/order/payment…)
│   # 📄 See the complete directory structure: codebase-docs/[project]-src-structure.md
```

> ⚠️ Do NOT split modules/packages whose expanded tree is ≤ 40 lines.

---

## Step 4 — Extract Dev Commands

- **YOU MUST follow the priority order below and stop at the first level that yields results. YOU MUST annotate every command with its source file and section. YOU MUST NOT write any command absent from project files — use the "not provided" placeholder instead.**
- **YOU MUST NEVER write the following commands unless they appear verbatim in the project's own documentation: `mvn clean install`, `java -jar target/app.jar`, `npm start`, `node index.js`, `python main.py`, `python -m [package]`, `./configure && make`, `make all`.**

Priority order — stop at the first level that yields results:

| Priority | Java | TypeScript / JS | Python | C / C++ |
|----------|------|----------------|--------|---------|
| 1 (highest) | `README.md` / `README.adoc` | READMEs in all directories (see scanning rules below) | `README.md` | `README.md` / `INSTALL` |
| 2 | `Makefile` / `Taskfile` | The `scripts` field of all `package.json` (root + each sub-package) | `Makefile` / `Taskfile` / `tox.ini` | `Makefile` / `CMakeLists.txt` comments |
| 3 | `pom.xml` / `build.gradle` plugin goals | Orchestration JSON such as `turbo.json` / `nx.json` / `lerna.json` / `angular.json` | `pyproject.toml` `[tool.taskipy]` / `[tool.poe]` | CI files |
| 4 | CI files | `vite/webpack/next` config files | CI files | — |
| 5 (lowest) | — | CI files | — | — |

### TypeScript / JavaScript — Command extraction details

**YOU MUST** complete all of the following actions before determining commands, and must not skip any:

#### A. README multi-path scanning

1. List the paths of all `README.md` / `README.adoc` files in the project (`find . -iname "readme*" -not -path "*/node_modules/*"`)
2. Sort by "closest to farthest from the source directory": sub-package README > root README > docs/ README
3. Extract code blocks or lines containing the keywords `install`, `build`, `dev`, `start`, `test`, `lint`, `run`, `deploy`, `compile`, `generate` from each README
4. When the same kind of command has multiple sources, use the README **closest to the corresponding source code** as authoritative
5. Each command comment must note the complete source path, for example: `Source: packages/web/README.md > Development`

#### B. JSON file command extraction

Read the following files one by one in order, and extract all executable command definitions:

| Check Order | File | Extraction Fields |
|---------|------|---------|
| 1 | Root `package.json` | `scripts.*`, `engines.node` |
| 2 | `packages/*/package.json` | `scripts.*` (each workspace sub-package) |
| 3 | `apps/*/package.json`, `libs/*/package.json` | `scripts.*` |
| 4 | `turbo.json` | `command`, `dependsOn` of `pipeline.*` (or `tasks.*`) |
| 5 | `nx.json` | `targetDefaults.*`, `tasksRunnerOptions` |
| 6 | `lerna.json` | `command.run`, `command.bootstrap` |
| 7 | `angular.json` / `project.json` | `projects.*.architect.*.options` |
| 8 | `.vscode/tasks.json` | `tasks[].command` / `tasks[].script` |

Extraction rules:
- Record the **complete invocation** of each command (`npm run build`, `npx nx build my-app`, `npx turbo run test --filter=...`)
- Trace the reference chains in `scripts` (e.g., `"build": "npm run clean && npm run compile"`) and expand them to the actual executable command
- Priority for same-name tasks: orchestration layer (`turbo.json` / `nx.json`) > sub-package `package.json` > root `package.json`
- Comment examples: `Source: turbo.json > pipeline.build`, `Source: packages/api/package.json > scripts.test`

#### C. Command cross-verification (confirming the correctness of build and test commands)

When steps A and B find **different writings of the same kind of command** across **multiple sources** such as READMEs, the root `package.json`, sub-package `package.json`, `turbo.json` / `nx.json`, and CI configuration, **YOU MUST** perform the following cross-verification flow, and must not directly adopt a single source:

**1. Build command verification**

- List all candidate build commands and their sources (typically: root `package.json scripts.build`, sub-package `package.json scripts.build`, `turbo.json pipeline.build`, `nx.json targetDefaults.build`, the build instructions in READMEs at all levels, the build job in CI)
- Check whether an orchestration layer exists (`turbo.json` / `nx.json` / `lerna.json`): if there is a build pipeline, **the orchestration-layer command is usually the real entry point**
- Check whether the root `scripts.build` actually invokes the orchestration tool (e.g., `"build": "turbo run build"`, `"build": "nx run-many -t build"`) — if so, **record the orchestration command as the authoritative command**
- Treat the CI configuration (`.github/workflows/*.yml`, `.gitlab-ci.yml`, `circleci/config.yml`, etc.) as the **final authoritative source of verification**: the command actually executed in CI is the runnable ground truth
- If the README / `package.json` is inconsistent with CI, **take CI as authoritative**, and note in the comment: `Cross-verified against .github/workflows/[file].yml > [job]`

**2. Test command verification**

- List all candidate test commands and their sources
- Check the test orchestration: `turbo.json pipeline.test`, the test target in `nx.json`
- Read the test configuration files to confirm the test framework and run mode actually used: `jest.config.*`, `vitest.config.*`, `playwright.config.*`, `cypress.config.*`, `mocharc.*`
- Check the test steps actually executed in CI as authoritative verification
- If there are **multiple test levels** (such as unit tests / integration tests / E2E), you **MUST** list the command and its source for each level separately, and must not list only one
- When the README is inconsistent with CI, **take CI as authoritative**

**3. Conflict resolution and annotation**

- After verification, you must append a verification marker to the final command comment
- Example:
  ```bash
  # Build (Source: turbo.json > pipeline.build; cross-verified against .github/workflows/ci.yml > build job)
  npx turbo run build

  # Unit tests (Source: packages/api/package.json > scripts.test; cross-verified against .github/workflows/ci.yml > test job)
  npm run test --workspace=packages/api

  # E2E tests (Source: playwright.config.ts + .github/workflows/e2e.yml)
  npx playwright test
  ```
- If multiple source commands are all independently runnable (e.g., in a monorepo you can do a full build or a single-package build), you **MUST** list them all and note their respective applicable scenarios

**4. Unverifiable scenarios**

- If the project **has no CI configuration** and the README and JSON commands conflict, you **MUST** explicitly note this in the comment:
  ```bash
  # Source conflict unverified: [source X] gives [command A], [source Y] gives [command B]
  # Recommended to try [recommended option] first, alternative [alternative option]
  ```
- You must **not** hide conflicts or silently choose one based on subjective judgment

**Mandatory annotation** — every command must cite its source:

```bash
# Install dependencies (Source: README.md > Quick Start)
npm install

# Build (Source: packages/web/README.md > Build > Production; cross-verified against .github/workflows/ci.yml)
npm run build:prod

# Dev server (Source: root package.json > scripts.dev)
npm run dev

# Test (Source: turbo.json > pipeline.test; cross-verified against CI)
npx turbo run test --filter=...

# Build (Source: README.md > Building)
cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build

# Test (Source: pyproject.toml > [tool.pytest.ini_options])
pytest tests/ -v
```

**If a command type is not found anywhere:**

```bash
# Not provided in the documentation; please refer to [relevant config file] to confirm
```

**Never write** undocumented default commands, including:
- `mvn clean install`, `java -jar target/app.jar`
- `npm start`, `node index.js`
- `python main.py`, `python -m [package]`
- `./configure && make`, `make all`

---

## Output Template

- **YOU MUST strictly generate the output according to this template. YOU MUST fill every `[placeholder]` with values sourced from project files, delete all tech-stack rows that do not apply to this project, and add no sections or content outside the template structure.**

> Copy this template verbatim. Fill every `[placeholder]`. Delete language rows in the tech-stack that do not apply. Delete "Sub-document Index" if no split occurred.

````markdown
# [ProjectName] Codebase Documentation

> 📁 This document is the project overview. Modules with more complex directory structures have been split into independent sub-documents; see the descriptions in each section.

## 1. Tech Stack

<!-- Java project -->
- **Java [exact version]** (from pom.xml `java.version` / build.gradle `sourceCompatibility`)
- **Build tool**: Maven [version] / Gradle [version]
- **Core framework**: [Spring Boot / Quarkus / Micronaut / other] [exact version]
- **Database**: [DB name] + [MyBatis / JPA / Hibernate] [version]
- **Security**: [Spring Security / Shiro / other] [version] (if any)
- **Testing**: [JUnit 5 / TestNG] [version]

<!-- TypeScript / JavaScript project -->
- **Node.js [exact version]** (from package.json `engines` / `.nvmrc`)
- **Language**: TypeScript [exact version] (from package.json `devDependencies`) / JavaScript
- **Runtime / Framework**: [Next.js / Nuxt / Express / NestJS / Vite / other] [exact version]
- **Package manager**: [npm / yarn / pnpm] [version]
- **Monorepo tool**: [Turborepo / Nx / Lerna / none] (if any)
- **Testing**: [Jest / Vitest / Mocha] [version]
- **Lint / formatting**: [ESLint / Biome / Prettier] [version] (if any)

<!-- Python project -->
- **Python [exact version]** (from pyproject.toml `requires-python` / `.python-version`)
- **Package manager / build backend**: [pip + setuptools / Poetry / uv + hatchling / Flit] [version]
- **Core framework**: [FastAPI / Django / Flask / other] [exact version] (if any)
- **Database**: [DB name] + [SQLAlchemy / Django ORM / other] [version] (if any)
- **Testing**: [pytest / unittest] [version]
- **Lint / formatting**: [Ruff / Black / Flake8 / mypy] [version] (if any)

<!-- C / C++ project -->
- **Language standard**: [C11 / C17 / C++17 / C++20 / other] (from CMakeLists.txt `CMAKE_CXX_STANDARD` / `CMAKE_C_STANDARD`)
- **Build system**: [CMake [version] / Make / Meson [version]]
- **Compiler**: [GCC [version] / Clang [version] / MSVC [version]] (from CI or README)
- **Core dependencies**: [Boost / Qt / OpenCV / other] [version] (from find_package / vcpkg.json / conanfile)
- **Test framework**: [Google Test / Catch2 / CTest] [version] (if any)

## 2. Project Directory Structure

> 💡 Modules that have been split into sub-documents are marked in the directory tree as `📄 See details: [path]` and are not expanded here.
> 💡 TS/JS projects: must be expanded according to the **actual** directory hierarchy (including business source code directories pulled in via git submodule / workspace), and must not complete hierarchies that do not actually exist based on a template.

```
[root directory]/
├── [Non-split submodule — Java example]/
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/
│   │   │   │   └── com/xxx/
│   │   │   │       ├── controller/        # [business description]
│   │   │   │       ├── service/           # [business description]
│   │   │   │       │   └── impl/
│   │   │   │       ├── repository/        # [business description]
│   │   │   │       ├── entity/            # [business description]
│   │   │   │       ├── config/            # [business description]
│   │   │   │       └── util/              # [business description]
│   │   │   └── resources/                 # [one-sentence summary: configuration files, SQL migration scripts, static resources, etc.]
│   │   └── test/
│   │       └── java/
│   │           └── com/xxx/               # [test coverage scope: unit tests, integration tests, etc.]
│   └── pom.xml
├── [Non-split submodule — TypeScript/JS example]/
│   ├── src/
│   │   ├── components/                    # [business description]
│   │   ├── pages/                         # [business description]
│   │   ├── services/                      # [business description]
│   │   ├── hooks/                         # [business description] (if any)
│   │   └── utils/                         # [business description]
│   ├── tests/                             # [test coverage scope]
│   ├── public/                            # [static resource summary]
│   └── package.json
├── [Non-split submodule — Python example]/
│   ├── [package_name]/
│   │   ├── api/                           # [business description]
│   │   ├── models/                        # [business description]
│   │   ├── services/                      # [business description]
│   │   └── utils/                         # [business description]
│   ├── tests/                             # [test coverage scope]
│   └── pyproject.toml
├── [Non-split submodule — C/C++ example]/
│   ├── src/
│   │   ├── core/                          # [business description]
│   │   ├── network/                       # [business description]
│   │   └── utils/                         # [business description]
│   ├── include/
│   │   └── [project]/                     # [public API header description]
│   ├── tests/                             # [test coverage scope]
│   └── CMakeLists.txt
├── [Style when src is too long — single module]/
│   ├── src/                               # Core business code covering [X] top-level packages/modules (user/order/payment, etc.)
│   │   # 📄 See the complete directory structure: codebase-docs/[project name]-src-structure.md
│   └── [config file]
├── [Split submodule 1]/                   # [one-sentence responsibility summary]
│   # 📄 See details: codebase-docs/[module name]-structure.md
```

## 3. Development Commands (Core)

> ⚠️ All commands come from the project documentation, and the source is noted after each command.
> ⚠️ TS/JS projects: if the build / test commands come from multiple sources, they must go through the cross-verification in Step 4-C, and the verification marker must be noted in the comment.

### Build Commands
```bash
# [command] (Source: [file > section][; cross-verified against CI])
```

### Test Commands
```bash
# [command] (Source: [file > section][; cross-verified against CI])
# Or: not provided in the documentation; please refer to [file] to confirm
```

### Run / Start Commands
```bash
# [command] (Source: [file > section])
# Or: not provided in the documentation; please refer to [file] to confirm
```

## 4. Development Environment (Brief)

### Prerequisites

<!-- Java -->
- JDK [exact version]
- Maven [version] or Gradle [version]
- [Database, Redis, etc. if required]

<!-- TypeScript / JavaScript -->
- Node.js [exact version] (using nvm to manage versions is recommended)
- [npm / yarn / pnpm] [version]

<!-- Python -->
- Python [exact version]
- [pip / Poetry / uv] [version]
- [virtualenv / venv (implicit)]

<!-- C / C++ -->
- [GCC [version] / Clang [version] / MSVC [version]]
- CMake [version] or Make [version]
- [vcpkg / Conan [version]] (if there is dependency management)

### Configuration Notes (Optional)

[Key configuration files and their purposes, such as application.yml, .env.example, config.toml; omit this section if there are no special notes]

## 5. Sub-document Index

> The following sub-documents are automatically generated by this split. **Delete this section if there is no split.**

| Document | Corresponding Module/Business Domain | Responsibility Summary |
|------|----------------|----------|
| [module-structure.md](codebase-docs/[module]-structure.md) | [module] | [one-sentence summary] |
| [project-src-structure.md](codebase-docs/[project]-src-structure.md) | Full `src/` structure | [one-sentence summary] |
````

---

## Sub-document Template (when split is required)

- **YOU MUST use this template for every sub-document and include the "Owning Project" and "Related Main Document" back-links in every sub-document header.**

### TypeScript / JavaScript specific — Sub-document simplification rules

For **TS/JS projects** (including monorepo / workspace structures), sub-documents **retain only** the following two parts:

1. Module responsibility / source structure overview (2–4 sentences)
2. Complete directory structure (folders only, each node with a business-context comment)

**YOU MUST NOT** generate the following sections in TS/JS sub-documents:

- ❌ "Key Packages / Modules"
- ❌ "Key Directory Notes"
- ❌ Any form of "key code path" paragraph or table (i.e., a section that additionally highlights / emphasizes specific paths)

Rationale: The business context of TS/JS projects is already fully expressed through the directory tree comments, and additional key-path notes would cause redundancy. Java / Python / C / C++ sub-documents are still generated according to the complete template below.

### Module-level split (Java / Python / C / C++)

````markdown
# [ModuleName] Directory Structure Details

> Owning project: [MainProjectName]
> Document location: codebase-docs/[filename].md
> Related main document: codebase-structure.md

## Module Responsibility

[2–4 sentences: overall responsibility, exposed capabilities, dependencies on other modules]

## Directory Structure

```
[full expanded tree — folders only, detailed business-context comments]
```

## Key Packages / Modules

[2–4 most important directories, 1–3 sentences each explaining their concrete business role]
````

### Module-level split (TypeScript / JavaScript)

````markdown
# [ModuleName] Directory Structure Details

> Owning project: [MainProjectName]
> Document location: codebase-docs/[filename].md
> Related main document: codebase-structure.md

## Module Responsibility

[2–4 sentences: overall responsibility, exposed capabilities, dependencies on other modules]

## Directory Structure

```
[full expanded tree — folders only, detailed business-context comments;
 must be based on the actual project hierarchy, including business source code directories pulled in via git submodule / workspace]
```
````

### Single-module src split (Java / Python / C / C++)

````markdown
# [ProjectName] src Directory Structure Details

> Owning project: [ProjectName]
> Document location: codebase-docs/[project]-src-structure.md
> Related main document: codebase-structure.md

## Source Structure Overview

[2–4 sentences: business scope, top-level directory partitioning logic, overall architectural layering]

## Complete Directory Structure

```
[language-appropriate root]/
├── [full tree starting here — folders only, detailed comments]
```

## Key Directory Notes

[3–6 most important directories, 1–3 sentences each]
````

### Single-module src split (TypeScript / JavaScript)

````markdown
# [ProjectName] src Directory Structure Details

> Owning project: [ProjectName]
> Document location: codebase-docs/[project]-src-structure.md
> Related main document: codebase-structure.md

## Source Structure Overview

[2–4 sentences: business scope, top-level directory partitioning logic, overall architectural layering]

## Complete Directory Structure

```
[language-appropriate root]/
├── [full tree starting here — folders only, detailed comments;
   must be based on the actual project hierarchy, including business source code directories pulled in via git submodule / workspace]
```
````

---

## Output Order

When multiple files are produced, always output them in this order:
1. `codebase-structure.md` (main document)
2. Module sub-documents, in the order they appear in the main doc
3. `[project]-src-structure.md` (src split doc, if any) — always last

---

## Critical Rules (summary)

- **YOU MUST NOT include any source filenames** (`.java`, `.ts`, `.py`, `.cpp`, `.h`, `.c`) anywhere in any directory tree
- **YOU MUST fully expand the primary source tree** at every directory level, unless the split rule applies
- **YOU MUST NOT expand** `resources/`, `assets/`, `static/`, `public/` — one-line summary only
- **YOU MUST expand `include/` (C/C++) at folder level only** — no header filenames
- **YOU MUST write a business-context comment for every folder node** — generic labels alone are not acceptable
- **YOU MUST annotate every dev command with its source** — no undocumented defaults
- **YOU MUST apply the 40-line split threshold exactly** — do not split below, do not skip above
- **YOU MUST run language detection (Step 0) before any other step** — do not assume Java
- **YOU MUST delete all inapplicable tech-stack rows** — never leave unfilled placeholder rows
- **YOU MUST scan all README files across all directories for TS/JS projects** — do not read only the root README
- **YOU MUST check all JSON files (package.json, turbo.json, nx.json, etc.) for TS/JS command definitions** — do not rely on root package.json alone
- **YOU MUST cross-verify TS/JS build and test commands across all sources** (README / `package.json` / orchestration JSON / CI) when multiple writings exist, and prefer CI as the final ground truth
- **YOU MUST expand TS/JS directories according to actual project hierarchy**, including git-pulled / workspace-linked business directories — do not assume template structures
- **YOU MUST NOT generate "Key Packages/Modules" or "Key Directory Notes" sections in TS/JS sub-documents** — these sections are reserved for Java / Python / C / C++ sub-documents only
