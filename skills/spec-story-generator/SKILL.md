---
name: spec-story-generator
description: "Creates clear, concise user stories that combine the user story format with the acceptance criteria style, to turn user requirements into actionable development work, focus on outcomes, ensure consensus between product and engineering teams, and provide testable solutions. Usage scenarios (when to trigger): 1. Turning user requirements into development work, 2. Backlog grooming and sprint planning, 3. Communicating value to engineering and design teams, 4. Ensuring testable acceptance criteria exist before development."
metadata:
  version: 1.0.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->


## Purpose
1. Focus on describing users and value rather than just features, helping the development team understand the intent behind the requirement and work with the customer/business to design better solutions.
2. Describe it in business language so the customer/business side can understand it and better prioritize based on value.

This is not a functional specification — it is a starting point for a conversation that clarifies *who* benefits, *what* they are trying to do, *why* it matters, and *how* to confirm it works.

## Key Concepts

### Format Description

**Use case format:**
- **As** [user role/persona]
- **I want** [the action taken to achieve the outcome]
- **So that** [the desired outcome]

**Acceptance criteria format:**
- **Scenario:** [a brief description of the scenario]
- **Given:** [initial context or preconditions]
- **And given:** [additional preconditions]
- **When:** [the event that triggers the action]
- **Then:** [the expected outcome]

**Acceptance criteria notes:**
Acceptance criteria are the final achieved effect from the user's perspective and are not the same as business rules
Acceptance criteria serve as the basis for BA acceptance and can also support testers in decomposing test cases
Acceptance criteria must be designed as scenarios and depend on the complexity of the US; a one-line acceptance for a complex US is forbidden



### Why This Structure Works
- **User-centered:** Forces attention on who benefits and why
- **Outcome-focused:** "So that" emphasizes the delivered value, not just the action itself
- **Testable:** Gherkin acceptance criteria are specific and verifiable
- **Encourages dialogue:** The story is the start of a discussion, not the final spec
- **Ubiquitous language:** Product, engineering, and testing teams can all understand this format

### Anti-Patterns (What This Is Not)
- **Not a task:** "As a developer, I want to refactor the database" (this is a technical task, not user value)
- **Not a feature list:** "I want dashboards, reports, and analytics" (too big — needs to be split)
- **Not a vague statement:** "I want a better experience" (unmeasurable, no clear outcome)
- **Not a contract:** A story is a placeholder for a conversation, not a locked-in spec

### When Not to Use
- Pure technical debt or refactoring (use an engineering task instead)
- When the story is too large
- When the user problem is not yet understood (write a problem statement first)

---

## Workflow Steps

### Step 1: Gather Context
Before writing the story, make sure you have:
- **User persona:** Who is this for?
- **Problem understanding:** What need does this solve?
- **Expected outcome:** What does success look like?
- **Constraints:** Technical, time, or scope limits
**If context is missing:** Conduct exploratory interviews or problem validation work first.
**Input method:** Context information is provided via a MarkDown file, ensuring the file contains both the requirement background and the requirement value.


---

### Step 2: Write the Use Case

Use `references/template.md` for the complete fill-in-the-blank structure.

Fill in the template:

```markdown
### User Story [ID]:

- **Summary:** [a short, memorable title focused on the value to the user]

#### Use Case:
- **As** [the specific user name if there is one, otherwise the persona, otherwise the role]
- **I want** [the action the user takes to achieve the outcome]
- **So that** [the desired outcome]
```

**Quality checks:**
- **Specificity of "As":** Is this a specific persona (e.g., "trial user") or a generic one ("user")?
- **Clarity of "I want":** Is this an action the user takes, or a feature you are building?
- **Outcome of "So that":** Does this explain the user's motivation? Or does it merely restate the action?

**Common mistakes:**
- ❌ "As a user, I want a login button so that I can log in" (restates the action)
- ✅ "As a trial user, I want to sign in with Google so that I can access the app without creating a new password"

---

### Step 3: Write the Acceptance Criteria

Fill in the template:

```markdown
#### Acceptance Criteria:

- **Scenario:** [a brief, human-readable description of the value]
- **Given:** [initial context or preconditions]
- **And given:** [additional context or preconditions]
- **And given:** [other context added as needed]
- **And given:** [UI-oriented context that ensures "When" can happen]
- **And given:** [outcome-oriented context that ensures "Then" is delivered]
- **When:** [the event that triggers the action — aligned with "I want"]
- **Then:** [the expected outcome — aligned with "So that"]
```

**Quality checks:**
- **Multiple "Given"s are fine:** Preconditions can stack (e.g., "Given I am logged in" + "Given I have items in my cart")
- **Only one "When":** If you need multiple "When" statements, you probably have multiple stories — split them
- **Only one "Then":** If you need multiple "Then" statements, you probably have multiple stories — split them
- **Consistency:** Does "When" match "I want"? Does "Then" match "So that"?

**Red flags:**
- **Multiple "When"/"Then":** A sign of scope creep — split the story
- **Vague "Then":** "Then I see a performance improvement" (unmeasurable — make it specific)

---

### Step 4: Add a Summary

Write a short, memorable summary that captures the value of the story:

```markdown
- **Summary:** [a short, human-readable title]
```

**Examples:**
- ✅ "Enable Google sign-in for trial users to reduce signup friction"
- ✅ "Bulk delete projects to save time for power users"
- ❌ "Add delete button" (feature-centered, not value-centered)

---

### Step 5: Validate and Refine

- **Read it aloud to the team:** Does everyone understand who, what, and why?
- **Test the acceptance criteria:** Can QA write test cases from them?
- **Check whether to split:** If the story feels too big, split it into smaller points
- **Ensure testability:** Can you prove that "Then" happened?

---

## Examples

See `references/sample.md` for complete examples (including good, bad, and split-required examples).

Mini example excerpt:

```markdown
### User Story 042:

- **Summary:** Enable Google sign-in for trial users to reduce signup friction

#### Use Case:
- **As** a trial user visiting the app for the first time
- **I want** to sign in with my Google account
- **So that** I can access the app without creating and remembering a new password

#### Acceptance Criteria:
- **Scenario:** A first-time trial user signs in via Google OAuth
- **Given:** I am on the sign-in page
- **And given:** I have a sign-in account
- **When:** I click the "Sign in with Google" button and authorize the app
- **Then:** I am signed in to the app and redirected to the onboarding flow
```

---

## Common Pitfalls

### Pitfall 1: A technical task disguised as a user story
**Symptom:** "As a developer, I want to refactor the API so that the code is cleaner"

**Consequence:** This is an engineering task, not a user story. No user value is delivered.

**Fix:** If there is no user outcome, it is not a user story — use an engineering task or technical debt ticket instead.

---

### Pitfall 2: "As a user" (too generic)
**Symptom:** Every story starts with "As a user"

**Consequence:** Lack of persona clarity. Different users have different needs.

**Fix:** Use specific personas: "As a trial user," "As a paid subscriber," "As an administrator," etc.

---

### Pitfall 3: "So that" restates "I want"
**Symptom:** "I want to click the save button so that I can save my work"

**Consequence:** Gives no insight into *why* the user cares. It merely restates the action.

**Fix:** Dig into the motivation: "so that I don't lose my progress if the page crashes" (the real outcome).

---

### Pitfall 4: Multiple "When"/"Then" statements
**Symptom:** The acceptance criteria contain 5 "When" statements and 5 "Then" statements

**Consequence:** The story is too big. It may be several features bundled together.

**Fix:** Split the story; each "When"/"Then" pair should be its own story (or at least assess whether splitting is needed).

---

### Pitfall 5: Untestable acceptance criteria
**Symptom:** "Then the user has a better experience" or "Then it is faster"

**Consequence:** QA cannot verify success. The definition of "done" is vague.

**Fix:** Make it measurable: "Then the page load time is under 2 seconds" or "Then the user sees a success confirmation message".

---
