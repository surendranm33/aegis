# AEGIS - AI Engineering Governance & Intelligence System

## Executive Summary

AEGIS is a self-hosted, open-source alternative to DX (getdx.com) for measuring developer productivity, AI coding assistant impact, and engineering team effectiveness.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              AEGIS PLATFORM                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                        PRESENTATION LAYER                            │   │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐  │   │
│  │  │  Executive   │ │    Team      │ │  AI Impact   │ │  Developer │  │   │
│  │  │  Dashboard   │ │  Analytics   │ │   Reports    │ │   Portal   │  │   │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│                                    ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                          API GATEWAY                                 │   │
│  │              FastAPI + JWT Auth + Rate Limiting                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│         ┌──────────────────────────┼──────────────────────────┐            │
│         ▼                          ▼                          ▼            │
│  ┌─────────────┐          ┌─────────────┐          ┌─────────────┐        │
│  │  Analytics  │          │   Metrics   │          │   Survey    │        │
│  │   Engine    │          │  Calculator │          │   Engine    │        │
│  └─────────────┘          └─────────────┘          └─────────────┘        │
│         │                          │                          │            │
│         └──────────────────────────┼──────────────────────────┘            │
│                                    ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         DATA LAYER                                   │   │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐  │   │
│  │  │  PostgreSQL  │ │    Redis     │ │  TimescaleDB │ │    S3/     │  │   │
│  │  │  (Primary)   │ │   (Cache)    │ │  (Metrics)   │ │   MinIO    │  │   │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    ▲                                        │
│         ┌──────────────────────────┼──────────────────────────┐            │
│         │                          │                          │            │
│  ┌─────────────┐          ┌─────────────┐          ┌─────────────┐        │
│  │   GitHub    │          │    Jira     │          │ Claude Code │        │
│  │  Collector  │          │  Collector  │          │  Collector  │        │
│  └─────────────┘          └─────────────┘          └─────────────┘        │
│         │                          │                          │            │
│  ┌─────────────┐          ┌─────────────┐          ┌─────────────┐        │
│  │   GitLab    │          │   Linear    │          │   Copilot   │        │
│  │  Collector  │          │  Collector  │          │  Collector  │        │
│  └─────────────┘          └─────────────┘          └─────────────┘        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Core Metrics Framework

### AEGIS Core 4 (Equivalent to DX Core 4)

| Dimension | Metrics | Data Sources |
|-----------|---------|--------------|
| **Speed** | PR Cycle Time, Lead Time, Deployment Frequency | GitHub/GitLab, CI/CD |
| **Effectiveness** | Developer Experience Index (DXI), Time Savings | Surveys, Activity Logs |
| **Quality** | Change Failure Rate, PR Revert Rate, Bug Density | GitHub/GitLab, Jira |
| **Impact** | Feature Dev %, Business Outcomes, OKR Alignment | Jira, Surveys, Custom |

### AI Measurement Metrics

| Category | Metrics |
|----------|---------|
| **Utilization** | DAU/WAU/MAU per AI tool, AI-assisted PR %, AI-generated code % |
| **Impact** | Time savings (hrs/week), Satisfaction scores, Productivity lift |
| **ROI** | Cost per developer, Value generated, Payback period |

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15+ (SQLite for development)
- **Cache**: Redis 7+
- **Time-series**: TimescaleDB extension
- **Task Queue**: Celery + Redis
- **Auth**: JWT + OAuth2 (GitHub, GitLab, Okta)

### Frontend
- **Framework**: React 18+ with TypeScript
- **State**: Zustand
- **Charts**: Recharts + D3.js
- **Styling**: Tailwind CSS
- **Build**: Vite

### Infrastructure
- **Container**: Docker + Docker Compose
- **Orchestration**: Kubernetes (optional)
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack or Loki

## Database Schema

See `schema.sql` for complete database definition.

## API Endpoints

### Authentication
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/oauth/{provider}`

### Metrics
- `GET /api/v1/metrics/core4`
- `GET /api/v1/metrics/ai-utilization`
- `GET /api/v1/metrics/ai-impact`
- `GET /api/v1/metrics/dxi`
- `GET /api/v1/metrics/trends`

### Teams
- `GET /api/v1/teams`
- `GET /api/v1/teams/{id}/metrics`
- `GET /api/v1/teams/{id}/developers`

### Surveys
- `GET /api/v1/surveys`
- `POST /api/v1/surveys`
- `GET /api/v1/surveys/{id}/responses`

### Reports
- `GET /api/v1/reports/executive`
- `GET /api/v1/reports/ai-impact`
- `GET /api/v1/reports/team/{id}`
- `POST /api/v1/reports/export`

### Integrations
- `GET /api/v1/integrations`
- `POST /api/v1/integrations/{provider}/connect`
- `DELETE /api/v1/integrations/{provider}/disconnect`
- `POST /api/v1/integrations/{provider}/sync`

## Deployment Options

### Docker Compose (Recommended for < 100 developers)
```bash
docker-compose up -d
```

### Kubernetes (Enterprise scale)
```bash
helm install aegis ./charts/aegis
```

### Single Binary (Development/Small teams)
```bash
./aegis serve --port 8080
```

## License

Apache 2.0 - Free for commercial use, self-hosted, no vendor lock-in.
