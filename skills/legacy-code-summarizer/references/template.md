<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Legacy Codebase Summary: [Project Name]

## Executive Summary

[2-3 sentences summarizing what the codebase does]


## Architecture Overview

### High-Level Structure

[Include the architecture diagram from Step 3]

### Key Components

1. **[Component Name]** (`path/to/component/`)
   - **Purpose:** [what it does]
   - **Entry point:** [main file/class]

2. **[Component Name]** (`path/to/component/`)
   - **Purpose:** [what it does]
   - **Entry point:** [main file/class]

[Repeat to list 5-10 key components]

### Directory Structure
project/
├── presentation/   # or api/, controllers/, routes/
├── services/       # or business/, domain/
├── repositories/   # or dao/, data/
└── models/         # or entities/

### Key APIs
1. **[API name]**
    - **Purpose:** [what it does]
    - **Method:** [GET/POST/DELETE/PUT]
    - **Path:** [URL path of the API]
    -
2. **[API name]**
    - **Purpose:** [what it does]
    - **Method:** [GET/POST/DELETE/PUT]
    - **Path:** [URL path of the API]

[Repeat to list 5-10 key APIs]


### Technology Stack

**Core technologies:**
- [language] [version]
- [framework] [version]
- [database] [version]


## Entry Points and Workflows

### Main Entry Points

1. **[Entry point name]** - `path/to/file.py:function()`
   - **Purpose:** [what it does]
   - **Trigger:** [user action, scheduled task, API call, etc.]

2. **[Entry point name]** - `path/to/file.java:main()`
   - **Purpose:** [what it does]
   - **Invocation:** [how it is invoked]

### Key Workflows

**Workflow 1: [name]** (e.g., user registration)
1. User submits the form → routes/auth.py:register()
2. Validate the input → validators/user_validator.py
3. Create the user → models/user.py:create()
4. Send the email → services/email_service.py
5. Return the response

[Also output the sequence diagram format in PlantUML/Mermaid]
