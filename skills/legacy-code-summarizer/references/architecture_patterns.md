# Architecture Patterns in Legacy Systems

Common architecture patterns in legacy codebases and how to identify them.

## Table of Contents

1. [MVC (Model - View - Controller)](#mvc-model--view--controller)
2. [Layered architecture](#layered-architecture)
3. [Microservices](#microservices)


---

## MVC (Model - View - Controller)

### Description
Separates the application into three interconnected components: the model (data), the view (presentation), and the controller (logic).

### How to identify

**Directory structure:**
```
project/
├── models/        # Data structures and business entities
├── views/         # Templates, UI components
├── controllers/   # Request handlers, business logic
└── routes/        # URL routes
```

**Framework indicators:**
- **Django (Python):** `models.py`, `views.py`, `urls.py`
- **Rails (Ruby):** `app/models/`, `app/views/`, `app/controllers/`
- **Spring MVC (Java):** `@Controller`, `@Service`, `@Entity` annotations
- **Express (JavaScript):** route files, template engines

**Code patterns:**

```python
# Django example
# models.py
class User(models.Model):
    name = models.CharField(max_length=100)

# views.py
def user_detail(request, user_id):
    user = User.objects.get(id=user_id)
    return render(request, 'user_detail.html', {'user': user})

# urls.py
urlpatterns = [
    path('user/<int:user_id>/', user_detail),
]
```

### Characteristics
- Clear separation of concerns
- The model is independent of the view
- The controller coordinates between the model and the view
- Routing maps URLs to controllers

---

## Layered architecture

### Description
Organizes the code into horizontal layers, each with a specific responsibility.

### Common layers

**4-layer architecture:**
```
┌─────────────────────────────────┐
│   Presentation Layer            │  (UI, API endpoints)
├─────────────────────────────────┤
│   Business Logic                │  (services, domain logic)
├─────────────────────────────────┤
│   Data Access                   │  (repositories, DAOs)
├─────────────────────────────────┤
│   Database Layer                │  (persistence)
└─────────────────────────────────┘
```

### How to identify

**Directory structure:**
```
project/
├── presentation/   # or api/, controllers/, routes/
├── services/       # or business/, domain/
├── repositories/   # or dao/, data/
└── models/         # or entities/
```

**Java/Spring example:**
```java
// Presentation layer
@RestController
public class UserController {
    @Autowired
    private UserService userService;
}

// Business logic layer
@Service
public class UserService {
    @Autowired
    private UserRepository userRepository;
}

// Data access layer
@Repository
public interface UserRepository extends JpaRepository<User, Long> {
}
```

**Python example:**
```
project/
├── api/
│   └── routes.py           # Presentation layer
├── services/
│   └── user_service.py     # Business logic
├── repositories/
│   └── user_repository.py  # Data access
└── models/
    └── user.py             # Entities
```

### Characteristics
- Each layer interacts only with adjacent layers
- Top-down dependency flow
- Horizontal separation of concerns
- Clear interfaces between layers

---

## Pattern Detection Checklist

Use this checklist to identify the architecture:

### 1. Check the project structure
```bash
# List top-level directories
ls -la

# Find common patterns
find . -type d -maxdepth 2 | head -20
```

### 2. Check framework indicators
```bash
# Python
ls | grep -E "manage.py|setup.py|pyproject.toml"
cat requirements.txt | grep -E "django|flask|fastapi"

# Java
ls | grep -E "pom.xml|build.gradle"
cat pom.xml | grep -E "spring|jakarta"

# JavaScript
cat package.json | grep -E "express|react|vue|angular"
```

### 3. Check entry points
```bash
# Find main entry points
grep -r "if __name__ == '__main__'" --include="*.py"
grep -r "public static void main" --include="*.java"
cat package.json | grep "main"
```

### 4. Check dependencies
```bash
# Find service communication
grep -r "requests.get\|requests.post" --include="*.py"
grep -r "HttpClient\|RestTemplate" --include="*.java"

# Find message queues
grep -r "rabbitmq\|kafka\|redis" .

# Find a database per service (microservice indicator)
find . -name "database.yml" -o -name "db.properties"
```

### 5. Check deployment configuration
```bash
# Microservice indicators
ls -la | grep -E "Dockerfile|docker-compose|kubernetes"

# Monolith indicators
ls -la | grep -E "Procfile|uwsgi|gunicorn"
```

---

## Architecture Assessment

After identifying the pattern, assess its health:

### Good signs
- ✓ Clear separation of concerns
- ✓ Consistent naming and structure
- ✓ Well-defined interfaces
- ✓ Appropriate for the application size

### Warning signs
- ⚠ Mixed patterns with no clear reason
- ⚠ Tight coupling across layers
- ⚠ Circular dependencies
- ⚠ Inconsistent pattern implementation

### Red flags
- ❌ No discernible pattern
- ❌ "Big ball of mud" (everything depends on everything)
- ❌ Business logic scattered everywhere
- ❌ Data access mixed with the presentation layer

---

## Documentation Template

After identifying the pattern, document it:

```markdown
## Architecture Pattern

**Primary pattern:** [pattern name]

**Rationale:** [why this pattern was chosen]

**Implementation:**
- [layer/component 1]: [purpose and location]
- [layer/component 2]: [purpose and location]
- [layer/component 3]: [purpose and location]

**Data flow:**
1. [step 1]
2. [step 2]
3. [step 3]

**Strengths:**
- [strength 1]
- [strength 2]

**Weaknesses:**
- [issue 1]
- [issue 2]

**Improvement opportunities:**
- [recommendation 1]
- [recommendation 2]
```
