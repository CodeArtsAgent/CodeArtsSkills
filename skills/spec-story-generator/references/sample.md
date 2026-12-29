# User Story Examples

## Example 1: A good user story

```markdown
### User Story 01:

- **Summary:** Enable Google sign-in for trial users to reduce signup friction

#### Use Case:
- **As** a trial user visiting the app for the first time
- **I want** to sign in with my Google account
- **So that** I can access the app without creating and remembering a new password

#### Acceptance Criteria:

- **Scenario:** A first-time trial user signs in via Google OAuth
- **Given:** I am on the sign-in page
- **And given:** I have a Google account
- **And given:** The "Sign in with Google" button is visible
- **When:** I click the "Sign in with Google" button and authorize the app
- **Then:** I am signed in to the app and redirected to the onboarding flow
```

**Why it works:**
- The persona is specific ("a first-time trial user")
- The action is clear ("sign in with my Google account")
- The outcome explains the motivation ("without creating a new password")
- The acceptance criteria are testable (QA can verify each step)
- There is only one "When" and one "Then" (appropriate scope)

---

## Example 2: A bad user story (too vague)

```markdown
### User Story 02:

- **Summary:** Improve the sign-in experience

#### Use Case:
- **As** a user
- **I want** to sign in better
- **So that** I can use the app

#### Acceptance Criteria:

- **Scenario:** A user signs in
- **Given:** I want to sign in
- **And given:** I have an active account
- **When:** I sign in
- **Then:** It becomes more usable
```

**Why it fails:**
- "User" is too generic (a trial user? a returning customer? an administrator?)
- "Sign in better" is not an action (what specifically does it mean?)
- "Use the app" is not a specific outcome (everyone wants to use the app)
- The acceptance criteria are not testable ("becomes more usable" = unmeasurable)

**How to fix it:**
- Narrow the persona: "trial users," "returning customers without a password manager," etc.
- Define a specific action: "sign in with Google," "reset the password via email," etc.
- Clarify the specific outcome: "without remembering a new password," "complete within 30 seconds," etc.
- Make the acceptance criteria falsifiable: "Then I am redirected to the dashboard within 2 seconds".

---

## Example 3: A user story that needs to be split

```markdown
### User Story 03:

- **Summary:** Manage the shopping cart

#### Use Case:
- **As** a shopper
- **I want** to add items, remove items, update quantities, apply coupons, and check out
- **So that** I can complete my purchase

#### Acceptance Criteria:

- **Scenario:** Shopping cart management
- **Given:** My cart contains items
- **When:** I add an item
- **Then:** It appears in the cart
- **When:** I remove an item
- **Then:** It disappears from the cart
- **When:** I update the quantity
- **Then:** The quantity changes
- **When:** I apply a coupon
- **Then:** The discount is applied
- **When:** I check out
- **Then:** I proceed to payment
```

**Why it needs to be split:**
- Multiple "When" statements = multiple stories
- The scope is too large to complete in a single Sprint
- The different outcomes are unrelated to each other (adding items ≠ applying coupons)

**How to split it:**
Split it into:
1. "Add items to the cart"
2. "Remove items from the cart"
3. "Update item quantities"
4. "Apply discount coupons"
5. "Check out and proceed to payment"

Each of these becomes an independent story with focused acceptance criteria.
