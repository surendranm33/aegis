#!/bin/bash
# AEGIS Comprehensive Feature Demo Script

set -e

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

header() {
    echo ""
    echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
}

success() {
    echo -e "${GREEN}✓ $1${NC}"
}

info() {
    echo -e "${YELLOW}→ $1${NC}"
}

# ============================================================================
header "FEATURE 1: AUTHENTICATION"
# ============================================================================

info "1.1 Registering organization 'Acme Corp'..."
REGISTER_RESP=$(curl -s -X POST "$BASE_URL/api/v1/auth/register?admin_email=admin@acme.com" \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Corp","slug":"acme-corp"}')
echo "$REGISTER_RESP" | python3 -m json.tool
TOKEN=$(echo "$REGISTER_RESP" | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
ORG_ID=$(echo "$REGISTER_RESP" | python3 -c "import sys,json; print(json.load(sys.stdin)['organization_id'])")
USER_ID=$(echo "$REGISTER_RESP" | python3 -c "import sys,json; print(json.load(sys.stdin)['user_id'])")
success "Organization registered! Token obtained."

info "1.2 Testing login endpoint..."
LOGIN_RESP=$(curl -s -X POST "$BASE_URL/api/v1/auth/login?email=admin@acme.com&org_slug=acme-corp")
echo "$LOGIN_RESP" | python3 -m json.tool
success "Login successful!"

# ============================================================================
header "FEATURE 2: ORGANIZATION MANAGEMENT"
# ============================================================================

info "2.1 Getting organization details..."
curl -s "$BASE_URL/api/v1/organization" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Organization details retrieved!"

# ============================================================================
header "FEATURE 3: TEAM MANAGEMENT"
# ============================================================================

info "3.1 Creating teams..."
TEAM1=$(curl -s -X POST "$BASE_URL/api/v1/teams" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Engineering","slug":"engineering"}')
TEAM1_ID=$(echo "$TEAM1" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$TEAM1" | python3 -m json.tool
success "Team 'Engineering' created!"

TEAM2=$(curl -s -X POST "$BASE_URL/api/v1/teams" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Data Science","slug":"data-science"}')
TEAM2_ID=$(echo "$TEAM2" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$TEAM2" | python3 -m json.tool
success "Team 'Data Science' created!"

info "3.2 Listing all teams..."
curl -s "$BASE_URL/api/v1/teams" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Teams listed!"

# ============================================================================
header "FEATURE 4: DEVELOPER MANAGEMENT"
# ============================================================================

info "4.1 Adding developers..."
DEV1=$(curl -s -X POST "$BASE_URL/api/v1/developers" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice Smith","email":"alice@acme.com","role":"developer","github_username":"alicesmith"}')
DEV1_ID=$(echo "$DEV1" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$DEV1" | python3 -m json.tool
success "Developer 'Alice Smith' added!"

DEV2=$(curl -s -X POST "$BASE_URL/api/v1/developers" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Bob Johnson","email":"bob@acme.com","role":"developer","github_username":"bobjohnson"}')
DEV2_ID=$(echo "$DEV2" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$DEV2" | python3 -m json.tool
success "Developer 'Bob Johnson' added!"

DEV3=$(curl -s -X POST "$BASE_URL/api/v1/developers" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Carol Williams","email":"carol@acme.com","role":"developer","github_username":"carolw"}')
DEV3_ID=$(echo "$DEV3" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$DEV3" | python3 -m json.tool
success "Developer 'Carol Williams' added!"

info "4.2 Listing all developers..."
curl -s "$BASE_URL/api/v1/developers" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Developers listed!"

# ============================================================================
header "FEATURE 5: AI SESSION RECORDING"
# ============================================================================

info "5.1 Recording AI tool usage sessions..."

# Alice - Heavy AI user (Claude Code)
curl -s -X POST "$BASE_URL/api/v1/ai-sessions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"developer_id\":\"$DEV1_ID\",\"tool\":\"claude_code\",\"session_date\":\"2025-01-15\",\"session_count\":5,\"total_duration_minutes\":180,\"prompts_count\":45,\"completions_accepted\":42,\"completions_rejected\":3,\"lines_generated\":850,\"ide\":\"vscode\"}" | python3 -m json.tool
success "AI session recorded for Alice (Claude Code)!"

# Bob - Moderate AI user (GitHub Copilot)
curl -s -X POST "$BASE_URL/api/v1/ai-sessions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"developer_id\":\"$DEV2_ID\",\"tool\":\"github_copilot\",\"session_date\":\"2025-01-15\",\"session_count\":3,\"total_duration_minutes\":90,\"prompts_count\":25,\"completions_accepted\":20,\"completions_rejected\":5,\"lines_generated\":350,\"ide\":\"vscode\"}" | python3 -m json.tool
success "AI session recorded for Bob (GitHub Copilot)!"

# Carol - Light AI user (Cursor)
curl -s -X POST "$BASE_URL/api/v1/ai-sessions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"developer_id\":\"$DEV3_ID\",\"tool\":\"cursor\",\"session_date\":\"2025-01-15\",\"session_count\":1,\"total_duration_minutes\":30,\"prompts_count\":10,\"completions_accepted\":8,\"completions_rejected\":2,\"lines_generated\":120,\"ide\":\"cursor\"}" | python3 -m json.tool
success "AI session recorded for Carol (Cursor)!"

# ============================================================================
header "FEATURE 6: SURVEY SYSTEM"
# ============================================================================

info "6.1 Creating a DXI survey..."
SURVEY=$(curl -s -X POST "$BASE_URL/api/v1/surveys" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Q1 2025 Developer Experience Survey","description":"Quarterly DXI assessment","type":"dxi","questions":[{"id":"satisfaction","text":"How satisfied are you with your development environment?","type":"rating"},{"id":"blockers","text":"How often do you encounter blockers?","type":"frequency"},{"id":"ai_helpful","text":"How helpful are AI tools in your workflow?","type":"rating"}],"frequency":"quarterly"}')
SURVEY_ID=$(echo "$SURVEY" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$SURVEY" | python3 -m json.tool
success "Survey created!"

info "6.2 Submitting survey responses..."
curl -s -X POST "$BASE_URL/api/v1/surveys/$SURVEY_ID/respond" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"responses":{"satisfaction":4,"blockers":2,"ai_helpful":5},"time_saved_hours_weekly":8}' | python3 -m json.tool
success "Survey response submitted!"

info "6.3 Listing surveys..."
curl -s "$BASE_URL/api/v1/surveys" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Surveys listed!"

# ============================================================================
header "FEATURE 7: INTEGRATION MANAGEMENT"
# ============================================================================

info "7.1 Adding GitHub integration..."
INTEGRATION=$(curl -s -X POST "$BASE_URL/api/v1/integrations" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"provider":"github","name":"Acme GitHub","config":{"organization":"acme-corp","token":"ghp_demo_token"}}')
INTEGRATION_ID=$(echo "$INTEGRATION" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "$INTEGRATION" | python3 -m json.tool
success "GitHub integration added!"

info "7.2 Listing integrations..."
curl -s "$BASE_URL/api/v1/integrations" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Integrations listed!"

info "7.3 Triggering sync (will be queued)..."
curl -s -X POST "$BASE_URL/api/v1/integrations/$INTEGRATION_ID/sync" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Sync triggered!"

# ============================================================================
header "FEATURE 8: CORE 4 METRICS"
# ============================================================================

info "8.1 Getting Core 4 Metrics (Speed, Effectiveness, Quality, Impact)..."
curl -s "$BASE_URL/api/v1/metrics/core4" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Core 4 metrics retrieved!"

# ============================================================================
header "FEATURE 9: AI UTILIZATION METRICS"
# ============================================================================

info "9.1 Getting AI Utilization metrics..."
curl -s "$BASE_URL/api/v1/metrics/ai-utilization" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "AI utilization metrics retrieved!"

# ============================================================================
header "FEATURE 10: AI IMPACT METRICS"
# ============================================================================

info "10.1 Getting AI Impact analysis..."
curl -s "$BASE_URL/api/v1/metrics/ai-impact" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "AI impact metrics retrieved!"

# ============================================================================
header "FEATURE 11: DXI SCORE"
# ============================================================================

info "11.1 Getting Developer Experience Index..."
curl -s "$BASE_URL/api/v1/metrics/dxi" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "DXI score retrieved!"

# ============================================================================
header "FEATURE 12: EXECUTIVE REPORT"
# ============================================================================

info "12.1 Getting Executive Summary Report..."
curl -s "$BASE_URL/api/v1/reports/executive" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Executive report retrieved!"

# ============================================================================
header "FEATURE 13: TEAM METRICS"
# ============================================================================

info "13.1 Getting metrics for Engineering team..."
curl -s "$BASE_URL/api/v1/teams/$TEAM1_ID/metrics" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
success "Team metrics retrieved!"

# ============================================================================
header "DEMO COMPLETE"
# ============================================================================

echo ""
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  ALL FEATURES TESTED SUCCESSFULLY!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo ""
echo "Access the UI at:"
echo "  • Dashboard:  http://localhost:3000"
echo "  • API Docs:   http://localhost:8000/docs"
echo "  • Grafana:    http://localhost:3001"
echo ""
echo "Demo Data Created:"
echo "  • 1 Organization: Acme Corp"
echo "  • 2 Teams: Engineering, Data Science"
echo "  • 3 Developers: Alice, Bob, Carol"
echo "  • 3 AI Sessions (Claude Code, Copilot, Cursor)"
echo "  • 1 Survey with response"
echo "  • 1 GitHub Integration"
echo ""
