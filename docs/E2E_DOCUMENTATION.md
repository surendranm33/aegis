# AEGIS End-to-End Documentation

## Complete Guide to Deploying, Configuring, and Using AEGIS

**Version**: 1.0.0
**Last Updated**: December 2024

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [System Requirements](#2-system-requirements)
3. [Installation Guide](#3-installation-guide)
4. [Architecture Deep Dive](#4-architecture-deep-dive)
5. [Service Configuration](#5-service-configuration)
6. [Database Schema](#6-database-schema)
7. [API Reference](#7-api-reference)
8. [Frontend Dashboard](#8-frontend-dashboard)
9. [Integrations Setup](#9-integrations-setup)
10. [Background Jobs](#10-background-jobs)
11. [Monitoring & Observability](#11-monitoring--observability)
12. [Security Configuration](#12-security-configuration)
13. [Network & Firewall Setup](#13-network--firewall-setup)
14. [Troubleshooting Guide](#14-troubleshooting-guide)
15. [Maintenance & Operations](#15-maintenance--operations)
16. [Appendix](#16-appendix)

---

## 1. Introduction

### 1.1 What is AEGIS?

AEGIS (AI Engineering Governance & Intelligence System) is a self-hosted, open-source platform for measuring developer productivity and AI coding assistant impact. It provides:

- **Engineering Metrics**: DORA-aligned metrics (deployment frequency, lead time, change failure rate, MTTR)
- **AI Tool Analytics**: Track adoption and impact of AI coding assistants
- **Developer Experience Index (DXI)**: Composite measure of engineering effectiveness
- **Team Performance**: Per-team and per-developer analytics

### 1.2 Key Features

| Category | Features |
|----------|----------|
| **Core Metrics** | PR throughput, cycle time, deployment frequency, lead time, change failure rate |
| **AI Analytics** | DAU/WAU/MAU, tool breakdown, usage cohorts, AI-assisted PRs percentage |
| **AI Impact** | Time savings, satisfaction scores, productivity lift, ROI calculation |
| **DXI Score** | Ease of delivery, code quality, tech debt perception, tooling satisfaction |
| **Integrations** | GitHub, GitLab, Jira, Linear, Claude Code, GitHub Copilot |

### 1.3 Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Frontend | React + Vite + Tailwind CSS | 18.x |
| Backend | FastAPI + Python | 3.11+ |
| Database | PostgreSQL | 15.x |
| Cache | Redis | 7.x |
| Task Queue | Celery | 5.x |
| Monitoring | Prometheus + Grafana | Latest |
| Container | Docker + Docker Compose | 20.10+ |

---

## 2. System Requirements

### 2.1 Minimum Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8+ GB |
| Storage | 20 GB | 50+ GB SSD |
| Network | 100 Mbps | 1 Gbps |

### 2.2 Software Prerequisites

```bash
# Check Docker version (required: 20.10+)
docker --version

# Check Docker Compose version (required: 2.0+)
docker-compose --version

# Check available disk space
df -h
```

### 2.3 Supported Operating Systems

- **macOS**: 12.0+ (Monterey and later)
- **Linux**: Ubuntu 20.04+, Debian 11+, CentOS 8+, RHEL 8+
- **Windows**: Windows 10/11 with WSL2

---

## 3. Installation Guide

### 3.1 Quick Start (Development)

```bash
# 1. Clone repository
git clone https://github.com/your-org/aegis.git
cd aegis

# 2. Start all services
docker-compose up -d

# 3. Verify services are running
docker-compose ps

# 4. Access dashboard
open http://localhost:3000
```

### 3.2 Production Deployment

#### Step 1: Configure Environment Variables

Create a `.env` file:

```bash
# Security (REQUIRED - change these!)
SECRET_KEY=your-256-bit-secret-key-here
DB_PASSWORD=your-secure-database-password
GRAFANA_PASSWORD=your-grafana-admin-password

# Optional: Custom ports
# API_PORT=8000
# FRONTEND_PORT=3000
# GRAFANA_PORT=3001

# Optional: External database
# DATABASE_URL=postgresql://user:pass@host:5432/aegis
```

#### Step 2: Deploy Services

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f
```

#### Step 3: Initialize Database

The database schema is automatically applied on first startup via PostgreSQL init scripts.

```bash
# Verify database tables
docker-compose exec postgres psql -U aegis -d aegis -c "\dt"
```

#### Step 4: Verify Deployment

```bash
# Check all services
docker-compose ps

# Test API health
curl http://localhost:8000/health

# Test frontend
curl -I http://localhost:3000
```

### 3.3 Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| Dashboard | http://localhost:3000 | Main UI |
| API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Grafana | http://localhost:3001 | Monitoring dashboards |
| Prometheus | http://localhost:9090 | Metrics collection |

---

## 4. Architecture Deep Dive

### 4.1 System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              AEGIS PLATFORM                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                         PRESENTATION LAYER                              │ │
│  │  ┌────────────────────────────────────────────────────────────────┐   │ │
│  │  │                    AEGIS Dashboard (React)                      │   │ │
│  │  │   • Overview      • AI Utilization    • DXI Score              │   │ │
│  │  │   • Core Metrics  • AI Impact         • Integrations           │   │ │
│  │  │   Port: 3000                                                    │   │ │
│  │  └────────────────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                     │                                        │
│                                     ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                           API LAYER                                     │ │
│  │  ┌────────────────────────────────────────────────────────────────┐   │ │
│  │  │                    FastAPI Server                               │   │ │
│  │  │   • REST API       • JWT Auth         • OpenAPI Docs           │   │ │
│  │  │   • Rate Limiting  • CORS             • Webhooks               │   │ │
│  │  │   Port: 8000                                                    │   │ │
│  │  └────────────────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                     │                                        │
│                    ┌────────────────┼────────────────┐                      │
│                    ▼                ▼                ▼                      │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        SERVICE LAYER                                  │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │  │
│  │  │   Metrics    │  │   Survey     │  │    Integration           │   │  │
│  │  │   Engine     │  │   Engine     │  │    Connectors            │   │  │
│  │  │              │  │              │  │  • GitHub    • GitLab    │   │  │
│  │  │ • Core 4     │  │ • DXI Calc   │  │  • Jira      • Linear    │   │  │
│  │  │ • AI Impact  │  │ • Responses  │  │  • Claude    • Copilot   │   │  │
│  │  │ • Trends     │  │ • Analysis   │  │                          │   │  │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                     │                                        │
│                    ┌────────────────┼────────────────┐                      │
│                    ▼                ▼                ▼                      │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      BACKGROUND JOBS                                  │  │
│  │  ┌────────────────────────┐  ┌────────────────────────────────────┐  │  │
│  │  │     Celery Worker      │  │         Celery Beat               │  │  │
│  │  │  • Data sync           │  │  • Scheduled tasks                │  │  │
│  │  │  • Metrics calculation │  │  • 15min: Incremental sync        │  │  │
│  │  │  • Report generation   │  │  • Daily: Metrics aggregation     │  │  │
│  │  └────────────────────────┘  └────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                     │                                        │
│                    ┌────────────────┼────────────────┐                      │
│                    ▼                ▼                ▼                      │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                         DATA LAYER                                    │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │  │
│  │  │  PostgreSQL  │  │    Redis     │  │      Prometheus          │   │  │
│  │  │  Port: 5432  │  │  Port: 6379  │  │      Port: 9090          │   │  │
│  │  │              │  │              │  │                          │   │  │
│  │  │ • 24 tables  │  │ • Cache      │  │ • Metrics storage        │   │  │
│  │  │ • Indexes    │  │ • Sessions   │  │ • Time series data       │   │  │
│  │  │ • JSONB      │  │ • Task queue │  │ • Alerting               │   │  │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        MONITORING                                     │  │
│  │  ┌────────────────────────────────────────────────────────────────┐  │  │
│  │  │                      Grafana                                    │  │  │
│  │  │                      Port: 3001                                 │  │  │
│  │  │   • Pre-built dashboards  • Alerting  • Data visualization     │  │  │
│  │  └────────────────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Data Flow

```
External Data Sources                AEGIS Platform                  Users
┌─────────────┐
│   GitHub    │──┐                                                 ┌──────────┐
├─────────────┤  │     ┌────────────┐     ┌────────────┐          │Dashboard │
│   GitLab    │──┼────►│  Celery    │────►│ PostgreSQL │◄────────►│  Users   │
├─────────────┤  │     │  Workers   │     │            │          └──────────┘
│    Jira     │──┤     └────────────┘     └────────────┘                ▲
├─────────────┤  │                               │                      │
│   Linear    │──┤                               ▼                      │
├─────────────┤  │     ┌────────────┐     ┌────────────┐          ┌────────┐
│Claude Code  │──┘     │   API      │◄───►│   Redis    │          │  API   │
├─────────────┤        │  Server    │     │   Cache    │◄────────►│Clients │
│  Copilot    │───────►└────────────┘     └────────────┘          └────────┘
└─────────────┘               │
                              ▼
                       ┌────────────┐
                       │ Prometheus │
                       │  Grafana   │
                       └────────────┘
```

### 4.3 Container Architecture

```yaml
# Docker Compose Services
services:
  ├── api           # FastAPI application server
  ├── frontend      # React dashboard (Nginx)
  ├── worker        # Celery worker for background jobs
  ├── scheduler     # Celery Beat for scheduled tasks
  ├── postgres      # PostgreSQL database
  ├── redis         # Redis cache and message broker
  ├── prometheus    # Metrics collection
  └── grafana       # Visualization dashboards
```

---

## 5. Service Configuration

### 5.1 API Server (FastAPI)

**Configuration file**: `backend/main.py`

```python
# Key settings
class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "aegis.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", secrets.token_hex(32))
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5173"
    ).split(",")
```

**Environment Variables**:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://aegis:pass@postgres:5432/aegis` | Database connection string |
| `SECRET_KEY` | Auto-generated | JWT signing key |
| `CORS_ORIGINS` | `localhost:3000,5173` | Allowed CORS origins |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

### 5.2 Frontend (React)

**Configuration file**: `frontend/vite.config.js`

```javascript
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```

**Build Configuration**: `frontend/tailwind.config.js`

```javascript
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
    "./*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        slate: { 950: '#0a0a14' },
      },
    },
  },
};
```

### 5.3 Database (PostgreSQL)

**Docker configuration**:

```yaml
postgres:
  image: postgres:15-alpine
  environment:
    - POSTGRES_USER=aegis
    - POSTGRES_PASSWORD=${DB_PASSWORD:-aegis_secret}
    - POSTGRES_DB=aegis
  volumes:
    - postgres_data:/var/lib/postgresql/data
    - ./backend/schema_postgres.sql:/docker-entrypoint-initdb.d/01-schema.sql
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U aegis -d aegis"]
    interval: 10s
    timeout: 5s
    retries: 5
```

### 5.4 Redis

**Docker configuration**:

```yaml
redis:
  image: redis:7-alpine
  command: redis-server --appendonly yes
  volumes:
    - redis_data:/data
```

### 5.5 Celery Workers

**Configuration file**: `backend/tasks.py`

```python
from celery import Celery
from celery.schedules import crontab

app = Celery("aegis", broker=REDIS_URL, backend=REDIS_URL)

app.conf.beat_schedule = {
    "incremental-sync-every-15-minutes": {
        "task": "tasks.incremental_sync",
        "schedule": 900.0,  # 15 minutes
    },
    "calculate-daily-metrics": {
        "task": "tasks.calculate_metrics",
        "schedule": crontab(hour=2, minute=0),  # 2 AM daily
    },
}
```

---

## 6. Database Schema

### 6.1 Entity Relationship Diagram

```
┌─────────────────┐       ┌─────────────────┐
│  organizations  │       │     teams       │
│─────────────────│       │─────────────────│
│ id (PK)         │◄──────│ organization_id │
│ name            │       │ id (PK)         │
│ slug            │       │ name            │
│ settings (JSON) │       │ parent_team_id  │
└─────────────────┘       └────────┬────────┘
        │                          │
        │                          │
        ▼                          ▼
┌─────────────────┐       ┌─────────────────┐
│   developers    │       │team_memberships │
│─────────────────│       │─────────────────│
│ id (PK)         │◄──────│ developer_id    │
│ organization_id │       │ team_id         │
│ email           │       │ role            │
│ github_username │       └─────────────────┘
└────────┬────────┘
         │
         ▼
┌─────────────────┐       ┌─────────────────┐
│ pull_requests   │       │    commits      │
│─────────────────│       │─────────────────│
│ id (PK)         │◄──────│ pull_request_id │
│ repository_id   │       │ id (PK)         │
│ author_id       │       │ sha             │
│ ai_assisted     │       │ ai_generated    │
│ ai_tool_used    │       │ ai_confidence   │
└─────────────────┘       └─────────────────┘
         │
         ▼
┌─────────────────┐       ┌─────────────────┐
│ai_tool_sessions │       │ daily_metrics   │
│─────────────────│       │─────────────────│
│ developer_id    │       │ organization_id │
│ tool            │       │ team_id         │
│ session_date    │       │ metric_date     │
│ lines_generated │       │ pr_throughput   │
│ completions     │       │ dxi_score       │
└─────────────────┘       │ ai_dau/wau      │
                          └─────────────────┘
```

### 6.2 Core Tables

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `organizations` | Multi-tenant root | id, name, slug, settings |
| `teams` | Team hierarchy | id, organization_id, name, parent_team_id |
| `developers` | User profiles | id, email, github_username, role |
| `repositories` | Git repositories | id, external_id, name, url |
| `pull_requests` | PR tracking | id, author_id, state, ai_assisted |
| `commits` | Commit history | id, sha, ai_generated, ai_confidence |
| `ai_tool_sessions` | AI usage tracking | developer_id, tool, session_date |
| `daily_metrics` | Aggregated metrics | metric_date, pr_throughput, dxi_score |
| `surveys` | DXI surveys | id, questions, frequency |
| `survey_responses` | Survey answers | responses, dxi_score |

### 6.3 Indexes

```sql
-- Performance indexes
CREATE INDEX idx_developers_org ON developers(organization_id);
CREATE INDEX idx_pull_requests_created ON pull_requests(created_at);
CREATE INDEX idx_pull_requests_merged ON pull_requests(merged_at);
CREATE INDEX idx_ai_sessions_date ON ai_tool_sessions(session_date);
CREATE INDEX idx_daily_metrics_org_date ON daily_metrics(organization_id, metric_date);
```

---

## 7. API Reference

### 7.1 Authentication

#### Register Organization

```bash
POST /api/v1/auth/register

# Request
{
  "name": "Acme Corp",
  "slug": "acme"
}
# Query param: admin_email=admin@acme.com

# Response
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "organization_id": "abc123",
  "user_id": "xyz789"
}
```

#### Login

```bash
POST /api/v1/auth/login

# Query params: email=user@acme.com&org_slug=acme

# Response
{
  "token": "eyJhbGciOiJIUzI1NiIs..."
}
```

### 7.2 Metrics Endpoints

#### Core 4 Metrics

```bash
GET /api/v1/metrics/core4
Authorization: Bearer <token>

# Query params (optional)
?team_id=xxx
&start_date=2025-01-01
&end_date=2025-01-31

# Response
{
  "speed": {
    "pr_cycle_time_hours": 18.4,
    "pr_throughput": 127,
    "deployment_frequency": 4.2,
    "lead_time_hours": 42.6,
    "true_throughput": 892.5
  },
  "effectiveness": {
    "dxi_score": 74.2,
    "developer_satisfaction": 78.5
  },
  "quality": {
    "change_failure_rate": 4.2,
    "pr_revert_rate": 1.8
  },
  "impact": {
    "feature_development_pct": 62.3
  }
}
```

#### AI Utilization

```bash
GET /api/v1/metrics/ai-utilization
Authorization: Bearer <token>

# Response
{
  "dau": 145,
  "wau": 312,
  "mau": 428,
  "tools_breakdown": {
    "GitHub Copilot": 186,
    "Claude Code": 142,
    "Cursor": 78
  },
  "cohort_distribution": {
    "heavy": 89,
    "moderate": 156,
    "light": 124,
    "none": 59
  },
  "ai_assisted_prs_pct": 34.7,
  "ai_generated_code_pct": 22.4
}
```

#### AI Impact

```bash
GET /api/v1/metrics/ai-impact
Authorization: Bearer <token>

# Response
{
  "time_savings_hours_weekly": 6.8,
  "satisfaction_score": 82.3,
  "productivity_lift_pct": 23.5,
  "before_after_comparison": {
    "heavy_users": {
      "throughput": 12.4,
      "cycle_time": 14.2,
      "dxi": 81.2
    },
    "non_users": {
      "throughput": 8.6,
      "cycle_time": 24.8,
      "dxi": 68.4
    }
  }
}
```

#### DXI Score

```bash
GET /api/v1/metrics/dxi
Authorization: Bearer <token>

# Response
{
  "overall": 74.2,
  "components": {
    "ease_of_delivery": 76.8,
    "code_quality_confidence": 72.4,
    "technical_debt_perception": 68.9,
    "tooling_satisfaction": 78.2,
    "documentation_quality": 71.5
  },
  "trend": [
    {"month": "2025-01", "dxi": 70.2},
    {"month": "2025-02", "dxi": 72.4}
  ],
  "benchmark": 72.0
}
```

### 7.3 CRUD Endpoints

| Resource | GET (list) | GET (single) | POST | PUT | DELETE |
|----------|------------|--------------|------|-----|--------|
| Teams | `/api/v1/teams` | `/api/v1/teams/{id}` | ✅ | ✅ | ✅ |
| Developers | `/api/v1/developers` | `/api/v1/developers/{id}` | ✅ | ✅ | ✅ |
| Integrations | `/api/v1/integrations` | `/api/v1/integrations/{id}` | ✅ | ✅ | ✅ |
| Surveys | `/api/v1/surveys` | `/api/v1/surveys/{id}` | ✅ | ✅ | ✅ |

### 7.4 Reports

```bash
# Executive Summary
GET /api/v1/reports/executive
?start_date=2025-01-01&end_date=2025-01-31

# AI Impact Report
GET /api/v1/reports/ai-impact
?team_id=xxx
```

---

## 8. Frontend Dashboard

### 8.1 Dashboard Views

| View | Path | Description |
|------|------|-------------|
| Overview | `/` | Key metrics at a glance |
| Core 4 Metrics | `/core4` | DORA-aligned engineering metrics |
| AI Utilization | `/ai-utilization` | Tool adoption and usage patterns |
| AI Impact | `/ai-impact` | ROI and productivity analysis |
| DXI Score | `/dxi` | Developer experience tracking |
| Teams | `/teams` | Per-team breakdowns |
| Integrations | `/integrations` | Data source management |

### 8.2 Component Architecture

```
App.jsx
├── Sidebar (Navigation)
├── Header (Filters: date range, team)
└── Main Content
    ├── OverviewDashboard
    │   ├── MetricCard (PR Throughput)
    │   ├── MetricCard (Cycle Time)
    │   ├── MetricCard (DXI Score)
    │   ├── MetricCard (AI Adoption)
    │   ├── ActivityChart (ComposedChart)
    │   ├── AIToolsPieChart
    │   ├── TeamPerformanceTable
    │   └── RecentActivityFeed
    │
    ├── AIUtilizationDashboard
    │   ├── MetricCard (DAU/WAU/MAU)
    │   ├── CohortDistributionChart
    │   ├── AdoptionTrendChart
    │   └── DeveloperUsageTable
    │
    ├── AIImpactDashboard
    │   ├── MetricCard (Time Saved)
    │   ├── BeforeAfterComparisonChart
    │   └── StatHighlights
    │
    ├── DXIDashboard
    │   ├── OverallScoreDisplay
    │   ├── ComponentBreakdown
    │   ├── TrendChart
    │   └── ValueCalculator
    │
    └── IntegrationsDashboard
        ├── ConnectedIntegrationsList
        └── AvailableIntegrationsGrid
```

### 8.3 Key UI Components

```jsx
// MetricCard - Displays a metric with sparkline trend
<MetricCard
  label="PR Throughput"
  subtitle="Pull requests merged"
  value={127}
  change={12.4}
  format="number"
  icon="📊"
  color="indigo"
  trend={sparklineData}
/>

// Badge - Status indicators
<Badge variant="heavy">Heavy User</Badge>
<Badge variant="active">Active</Badge>

// ProgressBar - Progress visualization
<ProgressBar value={75} color="green" height="md" />

// Card - Container component
<Card hover gradient glow>
  {/* Content */}
</Card>
```

### 8.4 Charts (Recharts)

```jsx
// Area Chart with gradient
<ResponsiveContainer width="100%" height={300}>
  <AreaChart data={data}>
    <defs>
      <linearGradient id="gradient" x1="0" y1="0" x2="0" y2="1">
        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
        <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
      </linearGradient>
    </defs>
    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
    <XAxis dataKey="month" stroke="#64748b" />
    <YAxis stroke="#64748b" />
    <Tooltip />
    <Area type="monotone" dataKey="value" stroke="#6366f1" fill="url(#gradient)" />
  </AreaChart>
</ResponsiveContainer>
```

---

## 9. Integrations Setup

### 9.1 GitHub Integration

```bash
# Create via API
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "github",
    "name": "GitHub Enterprise",
    "config": {
      "base_url": "https://api.github.com",
      "token": "ghp_xxxxxxxxxxxx",
      "organizations": ["my-org"]
    }
  }'
```

**Required Permissions**:
- `repo` - Full repository access
- `read:org` - Organization membership
- `read:user` - User profile information

### 9.2 GitLab Integration

```bash
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "gitlab",
    "name": "GitLab SaaS",
    "config": {
      "base_url": "https://gitlab.com/api/v4",
      "token": "glpat-xxxxxxxxxxxx",
      "groups": ["my-group"]
    }
  }'
```

### 9.3 Jira Integration

```bash
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "jira",
    "name": "Jira Cloud",
    "config": {
      "base_url": "https://company.atlassian.net",
      "email": "user@company.com",
      "api_token": "xxxxxxxxxxxx",
      "projects": ["PROJ1", "PROJ2"]
    }
  }'
```

### 9.4 AI Tool Tracking

#### Claude Code CLI

```bash
# Record session via API
curl -X POST http://localhost:8000/api/v1/ai-sessions \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "claude_code",
    "session_date": "2025-01-15",
    "total_duration_minutes": 45,
    "prompts_count": 12,
    "completions_accepted": 8,
    "lines_generated": 156,
    "ide": "vscode"
  }'
```

---

## 10. Background Jobs

### 10.1 Scheduled Tasks

| Task | Schedule | Description |
|------|----------|-------------|
| `incremental_sync` | Every 15 minutes | Sync new PRs/commits from integrations |
| `calculate_metrics` | Daily at 2:00 AM | Aggregate daily metrics |
| `update_cohorts` | Weekly | Recalculate AI usage cohorts |
| `sync_ai_sessions` | Hourly | Import AI tool usage data |

### 10.2 Manual Task Execution

```bash
# Trigger sync for specific integration
curl -X POST http://localhost:8000/api/v1/integrations/{id}/sync \
  -H "Authorization: Bearer <token>"

# Check sync job status
curl http://localhost:8000/api/v1/sync-jobs/{job_id} \
  -H "Authorization: Bearer <token>"
```

### 10.3 Worker Monitoring

```bash
# View worker logs
docker-compose logs -f worker

# View scheduler logs
docker-compose logs -f scheduler

# Check active tasks
docker-compose exec worker celery -A tasks inspect active
```

---

## 11. Monitoring & Observability

### 11.1 Prometheus Metrics

**Available at**: http://localhost:9090

```yaml
# prometheus.yml configuration
scrape_configs:
  - job_name: 'aegis-api'
    static_configs:
      - targets: ['api:8000']
    metrics_path: '/metrics'
```

### 11.2 Grafana Dashboards

**Access**: http://localhost:3001 (admin / aegis_admin)

Pre-configured dashboards:
- AEGIS Overview
- API Performance
- Background Jobs
- Database Metrics

### 11.3 Log Aggregation

```bash
# View all logs
docker-compose logs -f

# Filter by service
docker-compose logs -f api frontend worker

# Export logs
docker-compose logs --no-color > aegis-logs.txt
```

### 11.4 Health Checks

```bash
# API health
curl http://localhost:8000/health
# Response: {"status": "healthy", "timestamp": "2025-01-15T10:30:00Z"}

# Database health
docker-compose exec postgres pg_isready -U aegis -d aegis
# Response: accepting connections

# Redis health
docker-compose exec redis redis-cli ping
# Response: PONG

# All services status
docker-compose ps
```

---

## 12. Security Configuration

### 12.1 JWT Authentication

```python
# Token structure
{
  "user_id": "abc123",
  "org_id": "xyz789",
  "exp": 1705312800,  # Expiration timestamp
  "iat": 1705226400   # Issued at timestamp
}

# Token expiration: 24 hours (configurable)
JWT_EXPIRATION_HOURS = 24
```

### 12.2 CORS Configuration

```python
# In main.py
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://10.41.69.93:3000"  # Intranet access
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 12.3 Environment Security

```bash
# Generate secure secret key
python -c "import secrets; print(secrets.token_hex(32))"

# Generate secure password
openssl rand -base64 24
```

### 12.4 Production Hardening

1. **Change default passwords** in `.env`
2. **Use HTTPS** via reverse proxy (nginx/traefik)
3. **Restrict database access** to internal network
4. **Enable firewall** rules
5. **Regular security updates** for containers

---

## 13. Network & Firewall Setup

### 13.1 Docker Network

```yaml
# docker-compose.yml
networks:
  aegis-network:
    driver: bridge
```

All services communicate via the `aegis-network` bridge network.

### 13.2 Port Mappings

| Service | Internal Port | External Port | Access |
|---------|---------------|---------------|--------|
| Frontend | 80 | 3000 | Public |
| API | 8000 | 8000 | Public |
| Grafana | 3000 | 3001 | Admin |
| Prometheus | 9090 | 9090 | Admin |
| PostgreSQL | 5432 | 5432 | Internal |
| Redis | 6379 | 6379 | Internal |

### 13.3 Intranet Access (macOS)

```bash
# Get local IP
ipconfig getifaddr en0
# Example: 10.41.69.93

# Check firewall status
/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# Allow Docker through firewall
sudo /usr/libexec/ApplicationFirewall/socketfilterfw \
  --add /Applications/Docker.app/Contents/MacOS/Docker
sudo /usr/libexec/ApplicationFirewall/socketfilterfw \
  --unblockapp /Applications/Docker.app/Contents/MacOS/Docker
```

### 13.4 Intranet Access (Linux)

```bash
# UFW
sudo ufw allow 3000/tcp  # Frontend
sudo ufw allow 8000/tcp  # API
sudo ufw allow 3001/tcp  # Grafana

# iptables
sudo iptables -A INPUT -p tcp --dport 3000 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 8000 -j ACCEPT
```

### 13.5 Access URLs

| Service | Local | Intranet (example) |
|---------|-------|-------------------|
| Dashboard | http://localhost:3000 | http://10.41.69.93:3000 |
| API | http://localhost:8000 | http://10.41.69.93:8000 |
| API Docs | http://localhost:8000/docs | http://10.41.69.93:8000/docs |
| Grafana | http://localhost:3001 | http://10.41.69.93:3001 |
| Prometheus | http://localhost:9090 | http://10.41.69.93:9090 |

---

## 14. Troubleshooting Guide

### 14.1 Common Issues

#### Services Won't Start

```bash
# Check logs
docker-compose logs -f

# Check for port conflicts
lsof -i :3000
lsof -i :8000

# Reset and restart
docker-compose down
docker-compose up -d
```

#### Database Connection Errors

```bash
# Check PostgreSQL status
docker-compose exec postgres pg_isready -U aegis -d aegis

# View database logs
docker-compose logs postgres

# Connect manually
docker-compose exec postgres psql -U aegis -d aegis
```

#### Frontend Not Loading Styles

```bash
# Verify PostCSS config exists
cat frontend/postcss.config.js

# Rebuild frontend
docker-compose up -d --build frontend

# Clear browser cache
# Mac: Cmd+Shift+R
# Windows/Linux: Ctrl+Shift+R
```

#### Celery Workers Not Processing

```bash
# Check worker status
docker-compose logs worker

# Check Redis connectivity
docker-compose exec redis redis-cli ping

# Restart workers
docker-compose restart worker scheduler
```

#### Cannot Access from Network

```bash
# Check port bindings
docker-compose ps
# Should show 0.0.0.0:PORT->PORT

# Check firewall
/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# Test local access first
curl http://localhost:3000
curl http://localhost:8000/health
```

### 14.2 Debug Commands

```bash
# API health check
curl http://localhost:8000/health

# Database table count
docker-compose exec postgres psql -U aegis -d aegis -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"

# Redis connectivity
docker-compose exec redis redis-cli ping

# View running containers
docker-compose ps

# View container resource usage
docker stats

# Inspect network
docker network inspect aegis_aegis-network
```

### 14.3 Reset Procedures

```bash
# Soft reset (keep data)
docker-compose down
docker-compose up -d

# Hard reset (delete data)
docker-compose down -v
docker-compose up -d

# Full rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

## 15. Maintenance & Operations

### 15.1 Backup Procedures

```bash
# Backup database
docker-compose exec postgres pg_dump -U aegis aegis > backup_$(date +%Y%m%d).sql

# Backup volumes
docker run --rm -v aegis_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz /data

# Restore database
cat backup_20250115.sql | docker-compose exec -T postgres psql -U aegis aegis
```

### 15.2 Updates

```bash
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build

# Check for updates
docker-compose images
```

### 15.3 Scaling

```bash
# Scale workers
docker-compose up -d --scale worker=3

# Scale with resource limits
docker-compose up -d --scale worker=3 --compatibility
```

### 15.4 Log Rotation

```yaml
# docker-compose.yml logging config
services:
  api:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

---

## 16. Appendix

### 16.1 Environment Variables Reference

| Variable | Service | Default | Description |
|----------|---------|---------|-------------|
| `DB_PASSWORD` | PostgreSQL | `aegis_secret` | Database password |
| `SECRET_KEY` | API | Auto-generated | JWT signing key |
| `GRAFANA_PASSWORD` | Grafana | `aegis_admin` | Admin password |
| `CORS_ORIGINS` | API | `localhost:3000,5173` | Allowed origins |
| `LOG_LEVEL` | API | `INFO` | Log verbosity |
| `REDIS_URL` | Worker | `redis://redis:6379/0` | Redis connection |
| `DATABASE_URL` | API | PostgreSQL URL | Database connection |

### 16.2 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/auth/register` | Register organization |
| POST | `/api/v1/auth/login` | User login |
| GET | `/api/v1/metrics/core4` | Core 4 metrics |
| GET | `/api/v1/metrics/ai-utilization` | AI usage stats |
| GET | `/api/v1/metrics/ai-impact` | AI impact analysis |
| GET | `/api/v1/metrics/dxi` | DXI score |
| GET | `/api/v1/teams` | List teams |
| POST | `/api/v1/teams` | Create team |
| GET | `/api/v1/integrations` | List integrations |
| POST | `/api/v1/integrations` | Add integration |
| POST | `/api/v1/integrations/{id}/sync` | Trigger sync |
| POST | `/api/v1/ai-sessions` | Record AI session |
| GET | `/api/v1/reports/executive` | Executive report |
| GET | `/api/v1/reports/ai-impact` | AI impact report |

### 16.3 Database Tables

| Table | Records | Description |
|-------|---------|-------------|
| organizations | Multi-tenant | Root tenant entities |
| teams | Per-org | Team hierarchy |
| developers | Per-org | User profiles |
| team_memberships | Per-team | Team membership |
| integrations | Per-org | Data source configs |
| repositories | Per-org | Git repositories |
| pull_requests | Per-repo | PR tracking |
| commits | Per-repo | Commit history |
| code_reviews | Per-PR | Review tracking |
| pipeline_runs | Per-repo | CI/CD runs |
| deployments | Per-repo | Deployment tracking |
| issues | Per-org | Issue tracking |
| ai_tool_sessions | Per-dev | AI usage tracking |
| ai_usage_cohorts | Per-dev | Usage cohorts |
| surveys | Per-org | DXI surveys |
| survey_responses | Per-survey | Survey answers |
| daily_metrics | Per-org/team | Aggregated metrics |
| weekly_metrics | Per-org/team | Weekly rollups |
| developer_metrics | Per-dev | Individual metrics |
| reports | Per-org | Report configs |
| report_exports | Per-report | Export jobs |
| audit_log | Per-org | Activity log |
| sync_jobs | Per-integration | Sync job tracking |

### 16.4 File Structure

```
aegis/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── tasks.py               # Celery tasks
│   ├── schema_postgres.sql    # PostgreSQL schema
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile
├── frontend/
│   ├── App.jsx                # React application
│   ├── main.jsx               # Entry point
│   ├── index.html             # HTML template
│   ├── index.css              # Tailwind CSS
│   ├── vite.config.js         # Vite configuration
│   ├── tailwind.config.js     # Tailwind configuration
│   ├── postcss.config.js      # PostCSS configuration
│   ├── package.json           # Node dependencies
│   ├── nginx.conf             # Nginx configuration
│   └── Dockerfile
├── config/
│   ├── prometheus.yml         # Prometheus config
│   └── grafana/
│       └── provisioning/
│           ├── datasources/
│           │   └── datasources.yml
│           └── dashboards/
│               └── dashboards.yml
├── docs/
│   └── E2E_DOCUMENTATION.md   # This document
├── docker-compose.yml         # Docker orchestration
├── .env.example              # Environment template
└── README.md                 # Project readme
```

---

## Document Information

- **Document**: AEGIS End-to-End Documentation
- **Version**: 1.0.0
- **Created**: December 2024
- **Author**: AEGIS Development Team

---

**AEGIS** - AI Engineering Governance & Intelligence System

*Self-hosted engineering intelligence for the modern development team.*
