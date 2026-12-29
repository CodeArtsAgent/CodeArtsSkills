# Acceptance Criteria: {{ Feature Name }}


**Feature Purpose**: {{ Feature purpose description }}

---

## Research Summary

**Preconditions:** [key preconditions that apply to all tasks]
**Permission Boundaries:** [who can/cannot interact with this feature]
**Key Limits/Formats:** [numeric ranges, format constraints, etc.]
**Side Effects:** [notifications, events, state changes in other systems]

---

## User Task: {{ User Task Name }}


### Rule: {{ Rule Summary }}


```gherkin
Scenario: {{ Scenario Name }}
  Given {{ context }}
  When {{ action }}
  Then {{ expected outcome }}
```

### Rule: {{ Rule Summary 2 }}

```gherkin
Scenario: {{ Scenario Name 2 }}
  Given {{ context }}
  When {{ action }}
  Then {{ expected outcome }}
```

### Rule: {{ Permission Rule }}

```gherkin
Scenario: Unauthorized role attempts
  Given [unauthorized role is in state X]
  When they attempt to [perform a certain action]
  Then the system rejects the action
  And [shows an appropriate error/feedback message]
```

---

## User Task: {{ User Task Name 2 }}

### Rule: {{ Rule Summary }}

```gherkin
Scenario: {{ Scenario Name }}
  Given {{ context }}
  When {{ action }}
  Then {{ expected outcome }}
```
