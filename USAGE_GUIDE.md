# AEGIS Usage Guide

## What is AEGIS?

**AEGIS (AI Engineering Governance & Intelligence System)** is a self-hosted, open-source platform for measuring developer productivity, AI coding assistant impact, and engineering team effectiveness. Think of it as a free alternative to DX (getdx.com) that you fully own and control.

---

## Quick Start (5 Minutes)

### Prerequisites

- Docker & Docker Compose installed
- Git installed
- 4GB+ RAM available

### Step 1: Deploy

```bash
cd /Users/manoharans/Downloads/aegis

# Make deploy script executable
chmod +x scripts/deploy.sh

# Deploy all services
./scripts/deploy.sh deploy
```

### Step 2: Access the Dashboard

Once deployment completes, open your browser:

| Service | URL | Purpose |
|---------|-----|---------|
| **Dashboard** | http://localhost:3000 | Main UI |
| **API Docs** | http://localhost:8000/docs | Swagger API |
| **Grafana** | http://localhost:3001 | Monitoring |

### Step 3: Register Your Organization

1. Open http://localhost:3000
2. Click "Register"
3. Enter your organization name, email, and password
4. Login with your credentials

---

## Core Features

### 1. Core 4 Metrics

Track the four key dimensions of engineering performance:

| Dimension | What It Measures |
|-----------|-----------------|
| **Speed** | PR Cycle Time, Deployment Frequency, Lead Time |
| **Effectiveness** | DXI Score, Developer Satisfaction |
| **Quality** | Change Failure Rate, PR Revert Rate |
| **Impact** | Feature Development %, Business Outcomes |

### 2. AI Utilization Tracking

Monitor how your team uses AI coding assistants:

- **DAU/WAU/MAU**: Daily/Weekly/Monthly active users
- **AI-assisted PR %**: Percentage of PRs with AI involvement
- **Usage Cohorts**: Heavy (15+ days), Moderate (6-14), Light (1-5), None

### 3. AI Impact Analysis

Measure the ROI of AI tools:

- Time savings (hours/week per developer)
- Productivity lift percentage
- Cost per developer vs value generated

### 4. Developer Experience Index (DXI)

Survey-based developer satisfaction tracking with actionable insights.

---

## Setting Up Integrations

### GitHub Integration

1. Navigate to **Integrations** in the dashboard
2. Click **Add Integration**
3. Select **GitHub**
4. Enter your GitHub Personal Access Token (with `repo` scope)
5. Enter your GitHub organization name
6. Click **Save & Test**

**Via Environment Variables:**

```bash
# Add to your .env file
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
GITHUB_ORG=your-organization
```

### GitLab Integration

```bash
GITLAB_URL=https://gitlab.com  # or your self-hosted URL
GITLAB_TOKEN=glpat-xxxxxxxxxxxx
```

### Gerrit Integration

For Gerrit code review systems:

1. Navigate to **Integrations** in the dashboard
2. Click **Add Integration**
3. Select **Gerrit**
4. Enter configuration:
   - **URL**: Your Gerrit server URL (e.g., `https://gerrit.mycompany.com`)
   - **Username**: Your Gerrit username
   - **HTTP Password**: Generate from Gerrit Settings > HTTP Credentials
   - **Projects** (optional): Comma-separated list of projects to track

**Via API:**

```bash
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "gerrit",
    "name": "My Gerrit",
    "config": {
      "url": "https://gerrit.mycompany.com",
      "username": "your-username",
      "http_password": "your-http-password",
      "projects": ["project1", "project2"]
    }
  }'
```

### Gitolite Integration

For Gitolite-managed Git repositories:

1. Navigate to **Integrations** in the dashboard
2. Click **Add Integration**
3. Select **Gitolite**
4. Enter configuration:
   - **SSH Host**: Gitolite server hostname
   - **SSH User**: Usually `git` or `gitolite`
   - **SSH Key Path**: Path to your SSH private key
   - **Admin Repo Path** (optional): Path to gitolite-admin repo for repository discovery

**Via API:**

```bash
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "gitolite",
    "name": "My Gitolite",
    "config": {
      "ssh_host": "git.mycompany.com",
      "ssh_user": "git",
      "ssh_key_path": "/path/to/private/key",
      "admin_repo_path": "/var/lib/gitolite/repositories/gitolite-admin.git"
    }
  }'
```

**Note:** Ensure the SSH key has read access to the repositories you want to track.

### Jira Integration

```bash
JIRA_URL=https://your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your-jira-api-token
```

### Claude Code Integration

AEGIS automatically detects Claude Code usage by parsing CLI logs. No additional configuration needed if developers use Claude Code on their machines.

---

## Dashboard Views

### Overview Dashboard

Quick snapshot of all key metrics:
- Total developers and teams
- AI adoption rate
- PR throughput trends
- DXI score summary

### Core 4 Metrics

Detailed breakdown of DORA-aligned metrics:
- PR cycle time distribution
- Deployment frequency chart
- Change failure rate tracking
- Lead time trends

### AI Utilization

AI tool adoption analysis:
- Usage by tool (Claude Code, Copilot, Cursor)
- Cohort distribution pie chart
- Adoption trends over time
- Per-team AI usage comparison

### AI Impact

ROI and productivity analysis:
- Time saved per week
- Lines of code generated
- Satisfaction scores
- Cost-benefit analysis

### Teams

Per-team analytics:
- Team performance comparison
- Individual team deep-dives
- Cross-team benchmarking

### Developer Portal

Individual developer metrics (aggregated, privacy-respecting).

---

## API Usage Examples

### Authentication

```bash
# Register a new organization
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Company",
    "email": "admin@mycompany.com",
    "password": "securepassword123"
  }'

# Login and get JWT token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@mycompany.com",
    "password": "securepassword123"
  }'
```

### Fetch Core 4 Metrics

```bash
curl -X GET http://localhost:8000/api/v1/metrics/core4 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

Response:
```json
{
  "speed": {
    "pr_cycle_time_hours": 24.5,
    "deployment_frequency_per_week": 12,
    "lead_time_hours": 48
  },
  "effectiveness": {
    "dxi_score": 78,
    "developer_satisfaction": 4.2
  },
  "quality": {
    "change_failure_rate": 0.05,
    "pr_revert_rate": 0.02
  },
  "impact": {
    "feature_development_pct": 65
  }
}
```

### Fetch AI Utilization

```bash
curl -X GET http://localhost:8000/api/v1/metrics/ai-utilization \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### Record an AI Session

```bash
curl -X POST http://localhost:8000/api/v1/ai-sessions \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_id": "dev-123",
    "tool": "claude_code",
    "session_date": "2025-01-15",
    "prompts": 25,
    "completions": 23,
    "lines_generated": 450,
    "time_saved_minutes": 60
  }'
```

### Create a Team

```bash
curl -X POST http://localhost:8000/api/v1/teams \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Platform Team",
    "description": "Core platform infrastructure"
  }'
```

### Trigger Integration Sync

```bash
curl -X POST http://localhost:8000/api/v1/integrations/{integration_id}/sync \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## Common Operations

### View Logs

```bash
# All services
./scripts/deploy.sh logs

# Specific service
docker-compose logs -f api
docker-compose logs -f worker
```

### Check Status

```bash
./scripts/deploy.sh status
```

### Restart Services

```bash
./scripts/deploy.sh restart
```

### Stop Everything

```bash
./scripts/deploy.sh stop
```

### Update to Latest

```bash
./scripts/deploy.sh update
```

### Backup Database

```bash
docker-compose exec postgres pg_dump -U aegis aegis > backup_$(date +%Y%m%d).sql
```

### Scale Workers

```bash
docker-compose up -d --scale worker=3
```

---

## Background Jobs

AEGIS automatically runs these scheduled tasks:

| Task | Schedule | Purpose |
|------|----------|---------|
| `incremental_sync` | Every 15 min | Sync new PRs/commits from integrations |
| `sync_ai_sessions` | Hourly | Import AI tool usage data |
| `calculate_metrics` | Daily 2:00 AM | Aggregate daily metrics |
| `update_cohorts` | Weekly | Recalculate AI usage cohorts |

---

## Configuration Reference

### Required Environment Variables

```bash
# Security (MUST change from defaults!)
SECRET_KEY=your-256-bit-secret-key-here
DB_PASSWORD=secure-database-password
GRAFANA_PASSWORD=grafana-admin-password
```

### Optional Environment Variables

```bash
# Ports
API_PORT=8000
FRONTEND_PORT=3000
GRAFANA_PORT=3001

# Database
DB_HOST=postgres
DB_PORT=5432
DB_NAME=aegis
DB_USER=aegis

# Redis
REDIS_URL=redis://redis:6379/0

# Integrations (add as needed)
GITHUB_TOKEN=ghp_xxxxx
GITHUB_ORG=your-org
GITLAB_URL=https://gitlab.com
GITLAB_TOKEN=glpat-xxxxx
JIRA_URL=https://company.atlassian.net
JIRA_EMAIL=email@company.com
JIRA_API_TOKEN=your-token
```

---

## Troubleshooting

### Services Won't Start

```bash
# Check Docker is running
docker info

# Check for port conflicts
lsof -i :3000
lsof -i :8000

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

### Database Connection Issues

```bash
# Check postgres is healthy
docker-compose ps postgres

# View postgres logs
docker-compose logs postgres
```

### API Returns 401

Your JWT token may have expired. Tokens expire after 24 hours. Login again to get a fresh token.

### Integration Sync Fails

1. Check your API tokens are valid
2. Verify network connectivity to GitHub/GitLab/Jira
3. Check worker logs: `docker-compose logs worker`

### Health Check

```bash
curl http://localhost:8000/health
# Should return: {"status": "healthy", ...}
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     AEGIS Architecture                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   ┌──────────┐     ┌──────────┐     ┌──────────────────┐   │
│   │ Frontend │────▶│   API    │────▶│    PostgreSQL    │   │
│   │ (React)  │     │ (FastAPI)│     │    (Database)    │   │
│   │ :3000    │     │  :8000   │     │     :5432        │   │
│   └──────────┘     └────┬─────┘     └──────────────────┘   │
│                         │                                    │
│                         ▼                                    │
│                    ┌──────────┐     ┌──────────────────┐   │
│                    │  Redis   │◀───▶│  Celery Workers  │   │
│                    │  :6379   │     │  (Background)    │   │
│                    └──────────┘     └──────────────────┘   │
│                                                              │
│   ┌──────────┐     ┌──────────┐                             │
│   │Prometheus│────▶│ Grafana  │                             │
│   │  :9090   │     │  :3001   │                             │
│   └──────────┘     └──────────┘                             │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Support

- **Issues**: Report bugs via GitHub Issues
- **Documentation**: See `docs/` folder for detailed architecture docs
- **API Reference**: http://localhost:8000/docs (Swagger UI)

---

## License

Apache 2.0 - Free for commercial use, self-hosted, no vendor lock-in.
