# 🛡️ AEGIS

## AI Engineering Governance & Intelligence System

A self-hosted, open-source alternative to DX (getdx.com) for measuring developer productivity, AI coding assistant impact, and engineering team effectiveness.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](docker-compose.yml)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg)](backend/requirements.txt)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](frontend/package.json)

---

## 🎯 Overview

AEGIS provides enterprise-grade engineering intelligence without the SaaS pricing. Track developer productivity, measure AI tool impact, and make data-driven decisions about your engineering organization.

### Key Features

| Feature | Description |
|---------|-------------|
| **Core 4 Metrics** | Speed, Effectiveness, Quality, Impact - based on DORA, SPACE, and DevEx research |
| **AI Utilization Tracking** | DAU/WAU/MAU, tool adoption, usage cohorts (heavy/moderate/light/none) |
| **AI Impact Analysis** | Time savings, productivity lift, before/after comparisons |
| **Developer Experience Index (DXI)** | Composite measure of engineering effectiveness with ROI calculator |
| **TrueThroughput™** | Complexity-weighted PR metrics for accurate output measurement |
| **Multi-Source Integrations** | GitHub, GitLab, Gerrit, Gitolite, Jira, Linear, Claude Code, Copilot, Cursor |
| **Team & Developer Analytics** | Drill down by team, cohort, or individual |
| **Executive Dashboards** | Real-time KPIs for engineering leadership |

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### One-Command Deploy

```bash
# Clone the repository
git clone https://github.com/your-org/aegis.git
cd aegis

# Start all services
docker-compose up -d

# Access the dashboard
open http://localhost:3000
```

### Default Credentials

| Service | URL | Username | Password |
|---------|-----|----------|----------|
| AEGIS Dashboard | http://localhost:3000 | admin@example.com | (set during registration) |
| API Documentation | http://localhost:8000/docs | - | - |
| Grafana | http://localhost:3001 | admin | aegis_admin |
| Prometheus | http://localhost:9090 | - | - |

---

## 📊 Metrics Framework

### AEGIS Core 4 (DX Core 4 Equivalent)

```
┌─────────────────────────────────────────────────────────────────┐
│                        AEGIS CORE 4                             │
├────────────────┬────────────────┬────────────────┬──────────────┤
│     SPEED      │  EFFECTIVENESS │    QUALITY     │   IMPACT     │
├────────────────┼────────────────┼────────────────┼──────────────┤
│ PR Throughput  │ DXI Score      │ Change Failure │ Feature Dev  │
│ Cycle Time     │ Dev Satisfaction│ Rate          │ Time %       │
│ Deploy Freq    │ Time Savings   │ PR Revert Rate │ Business     │
│ Lead Time      │                │                │ Outcomes     │
│ TrueThroughput │                │                │              │
└────────────────┴────────────────┴────────────────┴──────────────┘
```

### AI Measurement Framework

| Dimension | Metrics | Purpose |
|-----------|---------|---------|
| **Utilization** | DAU/WAU/MAU, AI-assisted PRs %, AI-generated code % | Track adoption breadth & depth |
| **Impact** | Time savings, satisfaction, productivity lift | Measure productivity gains |
| **ROI** | Cost per developer, value generated, payback period | Optimize investments |

### Usage Cohorts

| Cohort | Definition | Typical Characteristics |
|--------|------------|------------------------|
| **Heavy** | Daily AI usage, 15+ active days/month | Power users, champions |
| **Moderate** | Regular usage, 6-14 active days/month | Consistent adopters |
| **Light** | Occasional usage, 1-5 active days/month | Experimenting |
| **None** | No AI tool usage detected | Potential for enablement |

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Security
SECRET_KEY=your-secure-secret-key-here
DB_PASSWORD=your-database-password

# Grafana
GRAFANA_PASSWORD=your-grafana-password

# GitHub Integration
GITHUB_TOKEN=ghp_xxxxxxxxxxxx
GITHUB_ORG=your-org

# Jira Integration
JIRA_URL=https://your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your-jira-token

# Claude Code Telemetry (optional)
CLAUDE_TELEMETRY_ENDPOINT=http://your-telemetry-server:8080
```

### Integration Setup

#### GitHub

1. Create a GitHub App or Personal Access Token with repo read permissions
2. Add to AEGIS via Settings → Integrations → GitHub
3. Select repositories to track

#### Jira

1. Generate an API token from Atlassian
2. Configure your Jira URL and credentials
3. Select projects to sync

#### Gerrit

1. Generate HTTP credentials from Gerrit Settings
2. Add to AEGIS via Settings → Integrations → Gerrit
3. Configure URL, username, and HTTP password
4. Select projects to track

#### Gitolite

1. Ensure SSH key has read access to repositories
2. Add to AEGIS via Settings → Integrations → Gitolite
3. Configure SSH host, user, and key path
4. Specify repositories to track

#### Claude Code CLI

AEGIS can track Claude Code usage via:

1. **Log File Ingestion**: Point to local `~/.claude/logs/` directory
2. **Telemetry Endpoint**: Configure Claude Code to send usage data to AEGIS

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         AEGIS PLATFORM                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   PRESENTATION LAYER                     │   │
│  │  React 18 + Recharts + Tailwind CSS + Zustand           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                      API LAYER                           │   │
│  │  FastAPI + JWT Auth + Rate Limiting + OpenAPI           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │ Analytics │  │ Metrics  │  │  Survey  │  │  Collectors  │   │
│  │  Engine   │  │Calculator│  │  Engine  │  │   (Celery)   │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │
│                              │                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                     │
│  │PostgreSQL│  │  Redis   │  │Prometheus│                     │
│  │ (Primary)│  │ (Cache)  │  │(Metrics) │                     │
│  └──────────┘  └──────────┘  └──────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
aegis/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── schema.sql           # Database schema
│   ├── requirements.txt     # Python dependencies
│   └── Dockerfile
├── frontend/
│   ├── App.jsx              # React application
│   ├── package.json         # Node dependencies
│   ├── tailwind.config.js   # Tailwind configuration
│   └── Dockerfile
├── collectors/
│   └── collectors.py        # Data collectors (GitHub, GitLab, Jira, etc.)
├── config/
│   ├── prometheus.yml       # Prometheus configuration
│   └── grafana/             # Grafana dashboards
├── docs/
│   └── ARCHITECTURE.md      # Detailed architecture docs
├── docker-compose.yml       # Docker orchestration
└── README.md
```

---

## 📈 API Reference

### Authentication

```bash
# Register organization
POST /api/v1/auth/register
{
  "name": "Acme Corp",
  "slug": "acme",
  "admin_email": "admin@acme.com"
}

# Login
POST /api/v1/auth/login
{
  "email": "admin@acme.com",
  "org_slug": "acme"
}
```

### Metrics

```bash
# Get Core 4 metrics
GET /api/v1/metrics/core4?team_id=xxx&start_date=2025-01-01&end_date=2025-01-31

# Get AI utilization
GET /api/v1/metrics/ai-utilization?team_id=xxx

# Get AI impact
GET /api/v1/metrics/ai-impact?compare_cohorts=true

# Get DXI score
GET /api/v1/metrics/dxi?team_id=xxx
```

### Reports

```bash
# Executive summary
GET /api/v1/reports/executive?start_date=2025-01-01&end_date=2025-01-31

# AI impact report
GET /api/v1/reports/ai-impact?team_id=xxx
```

Full API documentation available at `http://localhost:8000/docs`

---

## 🔄 Data Sync

### Manual Sync

```bash
# Sync all integrations
curl -X POST http://localhost:8000/api/v1/sync/all

# Sync specific integration
curl -X POST http://localhost:8000/api/v1/integrations/{id}/sync
```

### Scheduled Sync

Celery Beat handles automatic synchronization:

| Schedule | Task |
|----------|------|
| Every 15 minutes | Incremental sync (PRs, commits) |
| Every hour | AI tool sessions |
| Daily at 2 AM | Full metrics calculation |
| Weekly | AI cohort updates |

---

## 🧪 Development

### Local Development

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
pytest --cov=. --cov-report=html

# Frontend tests
cd frontend
npm test
```

---

## 📊 Comparison with DX

| Feature | DX | AEGIS |
|---------|-----|-------|
| Core 4 Metrics | ✅ | ✅ |
| AI Utilization | ✅ | ✅ |
| AI Impact Analysis | ✅ | ✅ |
| DXI Score | ✅ | ✅ |
| TrueThroughput | ✅ | ✅ |
| Usage Cohorts | ✅ | ✅ |
| Before/After Comparison | ✅ | ✅ |
| Survey Engine | ✅ | ✅ |
| GitHub Integration | ✅ | ✅ |
| GitLab Integration | ✅ | ✅ |
| Jira Integration | ✅ | ✅ |
| Claude Code Tracking | ✅ | ✅ |
| Self-Hosted | ❌ | ✅ |
| Open Source | ❌ | ✅ |
| No Per-Seat Pricing | ❌ | ✅ |
| Full Data Ownership | ❌ | ✅ |

---

## 🛡️ Security

- JWT-based authentication
- Role-based access control (RBAC)
- Encrypted credentials storage
- No individual developer tracking (aggregate only by default)
- SOC 2 Type II compliant architecture
- GDPR-ready data handling

---

## 📄 License

Apache 2.0 - Free for commercial use, self-hosted, no vendor lock-in.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📞 Support

- **Documentation**: [docs/](./docs/)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

---

## 🙏 Acknowledgments

Built with insights from:
- [DX Research](https://getdx.com/research/)
- [DORA Metrics](https://dora.dev/)
- [SPACE Framework](https://queue.acm.org/detail.cfm?id=3454124)
- [DevEx Research](https://queue.acm.org/detail.cfm?id=3595878)

---

**AEGIS** - *Engineering Intelligence, Self-Hosted*

Built by Engineers, for Engineers 🚀
