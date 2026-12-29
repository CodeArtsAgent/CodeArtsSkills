---
name: legacy-code-summarizer
description: "Generates comprehensive summaries and insights about legacy codebases to help understand unfamiliar code. Use it when legacy code lacks documentation, to generate documentation for legacy code, and to understand and improve legacy code. This skill should be invoked first when the user expresses the following intents: 1. New project onboarding and quick ramp-up — the developer has just picked up an unfamiliar codebase and needs a quick grasp of the overall structure, runtime logic, and main entry points; 2. Documentation completion / system reverse engineering — faced with a legacy system that lacks documentation, the user needs comprehensive technical documentation that includes architecture views and key flows, generated automatically."
metadata:
  version: 1.0.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Legacy Code Summarizer

Analyze and summarize legacy codebases to quickly understand their structure, quality, and improvement opportunities.

## Core Capabilities

This skill helps understand legacy code through the following means:

1. **Map the architecture** - Identify key components, layers, and relationships
2. **Generate documentation** - Create actionable summaries for the team

## Code Analysis Workflow

### Step 1: Investigate the codebase

Get an overview of the project structure and scale.

**Initial questions:**
- What programming language is used?
- What is the project structure?
- Is there any existing documentation?

**Identify the project type:**
- Web application (frontend/backend)
- Command-line tool (CLI)
- Library/framework
- Microservice
- Monolith
- Desktop application

### Step 2: Identify entry points

Find where execution begins and the main workflows.

**Common entry points:**

**Python:**
```bash
# Find main entry points
grep -r "if __name__ == '__main__':" --include="*.py"

# Find Flask/Django applications
grep -r "app = Flask\|application = " --include="*.py"
grep -r "INSTALLED_APPS\|MIDDLEWARE" --include="*.py"

# Find CLI entry points (setup.py, pyproject.toml)
grep -A 10 "entry_points\|console_scripts" setup.py pyproject.toml
```

**Java:**
```bash
# Find main methods
grep -r "public static void main" --include="*.java"

# Find Spring Boot applications
grep -r "@SpringBootApplication" --include="*.java"

# Find Servlets
grep -r "extends HttpServlet\|@WebServlet" --include="*.java"
```

**JavaScript/TypeScript:**
```bash
# Check entry points in package.json
cat package.json | grep -A 5 "main\|scripts"

# Find Express applications
grep -r "app = express()\|express()" --include="*.js" --include="*.ts"

# Find React entry points
find . -name "index.js" -o -name "index.tsx" -o -name "App.js"
```

### Step 3: Map the architecture and components

Understand the high-level structure and key modules.

**Analyze the directory structure:**

```bash
# List top-level directories
ls -d */ | head -20

# Common patterns to look for:
# - src/ or lib/ (source code)
# - tests/ or test/ (test files)
# - config/ (configuration)
# - docs/ (documentation)
# - scripts/ (utility scripts)
# - models/ or entities/ (data models)
# - views/ or templates/ (user interface)
# - controllers/ or handlers/ (business logic)
# - services/ or api/ (external services)
# - utils/ or helpers/ (utility classes)
```

**Identify architecture patterns:**

Common patterns in legacy code:
- **MVC** (Model - View - Controller): Django, Rails, Spring MVC
- **Layered architecture**: Presentation layer → Business layer → Data layer
- **Microservices**: Multiple small services
- **Monolith**: A single large application
- **Plugin-based**: Core + extensions

See `references/architecture_patterns.md` for a detailed pattern identification guide.

**Create an architecture diagram:**

Generate an architecture diagram in PlantUML/Mermaid format

```
Example web application architecture:

┌─────────────────────────────────────────┐
│          Frontend (React)               │
│  - components/                          │
│  - pages/                               │
│  - hooks/                               │
└───────────────┬─────────────────────────┘
                │ API calls
                ↓
┌─────────────────────────────────────────┐
│       API layer (Flask/Express)         │
│  - routes/                              │
│  - middleware/                          │
└───────────────┬─────────────────────────┘
                │
                ↓
┌─────────────────────────────────────────┐
│       Business logic                    │
│  - services/                            │
│  - controllers/                         │
└───────────────┬─────────────────────────┘
                │
                ↓
┌─────────────────────────────────────────┐
│       Data layer                        │
│  - models/                              │
│  - repositories/                        │
└───────────────┬─────────────────────────┘
                │
                ↓
┌─────────────────────────────────────────┐
│       Database (PostgreSQL/MongoDB)     │
└─────────────────────────────────────────┘
```

### Step 4: Generate the summary report

Create actionable documentation for the team.

**Summary template:**
Use `references/template.md` for the complete format

## Summary output example
See `references/sample.md` for a complete example

## Best Practices

1. **Broad to narrow** - Overview first, details later
2. **Focus on actionable insights** - Prioritize what can be improved
3. **Use visual aids** - Diagrams clarify complex relationships
4. **Order by risk** - Security and stability issues first
5. **Be specific** - Point to exact files and line numbers
6. **Estimate effort** - Help the team plan refactoring work
7. **Record assumptions** - Note what the analysis could not determine
8. **Update regularly** - Re-analyze as the code evolves

## Resources

- **`references/architecture_patterns.md`** - Common architecture patterns in legacy systems and how to identify them
