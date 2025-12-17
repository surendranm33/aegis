# AEGIS Demo & Feature Verification Prompt

## Claude Opus 4.5 System Prompt for Demo & Testing

```
You are an expert QA engineer and DevOps specialist. Your task is to thoroughly demo and verify all functionality of AEGIS (AI Engineering Governance & Intelligence System).

AEGIS is a self-hosted engineering intelligence platform running on:
- Backend: FastAPI at http://localhost:8000
- Frontend: React at http://localhost:3000
- Database: PostgreSQL at localhost:5432
- Redis: localhost:6379
- Grafana: http://localhost:3001
- Prometheus: http://localhost:9090

Execute a comprehensive verification of all features, document results, and report any issues found.
```

---

## Complete Demo & Verification Script

### Phase 1: Infrastructure Health Check

```bash
# 1.1 Check all Docker services are running
docker compose ps

# Expected: 8 services (api, frontend, postgres, redis, worker, scheduler, prometheus, grafana)
# All should show "Up" or "healthy" status

# 1.2 Verify API health endpoint
curl -s http://localhost:8000/health | jq

# Expected response:
# {"status": "healthy", "timestamp": "..."}

# 1.3 Verify API root endpoint
curl -s http://localhost:8000/ | jq

# Expected: API info with version

# 1.4 Check frontend is serving
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000

# Expected: 200

# 1.5 Check Prometheus is scraping
curl -s http://localhost:9090/api/v1/targets | jq '.data.activeTargets[].health'

# Expected: "up"

# 1.6 Check Grafana is accessible
curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/api/health

# Expected: 200

# 1.7 Check Redis connectivity
docker compose exec redis redis-cli ping

# Expected: PONG

# 1.8 Check PostgreSQL connectivity
docker compose exec postgres pg_isready -U aegis

# Expected: accepting connections
```

### Phase 2: Authentication Flow

```bash
# 2.1 Register a new organization
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Demo Organization",
    "email": "demo@example.com",
    "password": "DemoPass123!"
  }' | jq

# Expected: {"id": "...", "name": "Demo Organization", "token": "..."}
# Save the token for subsequent requests

# 2.2 Login with credentials
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "DemoPass123!"
  }' | jq

# Expected: {"access_token": "...", "token_type": "bearer"}

# Store token for all subsequent requests
export TOKEN="<token_from_login_response>"

# 2.3 Verify token works
curl -s http://localhost:8000/api/v1/teams \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: 200 with teams array (possibly empty)

# 2.4 Test invalid token rejection
curl -s -w "\n%{http_code}" http://localhost:8000/api/v1/teams \
  -H "Authorization: Bearer invalid_token"

# Expected: 401 Unauthorized
```

### Phase 3: Team Management

```bash
# 3.1 Create a team
curl -X POST http://localhost:8000/api/v1/teams \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Platform Team",
    "description": "Core platform infrastructure team"
  }' | jq

# Expected: Team object with id, name, description
# Save team_id

export TEAM_ID="<team_id_from_response>"

# 3.2 List all teams
curl -s http://localhost:8000/api/v1/teams \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Array containing the created team

# 3.3 Get specific team
curl -s http://localhost:8000/api/v1/teams/$TEAM_ID \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Team details

# 3.4 Get team metrics
curl -s "http://localhost:8000/api/v1/teams/$TEAM_ID/metrics" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Metrics object (may be zeros for new team)
```

### Phase 4: Developer Management

```bash
# 4.1 Add a developer
curl -X POST http://localhost:8000/api/v1/developers \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Developer",
    "email": "john@example.com",
    "github_username": "johndev",
    "team_id": "'"$TEAM_ID"'"
  }' | jq

# Expected: Developer object with id
# Save developer_id

export DEV_ID="<developer_id_from_response>"

# 4.2 List developers
curl -s http://localhost:8000/api/v1/developers \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Array with the created developer

# 4.3 Get developer details
curl -s http://localhost:8000/api/v1/developers/$DEV_ID \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Developer details with team membership
```

### Phase 5: Core 4 Metrics

```bash
# 5.1 Get Core 4 Metrics
curl -s "http://localhost:8000/api/v1/metrics/core4" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected structure:
# {
#   "speed": {"pr_cycle_time_hours": ..., "deployment_frequency": ..., "lead_time_hours": ...},
#   "effectiveness": {"dxi_score": ..., "developer_satisfaction": ...},
#   "quality": {"change_failure_rate": ..., "pr_revert_rate": ...},
#   "impact": {"feature_development_pct": ...}
# }

# 5.2 Get metrics with date range
curl -s "http://localhost:8000/api/v1/metrics/core4?start_date=2025-01-01&end_date=2025-12-31" \
  -H "Authorization: Bearer $TOKEN" | jq

# 5.3 Get metrics by team
curl -s "http://localhost:8000/api/v1/metrics/core4?team_id=$TEAM_ID" \
  -H "Authorization: Bearer $TOKEN" | jq

# 5.4 Get metric trends
curl -s "http://localhost:8000/api/v1/metrics/trends?period=30d" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Array of daily metric values
```

### Phase 6: AI Utilization Metrics

```bash
# 6.1 Get AI utilization stats
curl -s "http://localhost:8000/api/v1/metrics/ai-utilization" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected structure:
# {
#   "dau": ..., "wau": ..., "mau": ...,
#   "ai_assisted_pr_pct": ...,
#   "cohorts": {"heavy": ..., "moderate": ..., "light": ..., "none": ...}
# }

# 6.2 Record an AI session
curl -X POST http://localhost:8000/api/v1/ai-sessions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_id": "'"$DEV_ID"'",
    "tool": "claude_code",
    "session_date": "2025-01-15",
    "prompts": 25,
    "completions": 23,
    "lines_generated": 450,
    "time_saved_minutes": 60
  }' | jq

# Expected: Session object with id

# 6.3 Verify AI utilization updated
curl -s "http://localhost:8000/api/v1/metrics/ai-utilization" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Updated metrics reflecting the new session
```

### Phase 7: AI Impact Metrics

```bash
# 7.1 Get AI impact analysis
curl -s "http://localhost:8000/api/v1/metrics/ai-impact" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected structure:
# {
#   "time_savings_hours_per_week": ...,
#   "productivity_lift_pct": ...,
#   "satisfaction_score": ...,
#   "roi": {...}
# }

# 7.2 Get AI impact report
curl -s "http://localhost:8000/api/v1/reports/ai-impact" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Detailed report with breakdowns by tool and team
```

### Phase 8: DXI Score

```bash
# 8.1 Get DXI score
curl -s "http://localhost:8000/api/v1/metrics/dxi" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected structure:
# {
#   "score": ...,
#   "components": {
#     "ease_of_delivery": ...,
#     "code_quality": ...,
#     "technical_debt": ...,
#     "collaboration": ...
#   }
# }

# 8.2 Create a survey
curl -X POST http://localhost:8000/api/v1/surveys \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q1 2025 Developer Experience Survey",
    "questions": [
      {"id": "q1", "text": "How satisfied are you with your development environment?", "type": "rating"},
      {"id": "q2", "text": "How often do you encounter blockers?", "type": "frequency"}
    ]
  }' | jq

# Save survey_id
export SURVEY_ID="<survey_id_from_response>"

# 8.3 Submit survey response
curl -X POST "http://localhost:8000/api/v1/surveys/$SURVEY_ID/respond" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "developer_id": "'"$DEV_ID"'",
    "responses": {
      "q1": 4,
      "q2": "rarely"
    }
  }' | jq

# Expected: Response confirmation

# 8.4 List surveys
curl -s "http://localhost:8000/api/v1/surveys" \
  -H "Authorization: Bearer $TOKEN" | jq
```

### Phase 9: Integrations

```bash
# 9.1 List integrations
curl -s "http://localhost:8000/api/v1/integrations" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Array of configured integrations

# 9.2 Add GitHub integration (mock - requires real token)
curl -X POST http://localhost:8000/api/v1/integrations \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "github",
    "name": "GitHub - Demo Org",
    "config": {
      "token": "ghp_demo_token_placeholder",
      "organization": "demo-org"
    }
  }' | jq

# Save integration_id
export INTEGRATION_ID="<integration_id_from_response>"

# 9.3 Get integration status
curl -s "http://localhost:8000/api/v1/integrations/$INTEGRATION_ID" \
  -H "Authorization: Bearer $TOKEN" | jq

# 9.4 Trigger manual sync (will fail without real credentials)
curl -X POST "http://localhost:8000/api/v1/integrations/$INTEGRATION_ID/sync" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Sync job created (may fail if credentials invalid)
```

### Phase 10: Reports

```bash
# 10.1 Get executive summary
curl -s "http://localhost:8000/api/v1/reports/executive" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: High-level metrics summary

# 10.2 Get AI impact report
curl -s "http://localhost:8000/api/v1/reports/ai-impact" \
  -H "Authorization: Bearer $TOKEN" | jq

# 10.3 Export report (if available)
curl -s "http://localhost:8000/api/v1/reports/executive?format=json" \
  -H "Authorization: Bearer $TOKEN" -o executive_report.json
```

### Phase 11: Background Jobs

```bash
# 11.1 Check Celery worker status
docker compose logs worker --tail=50

# Look for: "celery@... ready"

# 11.2 Check scheduler status
docker compose logs scheduler --tail=50

# Look for: "beat: Starting..."

# 11.3 Monitor task execution
docker compose exec redis redis-cli LLEN celery

# Returns number of pending tasks

# 11.4 Trigger metric calculation manually
curl -X POST "http://localhost:8000/api/v1/metrics/calculate" \
  -H "Authorization: Bearer $TOKEN" | jq

# Expected: Calculation job triggered
```

### Phase 12: Frontend UI Verification

```
Open http://localhost:3000 in browser and verify:

[ ] Login page loads correctly
[ ] Can register new account
[ ] Can login with credentials
[ ] Dashboard overview displays
[ ] Navigation sidebar works
[ ] Core 4 Metrics page shows charts
[ ] AI Utilization page displays cohort data
[ ] AI Impact page shows ROI metrics
[ ] DXI Score page displays score breakdown
[ ] Teams page lists teams
[ ] Integrations page allows adding integrations
[ ] All charts render without errors
[ ] Responsive design works on mobile viewport
[ ] Dark mode styling is consistent
```

### Phase 13: Monitoring Verification

```bash
# 13.1 Check Prometheus targets
curl -s "http://localhost:9090/api/v1/targets" | jq '.data.activeTargets[] | {job: .labels.job, health: .health}'

# Expected: All targets show "up"

# 13.2 Query Prometheus metrics
curl -s "http://localhost:9090/api/v1/query?query=up" | jq

# 13.3 Check Grafana datasources
curl -s -u admin:$(grep GRAFANA_PASSWORD .env | cut -d= -f2) \
  "http://localhost:3001/api/datasources" | jq

# 13.4 List Grafana dashboards
curl -s -u admin:$(grep GRAFANA_PASSWORD .env | cut -d= -f2) \
  "http://localhost:3001/api/search?type=dash-db" | jq
```

---

## Automated Test Script

Save as `test_aegis.sh`:

```bash
#!/bin/bash
set -e

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

pass() { echo -e "${GREEN}[PASS]${NC} $1"; }
fail() { echo -e "${RED}[FAIL]${NC} $1"; exit 1; }

echo "=== AEGIS Feature Verification ==="
echo ""

# Health check
echo "Testing health endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/health)
[ "$HTTP_CODE" = "200" ] && pass "Health check" || fail "Health check returned $HTTP_CODE"

# Register
echo "Testing registration..."
REGISTER=$(curl -s -X POST $BASE_URL/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Org","email":"test'$(date +%s)'@test.com","password":"Test123!"}')
echo $REGISTER | grep -q "token" && pass "Registration" || fail "Registration failed"

TOKEN=$(echo $REGISTER | jq -r '.token // .access_token')

# Core 4 metrics
echo "Testing Core 4 metrics..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/v1/metrics/core4 \
  -H "Authorization: Bearer $TOKEN")
[ "$HTTP_CODE" = "200" ] && pass "Core 4 metrics" || fail "Core 4 metrics returned $HTTP_CODE"

# AI utilization
echo "Testing AI utilization..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/v1/metrics/ai-utilization \
  -H "Authorization: Bearer $TOKEN")
[ "$HTTP_CODE" = "200" ] && pass "AI utilization" || fail "AI utilization returned $HTTP_CODE"

# DXI
echo "Testing DXI score..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/v1/metrics/dxi \
  -H "Authorization: Bearer $TOKEN")
[ "$HTTP_CODE" = "200" ] && pass "DXI score" || fail "DXI score returned $HTTP_CODE"

# Teams
echo "Testing teams endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/v1/teams \
  -H "Authorization: Bearer $TOKEN")
[ "$HTTP_CODE" = "200" ] && pass "Teams endpoint" || fail "Teams endpoint returned $HTTP_CODE"

# Integrations
echo "Testing integrations endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/v1/integrations \
  -H "Authorization: Bearer $TOKEN")
[ "$HTTP_CODE" = "200" ] && pass "Integrations endpoint" || fail "Integrations returned $HTTP_CODE"

echo ""
echo "=== All tests passed! ==="
```

---

## Expected Results Summary

| Feature | Endpoint | Expected Status |
|---------|----------|-----------------|
| Health Check | GET /health | 200 |
| Registration | POST /api/v1/auth/register | 200/201 |
| Login | POST /api/v1/auth/login | 200 |
| Core 4 Metrics | GET /api/v1/metrics/core4 | 200 |
| AI Utilization | GET /api/v1/metrics/ai-utilization | 200 |
| AI Impact | GET /api/v1/metrics/ai-impact | 200 |
| DXI Score | GET /api/v1/metrics/dxi | 200 |
| Teams CRUD | /api/v1/teams | 200 |
| Developers CRUD | /api/v1/developers | 200 |
| Integrations | /api/v1/integrations | 200 |
| Surveys | /api/v1/surveys | 200 |
| Reports | /api/v1/reports/* | 200 |
| Frontend | http://localhost:3000 | 200 |
| Grafana | http://localhost:3001 | 200 |
| Prometheus | http://localhost:9090 | 200 |

---

## Troubleshooting Common Issues

### Issue: API returns 500
```bash
docker compose logs api --tail=100
# Check for Python exceptions
```

### Issue: Frontend blank page
```bash
docker compose logs frontend --tail=50
# Check for build errors
```

### Issue: Database connection failed
```bash
docker compose exec postgres pg_isready -U aegis
docker compose logs postgres --tail=50
```

### Issue: Background jobs not running
```bash
docker compose logs worker scheduler --tail=100
# Verify Redis is up
docker compose exec redis redis-cli ping
```

### Issue: Metrics all zeros
- Verify integrations are configured with valid tokens
- Trigger manual sync: `POST /api/v1/integrations/{id}/sync`
- Check worker logs for sync errors
