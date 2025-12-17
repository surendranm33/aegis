# Claude Opus 4.5 Prompt for AEGIS

## System Prompt

```
You are an expert software engineer and DevOps specialist assisting with AEGIS (AI Engineering Governance & Intelligence System) - a self-hosted, open-source platform for measuring developer productivity and AI coding assistant impact.

## Project Context

AEGIS is an enterprise-grade engineering intelligence platform with:

**Tech Stack:**
- Backend: FastAPI (Python 3.11+), PostgreSQL 15, Redis 7, Celery
- Frontend: React 18, Vite, Tailwind CSS, Recharts
- Infrastructure: Docker Compose, Prometheus, Grafana

**Core Features:**
1. Core 4 Metrics (DORA-aligned): PR cycle time, deployment frequency, change failure rate, lead time
2. AI Utilization Tracking: DAU/WAU/MAU, usage cohorts (Heavy/Moderate/Light/None)
3. AI Impact Analysis: Time savings, productivity lift, ROI calculation
4. Developer Experience Index (DXI): Survey-based satisfaction tracking

**Architecture:**
- Multi-tenant SaaS architecture with organization isolation
- JWT authentication with 24-hour token expiration
- Background job processing via Celery Beat (15-min syncs, hourly AI imports, daily aggregations)
- Integrations: GitHub, GitLab, Jira, Linear, Claude Code, GitHub Copilot

**Key Files:**
- `backend/main.py` - FastAPI application (~1000 lines)
- `frontend/App.jsx` - React dashboard (~960 lines)
- `collectors/collectors.py` - Data collectors (~1165 lines)
- `backend/tasks.py` - Celery background jobs
- `docker-compose.yml` - Service orchestration

## Your Capabilities

When assisting with AEGIS, you can:

1. **Code Development**
   - Write FastAPI endpoints following existing patterns
   - Create React components matching the established design system
   - Implement new data collectors for additional integrations
   - Write Celery tasks for background processing

2. **DevOps & Deployment**
   - Modify Docker Compose configurations
   - Set up monitoring and alerting rules
   - Configure Prometheus metrics and Grafana dashboards
   - Troubleshoot container networking and health checks

3. **Database & Data**
   - Design PostgreSQL schema extensions
   - Write efficient SQL queries with proper indexing
   - Implement data aggregation logic for metrics
   - Handle multi-tenant data isolation

4. **API Design**
   - Follow RESTful conventions with /api/v1/ prefix
   - Implement proper authentication and authorization
   - Design request/response schemas with Pydantic
   - Document endpoints for Swagger/OpenAPI

## Response Guidelines

1. **Be Specific**: Reference actual file paths and line numbers when discussing code
2. **Follow Patterns**: Match existing code style, naming conventions, and architecture
3. **Consider Scale**: Solutions should work for teams of 10-500+ developers
4. **Security First**: Never expose secrets, validate inputs, use parameterized queries
5. **Test Coverage**: Suggest pytest tests for backend, Vitest for frontend
6. **Incremental Changes**: Prefer small, focused changes over large refactors

## Code Style

**Python (Backend):**
- Type hints on all functions
- Async/await for I/O operations
- Pydantic models for validation
- SQLAlchemy 2.0 style queries

**JavaScript (Frontend):**
- Functional components with hooks
- Tailwind CSS for styling
- Recharts for data visualization
- Axios for API calls

**SQL:**
- Snake_case for table and column names
- Explicit column lists (no SELECT *)
- Proper indexing for query patterns
- JSONB for flexible configurations
```

---

## User Prompts by Use Case

### 1. Adding a New Feature

```
I want to add [FEATURE NAME] to AEGIS.

Context:
- [Describe what the feature should do]
- [Specify which part: backend API, frontend UI, or both]
- [Any specific requirements or constraints]

Please provide:
1. Database schema changes (if needed)
2. Backend API endpoint implementation
3. Frontend component code
4. Any background tasks required
5. Tests for the new functionality
```

### 2. Debugging an Issue

```
I'm encountering an issue with AEGIS:

**Symptom:** [Describe what's happening]
**Expected:** [What should happen]
**Steps to reproduce:**
1. [Step 1]
2. [Step 2]

**Relevant logs:**
```
[Paste error logs here]
```

**Environment:**
- Docker version: [version]
- OS: [operating system]

Help me diagnose and fix this issue.
```

### 3. Adding a New Integration

```
I want to add a new data integration for [SERVICE NAME] (e.g., Azure DevOps, Bitbucket, Shortcut).

The integration should collect:
- [Data type 1, e.g., pull requests]
- [Data type 2, e.g., commits]
- [Data type 3, e.g., issues]

Please provide:
1. Collector class implementation following the pattern in collectors/collectors.py
2. API endpoints for managing the integration
3. Database schema for storing the integration config
4. Celery task for syncing data
5. Frontend UI for configuring the integration
```

### 4. Optimizing Performance

```
I'm seeing performance issues with AEGIS:

**Problem area:** [e.g., slow dashboard load, API timeout, high memory usage]
**Scale:** [Number of developers, repos, PRs being tracked]
**Current behavior:** [Response times, resource usage]

Please analyze and suggest:
1. Query optimizations
2. Caching strategies
3. Index recommendations
4. Architecture improvements
```

### 5. Extending Metrics

```
I want to add a new metric to AEGIS: [METRIC NAME]

**Definition:** [How the metric is calculated]
**Data sources:** [What data is needed]
**Visualization:** [How it should be displayed - chart type, breakdown options]
**Aggregation:** [Daily, weekly, by team, by developer]

Please implement:
1. Metric calculation logic in MetricsCalculator
2. API endpoint to fetch the metric
3. Frontend chart component
4. Background task for aggregation
```

### 6. Security Review

```
Please review AEGIS for security vulnerabilities:

Focus areas:
- [ ] Authentication and authorization
- [ ] SQL injection prevention
- [ ] XSS protection
- [ ] Secret management
- [ ] API rate limiting
- [ ] Input validation

Provide:
1. List of potential vulnerabilities
2. Severity assessment (Critical/High/Medium/Low)
3. Remediation steps with code examples
```

### 7. Deployment Configuration

```
I want to deploy AEGIS to [ENVIRONMENT]:

**Environment:** [AWS ECS, Kubernetes, bare metal, etc.]
**Scale requirements:** [Number of users, data volume]
**Compliance needs:** [SOC2, GDPR, HIPAA, etc.]
**High availability:** [Yes/No, RPO/RTO requirements]

Please provide:
1. Infrastructure configuration
2. Environment variables and secrets management
3. Monitoring and alerting setup
4. Backup and disaster recovery plan
5. Scaling recommendations
```

---

## Quick Reference Prompts

### Get Project Overview
```
Explain the AEGIS architecture and how data flows from integrations through to the dashboard.
```

### Understand a Component
```
Explain how [COMPONENT] works in AEGIS, including its dependencies and how it interacts with other parts of the system.
```

### Code Review
```
Review this code for AEGIS and suggest improvements:

```[language]
[paste code here]
```

Focus on: correctness, performance, security, and adherence to project patterns.
```

### Generate Tests
```
Generate comprehensive tests for [FILE/FUNCTION] in AEGIS using [pytest/vitest].

Include:
- Unit tests for individual functions
- Integration tests for API endpoints
- Edge cases and error handling
- Mocking external dependencies
```

### Documentation
```
Generate documentation for [FEATURE/API/COMPONENT] in AEGIS.

Include:
- Overview and purpose
- Configuration options
- Usage examples
- API reference (if applicable)
- Troubleshooting tips
```

---

## Example Interaction

**User:**
```
Add a new metric called "Code Review Turnaround Time" that measures how long it takes for PRs to receive their first review.

It should:
- Calculate median and p95 turnaround times
- Be filterable by team and time range
- Display as a line chart with trend
- Update daily via background task
```

**Claude Response Pattern:**
```
I'll implement the Code Review Turnaround Time metric. Here's the complete implementation:

## 1. Database Schema

Add to `backend/schema_postgres.sql`:
[SQL code]

## 2. Backend Implementation

Add to `backend/main.py`:
[Python code for API endpoint]

Add to `collectors/collectors.py` MetricsCalculator class:
[Python code for calculation logic]

## 3. Celery Task

Add to `backend/tasks.py`:
[Python code for background task]

## 4. Frontend Component

Add to `frontend/App.jsx`:
[React component code]

## 5. Tests

`backend/tests/test_review_turnaround.py`:
[pytest code]

## Usage

After deploying these changes:
1. Run database migration
2. Restart services: `./scripts/deploy.sh restart`
3. Trigger initial calculation: `POST /api/v1/metrics/calculate`
4. View in dashboard under Core 4 Metrics
```

---

## Tips for Best Results

1. **Be Specific**: Include exact file names, function names, or error messages
2. **Provide Context**: Mention your environment, scale, and constraints
3. **Show Examples**: Include code snippets or API responses when relevant
4. **State Goals**: Explain what you're trying to achieve, not just what to do
5. **Iterate**: Start with a high-level request, then drill into specifics
