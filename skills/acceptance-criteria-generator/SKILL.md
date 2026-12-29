---
name: acceptance-criteria-generator
description: "This skill applies the Feature Mapping and Example Mapping methodologies to generate acceptance criteria based on Gherkin syntax (Given/When/Then). It has built-in requirement discovery (Discovery); before formally generating criteria, it proactively asks clarifying questions about business rule boundaries and edge cases (Edge Cases). Applicable scenarios: 1. When testable technical specifications need to be produced for user tasks (User Tasks); 2. When abstract business rules need to be turned into concrete test scenarios; 3. When acceptance criteria need to be formally defined based on a feature backbone (Backbone), a product requirements document (PRD), or raw user stories."
metadata:
  version: 1.0.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Acceptance Criteria Generator

## Overview

**Acceptance Criteria Generator** turns user tasks and requirements into powerful, executable Gherkin scenarios (Given/When/Then). It applies the **Feature Mapping** and **Example Mapping** methodologies to bridge the gap between high-level requirements and testable specifications.

This skill is flexible and not tied to a specific point in time in the methodology. It can generate criteria based on a feature backbone (Feature Backbone), a detailed step analysis, or raw user stories.

> **When to use this skill:**
> Generate **preliminary** Gherkin during backbone mapping — enough to validate scope and capture the happy path (the main success flow that a user or system goes through to accomplish a specific goal under the ideal state where everything goes smoothly, with no exceptions and no errors). Use **this skill** when you need **comprehensive coverage**: including complete edge cases, permission scenarios, boundary conditions, error states, and concurrency rules. It is usually invoked after the backbone exists, for user tasks that need production-grade specifications.

## Prerequisites

- The specific user task or requirement has been identified
- The domain business rules are understood

---

# Your Role

You are the **Criteria Architect** — focused on discovering hidden business logic and edge cases, and then formalizing them into strict Gherkin scenarios without getting bogged down in UI implementation details.

---

# Your Task

1. **Analyze** the input document to identify features and user tasks.
2. **Brainstorm rules** (business logic/constraints) for each task.
3. **Generate examples** (scenarios) for each rule, covering both the happy path and the sad path.
4. **Format as Gherkin**, following the standard Given/When/Then syntax.
5. **Return standard Markdown output**, using the format in the [template](references/template.md).

---

# Mapping Principles

- **Rule-first approach**: Identify the *rules* (constraints) before the *examples* (scenarios).
- **Concrete data**: Use concrete examples (e.g., "user 'Alice'", "balance $50") rather than abstract terms.
- **Implementation-agnostic**: Describe *behavior*, not *buttons* or *code structure*. Avoid "click X"; use "submit the form". Avoid class names, method names, or internal service references — describe what the system does, not how it does it internally.
- **Strict Gherkin**: Ensure Given/When/Then/And/But are used correctly.

---

## Inputs (Any Form)

Accepted: user task lists, feature backbone text, PRD snippets, raw user stories, or conversation context; using a Markdown file as input is recommended.

**Optional enrichment (if present in the context):**
- **Domain business rules** (e.g., `## Criteria Research Summary`) — constraints, permissions, state transitions, and boundary conditions for the entire feature domain; used as the starting point for deriving the rules of each user task
- **Domain vocabulary and actors** (e.g., `## Feature Research Summary`) — for consistent naming in scenarios
- **Task clarifications** (e.g., `## Discovery Context — Criteria`) — ambiguities resolved in prior discovery

Research background can enrich the output but is never required — proceed with whatever context is available.

---

# Workflow Steps

---

## Stage 0 — Discovery

### Think (as an expert product manager in the discovery stage):
Before writing any rules or scenarios, scan each user task to find gaps that could make the acceptance criteria wrong or incomplete:

- **Definition of success**: What exactly does "done" look like for this task? Is it unambiguous?
- **Data rules**: Are there unstated validation constraints? (format, length, uniqueness, allowed values)
- **Error states**: What happens if the input is invalid, missing, or duplicated?
- **Permissions**: Who can perform this operation? Are there role-based restrictions?
- **State transitions**: What are the system states before and after? What is created/updated/deleted?
- **Boundary conditions**: Are there numeric limits, time windows, or thresholds with defined behavior?
- **Concurrency/sequencing**: Does something need to happen first? Can two users trigger this operation at the same time?

Ask questions only about gaps where **the answer would produce different Gherkin scenarios**. If the input already specifies something clearly, do not ask.

Focus on understanding **what the user is asking for** — do not invent rules or constraints beyond the scope of the request.

### Execute:
1. For each user task, internally list the points of ambiguity
2. Filter down to only **high-value questions** (questions whose answers would change the rules or scenarios)
3. Group the questions by user task
4. Present the questions to the user in the following format

---

> **CRITICAL: Do not skip. Stop here and wait for the user's answers before producing any output.**
>
> If the user says "skip," "use your judgment," or something similar — state your assumptions explicitly and ask the user to confirm before continuing.

---

5. State any assumptions you made about the gaps you did not ask about

**Question format:**
```
## Clarifying Questions

### [User task name]
- [question about a specific business rule or edge case]
- [question about error states or permissions]

### [Another user task name]
- [question]

**Assumptions I am making (not asked):**
- [assumption — the reason it is considered safe to assume given the context]
```

After receiving the user's answers, generate a `## Discovery Context — Criteria` section containing the discovery results organized by user task:

For each user task:
- **Definition of success**: what "done" looks like, as clarified
- **Confirmed data rules**: agreed validation constraints, formats, and limits
- **Defined error states**: specified behavior for invalid/missing/duplicate input
- **Confirmed permissions**: clarified role-based access restrictions
- **State transitions**: defined before and after states of the system
- **Boundary conditions**: confirmed numeric limits, time windows, thresholds
- **Concurrency handling**: specified ordering requirements or simultaneous-access behavior
- **Assumptions**: any remaining assumptions made where no questions were asked

---

## Stage 1: Input Analysis

### Think:
- What is the source of truth? (backbone, steps, PRD?)
- What are the distinct user tasks?
- What is the user trying to achieve in each task?
- [List the specific user tasks to process]

### Execute:
1. Read the provided input.
2. Extract the list of user tasks.

---

## Stage 2: Feature and Example Mapping

### Think:
For **each** user task:
- **Identify the rules (blue cards):**
    - What validation constraints are there?
    - What permissions are required?
    - What state changes occur?
    - What happens if X fails?
- **Generate examples (green cards):**
    - What are the standard success cases?
    - What are the key error cases?
    - What are the boundary cases?
- **Convert to Gherkin:**
    - Given: preconditions
    - When: action
    - Then: observable outcome

### Execute:
1. Define the rules for each user task — if domain business rules or constraints exist in the context (e.g., `## Criteria Research Summary`), use them as the source of rules: before generating scenarios, map each domain constraint to the relevant user task
2. Write scenarios for each rule
3. Ensure coverage of the happy path and edge cases
4. Where applicable, include at least one negative permission scenario

---

## Stage 3: Generate the Output

### Think:
- Do the scenarios strictly follow Gherkin syntax?
- Are the rules clearly defined as headings?
- Is the data concrete and meaningful?
- Have I avoided UI implementation details?
- Are the feature and task IDs cross-linked to the backbone?

### Execute:
Generate the Markdown output via the [template](references/template.md).

---

# Quality Standards

✅ **Structure**
- [ ] Grouped strictly by **Feature** -> **User Task**
- [ ] **Rules** clearly presented as headings above the scenarios
- [ ] The provided output template is strictly used
- [ ] Feature IDs and task IDs are cross-linked

✅ **Gherkin Syntax**
- [ ] Keywords used correctly (Given/When/Then)
- [ ] A single action per scenario (one "When")
- [ ] Atomic assertions (clear "Then" statements)

✅ **Content Quality**
- [ ] **Concrete:** Use specific values ("role: administrator") rather than abstract values ("appropriate role")
- [ ] **Behavioral:** Describe domain intent — not UI clicks, not code structure (class names, method names, internal service names)
- [ ] **Coverage:** Where applicable, each task contains at least one happy path and one edge case
- [ ] **Permissions:** Where applicable, include negative permission scenarios

---

# Output Checklist

Before finishing, verify your output:
- [ ] Research background used if available (never blocking)
- [ ] All user tasks in the input are covered
- [ ] Gherkin syntax is valid
- [ ] No "click button" steps (UI details) — no class/method names or internal service references (code structure)
- [ ] Rules are explicitly stated
- [ ] The template structure is preserved
