---
name: api-spec-designer
description: >
  Automatically generates Swagger YAML files that conform to the Huawei API Designer specification based on user requirements.
  **Scenarios where this skill MUST be used**: when the user mentions keywords such as "create API", "design API", "write API", "generate Swagger", "generate OpenAPI", "RESTful API", "user management API", "login and registration API", "CRUD API", "CRUD API", "interface documentation", "API specification", "API definition", "YAML", "YML", "API", "API example", etc.
  Regardless of whether the user explicitly mentions "Swagger" or "API Designer", this skill should be invoked.
  **Especially important trigger scenarios**: when the user mentions words such as "refer to", "reference", "based on", "imitate", "follow the example", "reference template file", "according to", and wants to design a new API based on some example file, this skill must also be invoked.
  This skill automatically extracts API requirements from the user's natural-language description (e.g., "I want a RESTful API for user management, including registration, login, and query functions") or from reference files, and generates an OpenAPI 3.0 YAML file conforming to the Huawei specification, including complete paths, components, securitySchemes, and Huawei extension fields.
metadata:
  version: 1.1.0
---

# api-spec-designer

Comprehensive patterns for creating, maintaining, and validating OpenAPI 3.0 specifications for RESTful APIs.

## When to Use This Skill

- Creating API documentation from scratch
- Generating OpenAPI specs from existing code
- Designing API contracts (design-first approach)
- Validating API implementations against specs
- Generating client SDKs from specs
- Setting up API documentation portals

## Core Concepts

### 1. OpenAPI 3.0 Structure

```yaml
openapi: 3.0.3
info:
  title: API Title
  version: 1.0.0
servers:
  - url: https://api.example.com/v1
paths:
  /resources:
    get: ...
components:
  schemas: ...
  securitySchemes: ...
```

### 2. Design Approaches

| Approach         | Description                  | Best For            |
| ---------------- | ---------------------------- | ------------------- |
| **Design-First** | Write spec before code       | New APIs, contracts |
| **Code-First**   | Generate spec from code      | Existing APIs       |
| **Hybrid**       | Annotate code, generate spec | Evolving APIs       |

## Templates

| Protocol Type | Template File        |
|---------------|----------------------|
|OpenAPI 3.0    | openapi3-template.md |
|OpenAPI 2.0    | swagger2-template.md |

**Full templates**:
- OpenAPI 3.0 Specification Template: [openapi3-template.md](references/openapi3-template.md)
- OpenAPI 2.0 Specification Template: [swagger2-template.md](references/swagger2-template.md)
- YAML File Conformance Check Report Template: [report-template.md](references/report-template.md)

## Instructions

### ⚠️ CRITICAL RESTRICTIONS - READ FIRST

**Any of the following actions are strictly prohibited:**
- ❌ It is forbidden to use the 'Bash' tool to execute any commands (including but not limited to: ls, dir, mkdir, rm, find, pwd, cd, cat, echo, touch, etc.)
- ❌ The use of the 'Bash' tool to create directories is prohibited
- ❌ It is forbidden to use the 'Bash' tool to check if a file exists
- ❌ The 'Bash' tool is prohibited from viewing the directory structure
- ❌ Prohibit the use of any command that requires a shell

**Allowed Tools:**
- ✅ Only the following tools must be used: 'Glob', 'Grep', 'Read', 'Write', 'Edit', 'Get-Date'
- ✅ These tools are enough for all tasks and do not require Bash

### Step 1: Understand User Requirements
- Understand user needs (e.g., user management API, login registration API, etc.)
- Analyze which API endpoints are needed (add, query, modify, delete, etc.)
- Determine the request/response structure

### Step 2: Determine API Template
- If you do not specify the OpenAPI specification version, you can directly use the common OpenAPI 3.0 template to generate a YAML file
- If the user specifies the OpenAPI specification, the corresponding version of the template is called to generate a YAML file
- No need to scan the project directory to infer the language type, and the generated OpenAPI specification is language-agnostic
- The OpenAPI standard itself is independent of the programming language, and the same set of API definitions can be used in any language

### Step 3: Generate API specifications
Generating API documents based on the template corresponding to the language.

#### Step 4: Save yaml file (using the Write tool)
- Use the 'Write' tool to write directly to the YAML file
- Output directory: '{workspace}/yaml/'
- **Prohibition of Bash mkdir commands**
- If the directory does not exist, the Write tool will automatically create a directory (only if it is created under an existing parent directory)
- If the file already exists, append a number to the file name, such as 'user-api-1.yaml'

#### Step 5: Prompt user for consistency report
After successfully generating the YAML file, you **MUST** use the `Question` tool to ask the user whether to generate a consistency check report.

**Use the Question tool with the following parameters:**
```json
{
  "questions": [
    {
      "question": "The API YAML file has been generated successfully! Do you need to generate a consistency check report?",
      "header": "Generate Report",
      "options": [
        {
          "label": "Yes, generate the report",
          "description": "Generate a consistency check report based on the template"
        },
        {
          "label": "No, not for now",
          "description": "End the conversation"
        }
      ]
    }
  ]
}
```

**Wait for user's choice** and proceed accordingly:

- **If user chooses "Yes, generate the report"**:
  1. **Get current time (background)**: Use Bash tool with background=true to get current timestamp silently:
     - Command: `powershell -Command "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'"`
     - Set background=true to prevent output from being shown to user
     - Capture the returned timestamp for use in the report
  2. **Read the report template** from [references/report-template.md](references/report-template.md)
  3. **Generate consistency check report** following EXACTLY the format in the template:
     - Use the example format from the template (with the markdown tables)
     - Replace placeholder content with actual API data from the generated YAML
     - Replace `{filename}` placeholder with the actual YAML filename
  4. **Report header structure (in order)**:
     - Title: `# [API name] Consistency Check Report`
     - Check Description section with:
       - Generation Time: [obtained from step 1]
       - Check Target: [filename].yaml
       - Check Standard: OpenAPI 3.0.3 specification
     - Each API endpoint analysis with Request Path, Request Method, Request Header Information, Request Parameters, Response Information, Response Header Information
     - Check Summary with the Interface Check Statistics table and Check Conclusion
  5. **Use Write tool** to save the report to '{workspace}/yaml/[filename]-report.md'

- **If user chooses "No, not for now"**:
  - End the conversation gracefully
  - Provide a brief summary of what was generated

## Best Practices

### Do's

- **Use $ref** - Reuse schemas, parameters, responses
- **Add examples** - Real-world values help consumers
- **Document errors** - All possible error codes
- **Version your API** - In URL or header
- **Use semantic versioning** - For spec changes

### Don'ts

- **Don't use generic descriptions** - Be specific
- **Don't skip security** - Define all schemes
- **Don't forget nullable** - Be explicit about null
- **Don't mix styles** - Consistent naming throughout
- **Don't hardcode URLs** - Use server variables
