<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei Coverage Requirements

## 1. Overview

Huawei imposes strict multi-dimensional requirements on software test coverage, which differ significantly from the single line-coverage metric commonly used in the industry. This document describes Huawei's coverage standards, calculation methods, and implementation requirements in detail.

---

## 2. Comparison of Huawei and Industry Coverage Requirements

| Coverage Type | Industry Target | Huawei Target | Huawei Mandatory Requirement |
|-----------|---------|---------|-------------|
| Line Coverage | 70-80% | ≥85% | Yes |
| Branch Coverage | 60-70% | ≥80% | Yes |
| Method Coverage | 80-90% | ≥95% | Yes |
| MC/DC coverage | Not required | ≥70% | Safety-critical code |
| Class Coverage | Not required | 100% | Yes |

---

## 3. Detailed Explanation of Coverage Types

### 3.1 Line Coverage

**Definition**: Measures the proportion of executable statements in the code under test that are executed.

**Calculation formula**:
```
Line coverage = executed lines / total executable lines x 100%
```

**Huawei Requirement**: ≥85%

**Example**:
```java
public int calculate(int a, int b) {  // Line 1: not counted (method declaration)
    int result = a + b;               // Line 2: executable line
    if (result > 100) {               // Line 3: executable line
        result = 100;                 // Line 4: executable line (branch)
    }
    return result;                    // Line 5: executable line
}

// Total executable lines: 4 (lines 2, 3, 4, 5)
// If the test only covers the case where result <= 100:
// Executed lines: 3 (lines 2, 3, 5)
// Line coverage: 3/4 = 75% (does not meet the target)
```

**Huawei Check Points**:
- Exclude blank lines, comment lines, package declarations, and import statements
- Exclude method declaration lines
- Include all executable statements

### 3.2 Branch Coverage

**Definition**: Measures whether both the true and false outcomes of each branch in the code are executed.

**Calculation formula**:
```
Branch coverage = executed branches / total branches x 100%
```

**Huawei Requirement**: ≥80%

**Example**:
```java
public String getGrade(int score) {
    if (score >= 90) {              // Branch 1: true/false
        return "A";
    } else if (score >= 80) {       // Branch 2: true/false
        return "B";
    } else if (score >= 60) {       // Branch 3: true/false
        return "C";
    } else {                        // false branch of branch 3
        return "D";
    }
}

// Total branches: 6 (3 if statements, each with 2 branches)
// Test cases:
// 1. score = 95 -> covers the true branch of branch 1
// 2. score = 85 -> covers the false branch of branch 1 + the true branch of branch 2
// 3. score = 65 -> covers the false branch of branch 1 + the false branch of branch 2 + the true branch of branch 3
// 4. score = 50 -> covers the false branch of branch 1 + the false branch of branch 2 + the false branch of branch 3

// If only test cases 1, 2, and 3 exist:
// Executed branches: 5
// Branch coverage: 5/6 = 83.3% (meets the target)
```

**Huawei Check Points**:
- Each if statement has 2 branches (true/false)
- Each switch case has multiple branches
- The ternary operator has 2 branches
- Short-circuit operators (&&, ||) have implicit branches

### 3.3 Method Coverage

**Definition**: Measures the proportion of public methods in the class under test that are covered by tests.

**Calculation formula**:
```
Method coverage = tested methods / total public methods x 100%
```

**Huawei Requirement**: ≥95%

**Example**:
```java
public class UserService {

    public User createUser(User user) { ... }      // Method 1
    public User findById(Long id) { ... }          // Method 2
    public List<User> findAll() { ... }            // Method 3
    public User updateUser(User user) { ... }      // Method 4
    public void deleteUser(Long id) { ... }        // Method 5

    private void validateUser(User user) { ... }   // Private method, not counted
    protected void notifyUser(User user) { ... }   // Protected method, not counted
}

// Total public methods: 5
// If the tests cover 4 methods (missing a test for deleteUser):
// Method coverage: 4/5 = 80% (does not meet the target)
```

**Huawei Check Points**:
- Count only public methods
- Exclude getter/setter methods (configurable)
- Exclude toString, equals, and hashCode methods (configurable)

### 3.4 MC/DC Coverage (Modified Condition/Decision Coverage)

**Definition**: Measures whether every situation in which each condition independently affects the decision outcome is covered.

**Huawei Requirement**: ≥70% (safety-critical code only)

**The Four Elements of MC/DC**:
1. Every possible outcome of every condition occurs at least once
2. Every possible outcome of every decision occurs at least once
3. Every condition independently affects the decision outcome
4. The effect of every condition on the decision outcome can be observed

**Example**:
```java
public boolean canAccess(User user, Resource resource) {
    // Decision: A && B && C
    // A: user != null
    // B: user.isActive()
    // C: resource.isAccessible()
    return user != null && user.isActive() && resource.isAccessible();
}

// MC/DC test case design:
// An "independence pair" needs to be found for each condition
// Independence pair for condition A: (A=true, B=true, C=true) vs (A=false, B=true, C=true)
// Independence pair for condition B: (A=true, B=true, C=true) vs (A=true, B=false, C=true)
// Independence pair for condition C: (A=true, B=true, C=true) vs (A=true, B=true, C=false)

// Minimal test case set (4 cases):
// 1. (A=T, B=T, C=T) -> result=T
// 2. (A=F, B=T, C=T) -> result=F (verifies the independent effect of A)
// 3. (A=T, B=F, C=T) -> result=F (verifies the independent effect of B)
// 4. (A=T, B=T, C=F) -> result=F (verifies the independent effect of C)
```

**Applicable Scenarios for Huawei MC/DC**:
- Safety-critical systems (such as telecom equipment control)
- Financial trading systems
- Medical device software
- Aerospace software

---

## 4. Huawei Coverage Configuration

### 4.1 Maven JaCoCo Configuration (Huawei Standard)

```xml
<project>
    <properties>
        <!-- Huawei coverage targets -->
        <jacoco.line.coverage>0.85</jacoco.line.coverage>
        <jacoco.branch.coverage>0.80</jacoco.branch.coverage>
        <jacoco.method.coverage>0.95</jacoco.method.coverage>
        <jacoco.mcdc.coverage>0.70</jacoco.mcdc.coverage>
    </properties>

    <build>
        <plugins>
            <plugin>
                <groupId>org.jacoco</groupId>
                <artifactId>jacoco-maven-plugin</artifactId>
                <version>0.8.8</version>
                <executions>
                    <!-- Prepare the JaCoCo agent -->
                    <execution>
                        <id>prepare-agent</id>
                        <goals>
                            <goal>prepare-agent</goal>
                        </goals>
                    </execution>

                    <!-- Generate the coverage report -->
                    <execution>
                        <id>report</id>
                        <phase>test</phase>
                        <goals>
                            <goal>report</goal>
                        </goals>
                    </execution>

                    <!-- Huawei coverage check -->
                    <execution>
                        <id>check</id>
                        <goals>
                            <goal>check</goal>
                        </goals>
                        <configuration>
                            <rules>
                                <!-- Line coverage check -->
                                <rule>
                                    <element>BUNDLE</element>
                                    <limits>
                                        <limit>
                                            <counter>LINE</counter>
                                            <value>COVEREDRATIO</value>
                                            <minimum>${jacoco.line.coverage}</minimum>
                                        </limit>
                                    </limits>
                                </rule>

                                <!-- Branch coverage check -->
                                <rule>
                                    <element>BUNDLE</element>
                                    <limits>
                                        <limit>
                                            <counter>BRANCH</counter>
                                            <value>COVEREDRATIO</value>
                                            <minimum>${jacoco.branch.coverage}</minimum>
                                        </limit>
                                    </limits>
                                </rule>

                                <!-- Method coverage check -->
                                <rule>
                                    <element>BUNDLE</element>
                                    <limits>
                                        <limit>
                                            <counter>METHOD</counter>
                                            <value>COVEREDRATIO</value>
                                            <minimum>${jacoco.method.coverage}</minimum>
                                        </limit>
                                    </limits>
                                </rule>
                            </rules>
                        </configuration>
                    </execution>
                </executions>
            </plugin>
        </plugins>
    </build>
</project>
```

### 4.2 Gradle JaCoCo Configuration (Huawei Standard)

```groovy
plugins {
    id 'jacoco'
}

jacoco {
    toolVersion = "0.8.8"
}

jacocoTestCoverageVerification {
    violationRules {
        rule {
            limit {
                counter = 'LINE'
                value = 'COVEREDRATIO'
                minimum = 0.85  // Huawei line coverage requirement
            }
        }

        rule {
            limit {
                counter = 'BRANCH'
                value = 'COVEREDRATIO'
                minimum = 0.80  // Huawei branch coverage requirement
            }
        }

        rule {
            limit {
                counter = 'METHOD'
                value = 'COVEREDRATIO'
                minimum = 0.95  // Huawei method coverage requirement
            }
        }
    }
}

test {
    finalizedBy jacocoTestReport
}

check {
    dependsOn jacocoTestCoverageVerification
}
```

---

## 5. Huawei Coverage Report Format

### 5.1 Standard Report Format

```
=== Huawei Test Coverage Report ===
Project: {{project_name}}
Module: {{module_name}}
Generated at: {{timestamp}}

[Overall Coverage Statistics]
┌────────────────┬─────────┬─────────┬─────────┐
│ Coverage Type  │ Current │ Target  │ Status  │
├────────────────┼─────────┼─────────┼─────────┤
│ Line coverage  │ 87.5%   │ ≥85%    │ ✓ Met   │
│ Branch coverage│ 78.3%   │ ≥80%    │ ✗ Not met │
│ Method coverage│ 96.2%   │ ≥95%    │ ✓ Met   │
│ MC/DC coverage │ 72.1%   │ ≥70%    │ ✓ Met   │
└────────────────┴─────────┴─────────┴─────────┘

[Details of Uncovered Code]

1. Branch coverage does not meet the target (78.3% < 80%)
   - File: UserService.java
   - Method: validateUser()
   - Uncovered branch: the false branch of the if statement on line 45
   - Recommendation: add a test case covering the scenario where score < 0

2. List of uncovered methods
   - OrderService.cancelOrder() - line 120
   - PaymentService.refund() - line 85

[Improvement Recommendations]
1. Add boundary tests for UserService.validateUser()
2. Generate test cases for OrderService.cancelOrder()
3. Generate test cases for PaymentService.refund()

[Huawei Check Items]
□ Exception path test coverage: 85.2% ✓
□ Boundary condition test coverage: 72.5% ✗
□ Testability design check: passed ✓
```

### 5.2 Incremental Coverage Report Format

```
=== Huawei Incremental Code Coverage Report ===
Change scope: feature/user-management
Baseline: main

[Incremental Coverage Statistics]
┌────────────────┬─────────┬─────────┬─────────┐
│ Coverage Type  │ Delta   │ Target  │ Status  │
├────────────────┼─────────┼─────────┼─────────┤
│ Line coverage  │ 92.3%   │ ≥85%    │ ✓ Met   │
│ Branch coverage│ 88.7%   │ ≥80%    │ ✓ Met   │
│ Method coverage│ 100.0%  │ ≥95%    │ ✓ Met   │
└────────────────┴─────────┴─────────┴─────────┘

[Coverage of Newly Added Code]
New files: 3
New methods: 8
Tested methods: 8
Untested methods: 0

[Coverage of Modified Code]
Modified files: 2
Modified methods: 5
Tests to be updated: 5
Tests updated: 5

[Conclusion]
The incremental code coverage meets the target and the code can be committed.
```

---

## 6. Huawei Process for Handling Coverage Below Target

### 6.1 Analyze the Reasons for Non-Coverage

```
Step 1: Review the coverage report and locate the uncovered code
Step 2: Analyze the reasons for non-coverage:
        - Is there unreachable code?
        - Is there code that is hard to test?
        - Are test cases missing?
        - Are there exception scenarios that are not covered?
Step 3: Formulate improvement measures
```

### 6.2 Classification of Improvement Measures

| Reason Type | Improvement Measure | Owner |
|---------|---------|-------|
| Missing test cases | Add test cases | Developer |
| Hard-to-test code | Refactor the code to improve testability | Developer |
| Unreachable code | Remove the unreachable code | Developer |
| Exception scenarios not covered | Add exception test cases | Developer |
| Boundary conditions not covered | Add boundary test cases | Developer |

### 6.3 Exception Application Process

For code that genuinely cannot be covered, Huawei requires submitting an exception application:

```
[Coverage Exception Application Form]

Applicant: _______________
Application date: _______________
Project/Module: _______________

[Exception Application Details]
Coverage type: □ Line coverage □ Branch coverage □ Method coverage □ MC/DC coverage
Location of uncovered code: _______________
Number of uncovered code lines: _______________
Current coverage: _______________
Target coverage: _______________

[Reason for Exception]
□ Unreachable code (reason must be provided)
□ Third-party library code
□ Framework-generated code
□ Other: _______________

[Risk Assessment]
Risk level: □ Low □ Medium □ High
Risk description: _______________
Mitigation measures: _______________

[Approval Comments]
Technical lead: _______________ Date: _______________
Quality lead: _______________ Date: _______________
```

---

## 7. Huawei Coverage Check Commands

### 7.1 Maven Commands

```bash
# Run tests and generate the coverage report
mvn clean test jacoco:report

# Check whether coverage meets the target
mvn jacoco:check

# Generate an incremental coverage report
mvn jacoco:report -Djacoco.includes="**/service/**"

# Specify coverage targets
mvn jacoco:check -Djacoco.line.coverage=0.85 -Djacoco.branch.coverage=0.80
```

### 7.2 Gradle Commands

```bash
# Run tests and generate the coverage report
./gradlew test jacocoTestReport

# Check whether coverage meets the target
./gradlew jacocoTestCoverageVerification

# Generate the HTML report
./gradlew jacocoTestReport
```

---

## 8. Huawei Coverage Best Practices

### 8.1 Improving Line Coverage

```java
// Problem: some code paths are not covered
public int calculate(int a, int b, String op) {
    if ("add".equals(op)) {
        return a + b;
    } else if ("sub".equals(op)) {
        return a - b;
    } else if ("mul".equals(op)) {
        return a * b;
    } else if ("div".equals(op)) {
        return a / b;
    }
    throw new IllegalArgumentException("Unknown operation");
}

// Solution: add tests for each branch
@Test void testCalculate_add() { ... }
@Test void testCalculate_sub() { ... }
@Test void testCalculate_mul() { ... }
@Test void testCalculate_div() { ... }
@Test void testCalculate_unknownOp() { ... }
```

### 8.2 Improving Branch Coverage

```java
// Problem: only the true branch is tested
@Test
void testIsValid() {
    assertTrue(validator.isValid("valid"));
}

// Solution: also test the false branch
@Test
void testIsValid_validInput_returnTrue() {
    assertTrue(validator.isValid("valid"));
}

@Test
void testIsValid_invalidInput_returnFalse() {
    assertFalse(validator.isValid("invalid"));
}
```

### 8.3 Improving Method Coverage

```java
// Problem: some public methods are not tested
public class UserService {
    public User create(User user) { ... }  // tested
    public User find(Long id) { ... }      // tested
    public User update(User user) { ... }  // not tested
    public void delete(Long id) { ... }    // not tested
}

// Solution: add tests for all public methods
@Test void testCreate() { ... }
@Test void testFind() { ... }
@Test void testUpdate() { ... }
@Test void testDelete() { ... }
```

---

## 9. Summary

Comparison of Huawei coverage requirements with the industry:

| Dimension | Industry Method | Huawei Practice |
|------|---------|---------|
| Coverage type | Single line coverage | Multi-dimensional coverage |
| Line coverage target | 70-80% | ≥85% |
| Branch coverage target | 60-70% | ≥80% |
| Method coverage target | 80-90% | ≥95% |
| MC/DC coverage | Not required | ≥70% (safety-critical code) |
| Check timing | Optional check | Mandatory check |
| Handling of sub-target results | No mandatory requirement | Must improve or apply for an exception |
