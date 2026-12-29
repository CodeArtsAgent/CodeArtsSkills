### Example 1: Small Python Flask application

```markdown
# Legacy Codebase Summary: Internal Dashboard

## Executive Summary

An internal dashboard for monitoring application metrics, built with Flask.
Provides real-time data visualization and alerting for the operations team.



## Architecture Overview

A simple Flask application with SQLAlchemy ORM and a PostgreSQL database.

```
┌─────────────────┐
│  Flask Routes   │
│  (app/routes/)  │
└────────┬────────┘
│
↓
┌─────────────────┐
│  Services       │
│  (app/services/)│
└────────┬────────┘
│
↓
┌─────────────────┐
│  Models         │
│  (app/models/)  │
└────────┬────────┘
│
↓
┌─────────────────┐
│  PostgreSQL DB  │
└─────────────────┘
```

### Key Components

1. **Metrics Dashboard** (`app/routes/dashboard.py`)
   - Purpose: Display real-time metrics
   - Entry point: `dashboard_view()`

2. **Data Collection** (`app/services/collector.py`)
   - Purpose: Fetch metrics from external APIs
   - Entry point: `collect_metrics()` (scheduled task)

3. **Alert System** (`app/services/alerts.py`)
   - Purpose: Send notifications when thresholds are exceeded
   - Entry point: `check_alerts()` (background task)

## Recommendations

### Immediate Actions
1. Update Flask to the latest version (security patch)
2. Add tests for the alert system (currently 0% coverage)
3. Fix hardcoded database credentials

```

### Example 2: Large Java Spring application

```markdown
# Legacy Codebase Summary: E-Commerce Platform

## Executive Summary

A full-featured e-commerce platform handling product catalogs, orders, payments, and customer management.
Serves 100k+ daily active users.


## Architecture Overview

A layered Spring Boot application with an emerging microservices pattern.

[Detailed architecture diagram showing all layers]

### Key Issues Identified

**High priority:**
1. **Memory leak:** The order processing service shows increasing heap usage
2. **N+1 query problem:** Product listing generates 500+ database queries
3. **Lack of monitoring:** Production lacks APM tooling

**Modernization opportunities:**
1. Migrate to Java 17 (LTS)
2. Extract the payment service into a microservice
3. Implement a caching layer (Redis)

## Recommendations

[Detailed phased refactoring approach]
```
