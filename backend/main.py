"""
AEGIS - AI Engineering Governance & Intelligence System
Backend API Server

A self-hosted, open-source alternative to DX for measuring developer productivity
and AI coding assistant impact.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
import json
import hashlib
import secrets
import jwt

# ============================================================================
# Configuration
# ============================================================================

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "aegis.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", secrets.token_hex(32))
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5173,http://10.41.69.93:3000"
    ).split(",")

    @property
    def is_postgres(self) -> bool:
        return self.DATABASE_URL.startswith("postgresql")

    @property
    def sqlite_path(self) -> str:
        if self.is_postgres:
            return "/app/data/aegis.db"
        return self.DATABASE_URL

settings = Settings()

# ============================================================================
# Database
# ============================================================================

def sql(query: str) -> str:
    """Convert SQLite-style query to PostgreSQL if needed."""
    if settings.is_postgres:
        import re
        q = query.replace("?", "%s")
        q = q.replace("datetime('now')", "NOW()")
        q = q.replace("datetime('now', '-90 days')", "NOW() - INTERVAL '90 days'")
        q = re.sub(r"strftime\('%Y-%m', (\w+)\)", r"to_char(\1, 'YYYY-MM')", q)
        q = re.sub(r"strftime\('%Y-%m-%d', (\w+)\)", r"to_char(\1, 'YYYY-MM-DD')", q)
        q = re.sub(r"strftime\('%Y-%W', (\w+)\)", r"to_char(\1, 'IYYY-IW')", q)
        # Handle boolean comparisons (SQLite uses 0/1, PostgreSQL uses true/false)
        q = q.replace("= 1 THEN", "= TRUE THEN")
        q = q.replace("= 0 THEN", "= FALSE THEN")
        return q
    return query

class DictConnection:
    """Wrapper to provide dict-like cursor for PostgreSQL."""
    def __init__(self, conn, is_postgres=False):
        self._conn = conn
        self._is_postgres = is_postgres

    def cursor(self):
        if self._is_postgres:
            import psycopg2.extras
            return self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        return self._conn.cursor()

    def commit(self):
        return self._conn.commit()

    def close(self):
        return self._conn.close()

def get_db():
    """Get database connection."""
    if settings.is_postgres:
        import psycopg2
        import psycopg2.extras
        conn = psycopg2.connect(settings.DATABASE_URL)
        conn.autocommit = False
        wrapper = DictConnection(conn, is_postgres=True)
        try:
            yield wrapper
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(settings.sqlite_path)
        conn.row_factory = sqlite3.Row
        wrapper = DictConnection(conn, is_postgres=False)
        try:
            yield wrapper
        finally:
            conn.close()

def init_db():
    """Initialize database with schema."""
    if settings.is_postgres:
        # PostgreSQL initialization is handled by docker-compose
        # with schema.sql in init scripts
        print("Using PostgreSQL - schema loaded from docker init scripts")
        return

    # SQLite initialization
    os.makedirs(os.path.dirname(settings.sqlite_path) or ".", exist_ok=True)
    conn = sqlite3.connect(settings.sqlite_path)
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if os.path.exists(schema_path):
        with open(schema_path, "r") as f:
            conn.executescript(f.read())
    conn.commit()
    conn.close()

# ============================================================================
# Authentication
# ============================================================================

security = HTTPBearer()

def create_jwt_token(user_id: str, org_id: str) -> str:
    """Create JWT token."""
    payload = {
        "user_id": user_id,
        "org_id": org_id,
        "exp": datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def verify_jwt_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(
            credentials.credentials, 
            settings.SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============================================================================
# Pydantic Models
# ============================================================================

class OrganizationCreate(BaseModel):
    name: str
    slug: str

class TeamCreate(BaseModel):
    name: str
    slug: str
    parent_team_id: Optional[str] = None

class DeveloperCreate(BaseModel):
    email: str
    name: Optional[str] = None
    role: str = "developer"
    github_username: Optional[str] = None
    gitlab_username: Optional[str] = None
    gerrit_username: Optional[str] = None
    gitolite_username: Optional[str] = None

# Valid integration providers
VALID_PROVIDERS = ["github", "gitlab", "gerrit", "gitolite", "jira", "claude_code"]

class IntegrationCreate(BaseModel):
    provider: str
    name: str
    config: Dict[str, Any]

    @validator('provider')
    def validate_provider(cls, v):
        if v not in VALID_PROVIDERS:
            raise ValueError(f"Invalid provider. Must be one of: {', '.join(VALID_PROVIDERS)}")
        return v

class SurveyCreate(BaseModel):
    name: str
    description: Optional[str] = None
    type: str
    questions: List[Dict[str, Any]]
    frequency: Optional[str] = None

class SurveyResponseCreate(BaseModel):
    responses: Dict[str, Any]
    time_saved_hours_weekly: Optional[float] = None

class AISessionCreate(BaseModel):
    tool: str
    session_date: str
    session_count: int = 1
    total_duration_minutes: int = 0
    prompts_count: int = 0
    completions_accepted: int = 0
    completions_rejected: int = 0
    lines_generated: int = 0
    ide: Optional[str] = None

class DateRange(BaseModel):
    start_date: str
    end_date: str

class MetricsFilter(BaseModel):
    team_id: Optional[str] = None
    date_range: Optional[DateRange] = None
    ai_tool: Optional[str] = None
    cohort: Optional[str] = None

# Response Models
class Core4Metrics(BaseModel):
    speed: Dict[str, Any]
    effectiveness: Dict[str, Any]
    quality: Dict[str, Any]
    impact: Dict[str, Any]

class AIUtilizationMetrics(BaseModel):
    dau: int
    wau: int
    mau: int
    tools_breakdown: Dict[str, int]
    cohort_distribution: Dict[str, int]
    ai_assisted_prs_pct: float
    ai_generated_code_pct: float

class AIImpactMetrics(BaseModel):
    time_savings_hours_weekly: float
    satisfaction_score: float
    productivity_lift_pct: float
    before_after_comparison: Dict[str, Any]

class DXIScore(BaseModel):
    overall: float
    components: Dict[str, float]
    trend: List[Dict[str, Any]]
    benchmark: Optional[float] = None

# ============================================================================
# Application
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    init_db()
    yield
    # Shutdown

app = FastAPI(
    title="AEGIS API",
    description="AI Engineering Governance & Intelligence System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Health & Info Endpoints
# ============================================================================

@app.get("/")
async def root():
    return {
        "name": "AEGIS",
        "version": "1.0.0",
        "description": "AI Engineering Governance & Intelligence System"
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.post("/api/v1/auth/register")
async def register(org: OrganizationCreate, admin_email: str, db=Depends(get_db)):
    """Register a new organization and admin user."""
    cursor = db.cursor()
    
    # Create organization
    org_id = secrets.token_hex(16)
    cursor.execute(
        sql("INSERT INTO organizations (id, name, slug) VALUES (?, ?, ?)"),
        (org_id, org.name, org.slug)
    )
    
    # Create admin user
    user_id = secrets.token_hex(16)
    cursor.execute(
        sql("INSERT INTO developers (id, organization_id, email, role) VALUES (?, ?, ?, ?)"),
        (user_id, org_id, admin_email, "admin")
    )
    
    db.commit()
    
    token = create_jwt_token(user_id, org_id)
    return {"token": token, "organization_id": org_id, "user_id": user_id}

@app.post("/api/v1/auth/login")
async def login(email: str, org_slug: str, db=Depends(get_db)):
    """Login and get JWT token."""
    cursor = db.cursor()
    
    cursor.execute(sql("""
        SELECT d.id as user_id, o.id as org_id
        FROM developers d
        JOIN organizations o ON d.organization_id = o.id
        WHERE d.email = ? AND o.slug = ?
    """), (email, org_slug))
    
    result = cursor.fetchone()
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(result["user_id"], result["org_id"])
    return {"token": token}

# ============================================================================
# Organization Endpoints
# ============================================================================

@app.get("/api/v1/organization")
async def get_organization(auth: dict = Depends(verify_jwt_token), db=Depends(get_db)):
    """Get current organization details."""
    cursor = db.cursor()
    cursor.execute(sql("SELECT * FROM organizations WHERE id = ?"), (auth["org_id"],))
    org = cursor.fetchone()
    return dict(org)

# ============================================================================
# Team Endpoints
# ============================================================================

@app.get("/api/v1/teams")
async def list_teams(auth: dict = Depends(verify_jwt_token), db=Depends(get_db)):
    """List all teams in organization."""
    cursor = db.cursor()
    cursor.execute(sql("SELECT * FROM teams WHERE organization_id = ?"), (auth["org_id"],))
    teams = cursor.fetchall()
    return [dict(t) for t in teams]

@app.post("/api/v1/teams")
async def create_team(team: TeamCreate, auth: dict = Depends(verify_jwt_token), db=Depends(get_db)):
    """Create a new team."""
    cursor = db.cursor()
    team_id = secrets.token_hex(16)
    cursor.execute(
        sql("INSERT INTO teams (id, organization_id, name, slug, parent_team_id) VALUES (?, ?, ?, ?, ?)"),
        (team_id, auth["org_id"], team.name, team.slug, team.parent_team_id)
    )
    db.commit()
    return {"id": team_id, "name": team.name, "slug": team.slug}

@app.get("/api/v1/teams/{team_id}/metrics")
async def get_team_metrics(
    team_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get metrics for a specific team."""
    cursor = db.cursor()
    
    # Default to last 30 days
    if not end_date:
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    cursor.execute(sql("""
        SELECT * FROM daily_metrics 
        WHERE team_id = ? AND metric_date BETWEEN ? AND ?
        ORDER BY metric_date DESC
    """), (team_id, start_date, end_date))
    
    metrics = cursor.fetchall()
    return [dict(m) for m in metrics]

# ============================================================================
# Developer Endpoints
# ============================================================================

@app.get("/api/v1/developers")
async def list_developers(
    team_id: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """List developers in organization."""
    cursor = db.cursor()
    
    if team_id:
        cursor.execute(sql("""
            SELECT d.* FROM developers d
            JOIN team_memberships tm ON d.id = tm.developer_id
            WHERE d.organization_id = ? AND tm.team_id = ?
        """), (auth["org_id"], team_id))
    else:
        cursor.execute(
            sql("SELECT * FROM developers WHERE organization_id = ?"),
            (auth["org_id"],)
        )
    
    developers = cursor.fetchall()
    return [dict(d) for d in developers]

@app.post("/api/v1/developers")
async def create_developer(
    developer: DeveloperCreate,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Add a developer to the organization."""
    cursor = db.cursor()
    dev_id = secrets.token_hex(16)
    cursor.execute(sql("""
        INSERT INTO developers (id, organization_id, email, name, role, github_username, gitlab_username, gerrit_username, gitolite_username)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """), (dev_id, auth["org_id"], developer.email, developer.name, developer.role,
          developer.github_username, developer.gitlab_username, developer.gerrit_username, developer.gitolite_username))
    db.commit()
    return {"id": dev_id, "email": developer.email}

# ============================================================================
# Metrics Endpoints - Core 4
# ============================================================================

@app.get("/api/v1/metrics/core4", response_model=Core4Metrics)
async def get_core4_metrics(
    team_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get DX Core 4 metrics (Speed, Effectiveness, Quality, Impact)."""
    cursor = db.cursor()
    
    # Default date range
    if not end_date:
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    # Build query
    query = """
        SELECT 
            AVG(pr_cycle_time_hours) as avg_cycle_time,
            AVG(pr_throughput) as avg_throughput,
            AVG(deployment_frequency) as avg_deploy_freq,
            AVG(lead_time_hours) as avg_lead_time,
            AVG(dxi_score) as avg_dxi,
            AVG(developer_satisfaction) as avg_satisfaction,
            AVG(change_failure_rate) as avg_cfr,
            AVG(pr_revert_rate) as avg_revert_rate,
            AVG(feature_dev_pct) as avg_feature_pct,
            AVG(true_throughput) as avg_true_throughput
        FROM daily_metrics
        WHERE organization_id = ? AND metric_date BETWEEN ? AND ?
    """
    params = [auth["org_id"], start_date, end_date]
    
    if team_id:
        query += " AND team_id = ?"
        params.append(team_id)

    cursor.execute(sql(query), params)
    result = cursor.fetchone()
    
    return Core4Metrics(
        speed={
            "pr_cycle_time_hours": result["avg_cycle_time"] or 0,
            "pr_throughput": result["avg_throughput"] or 0,
            "deployment_frequency": result["avg_deploy_freq"] or 0,
            "lead_time_hours": result["avg_lead_time"] or 0,
            "true_throughput": result["avg_true_throughput"] or 0
        },
        effectiveness={
            "dxi_score": result["avg_dxi"] or 0,
            "developer_satisfaction": result["avg_satisfaction"] or 0
        },
        quality={
            "change_failure_rate": result["avg_cfr"] or 0,
            "pr_revert_rate": result["avg_revert_rate"] or 0
        },
        impact={
            "feature_development_pct": result["avg_feature_pct"] or 0
        }
    )

# ============================================================================
# Metrics Endpoints - AI
# ============================================================================

@app.get("/api/v1/metrics/ai-utilization", response_model=AIUtilizationMetrics)
async def get_ai_utilization(
    team_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get AI tool utilization metrics."""
    cursor = db.cursor()
    
    if not end_date:
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    # Get DAU/WAU/MAU
    today = datetime.utcnow().strftime("%Y-%m-%d")
    week_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
    month_ago = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    # Daily active users
    cursor.execute(sql("""
        SELECT COUNT(DISTINCT developer_id) as dau
        FROM ai_tool_sessions
        WHERE session_date = ?
    """), (today,))
    dau = cursor.fetchone()["dau"] or 0
    
    # Weekly active users
    cursor.execute(sql("""
        SELECT COUNT(DISTINCT developer_id) as wau
        FROM ai_tool_sessions
        WHERE session_date BETWEEN ? AND ?
    """), (week_ago, today))
    wau = cursor.fetchone()["wau"] or 0
    
    # Monthly active users
    cursor.execute(sql("""
        SELECT COUNT(DISTINCT developer_id) as mau
        FROM ai_tool_sessions
        WHERE session_date BETWEEN ? AND ?
    """), (month_ago, today))
    mau = cursor.fetchone()["mau"] or 0
    
    # Tools breakdown
    cursor.execute(sql("""
        SELECT tool, COUNT(DISTINCT developer_id) as users
        FROM ai_tool_sessions
        WHERE session_date BETWEEN ? AND ?
        GROUP BY tool
    """), (start_date, end_date))
    tools_breakdown = {row["tool"]: row["users"] for row in cursor.fetchall()}
    
    # Cohort distribution
    cursor.execute(sql("""
        SELECT usage_cohort, COUNT(*) as count
        FROM ai_usage_cohorts
        WHERE period_end >= ?
        GROUP BY usage_cohort
    """), (month_ago,))
    cohort_distribution = {row["usage_cohort"]: row["count"] for row in cursor.fetchall()}
    
    # AI-assisted PRs percentage
    cursor.execute(sql("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN ai_assisted = 1 THEN 1 ELSE 0 END) as ai_assisted
        FROM pull_requests pr
        JOIN repositories r ON pr.repository_id = r.id
        WHERE r.organization_id = ? AND pr.created_at BETWEEN ? AND ?
    """), (auth["org_id"], start_date, end_date))
    pr_result = cursor.fetchone()
    total_prs = pr_result["total"] or 1
    ai_prs = pr_result["ai_assisted"] or 0
    
    # AI-generated code percentage
    cursor.execute(sql("""
        SELECT 
            SUM(additions + deletions) as total_lines,
            SUM(ai_generated_lines) as ai_lines
        FROM pull_requests pr
        JOIN repositories r ON pr.repository_id = r.id
        WHERE r.organization_id = ? AND pr.merged_at BETWEEN ? AND ?
    """), (auth["org_id"], start_date, end_date))
    code_result = cursor.fetchone()
    total_lines = code_result["total_lines"] or 1
    ai_lines = code_result["ai_lines"] or 0
    
    return AIUtilizationMetrics(
        dau=dau,
        wau=wau,
        mau=mau,
        tools_breakdown=tools_breakdown,
        cohort_distribution=cohort_distribution,
        ai_assisted_prs_pct=(ai_prs / total_prs) * 100 if total_prs > 0 else 0,
        ai_generated_code_pct=(ai_lines / total_lines) * 100 if total_lines > 0 else 0
    )

@app.get("/api/v1/metrics/ai-impact", response_model=AIImpactMetrics)
async def get_ai_impact(
    team_id: Optional[str] = None,
    compare_cohorts: bool = True,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get AI impact metrics with before/after comparison."""
    cursor = db.cursor()
    
    # Time savings from surveys
    cursor.execute(sql("""
        SELECT AVG(time_saved_hours_weekly) as avg_time_saved
        FROM survey_responses sr
        JOIN developers d ON sr.developer_id = d.id
        WHERE d.organization_id = ?
    """), (auth["org_id"],))
    time_saved = cursor.fetchone()["avg_time_saved"] or 0
    
    # AI satisfaction from surveys
    cursor.execute(sql("""
        SELECT AVG(ai_satisfaction_score) as avg_satisfaction
        FROM survey_responses sr
        JOIN developers d ON sr.developer_id = d.id
        WHERE d.organization_id = ?
    """), (auth["org_id"],))
    satisfaction = cursor.fetchone()["avg_satisfaction"] or 0
    
    # Before/after comparison - AI users vs non-users
    comparison = {}
    if compare_cohorts:
        # Heavy AI users
        cursor.execute(sql("""
            SELECT
                AVG(dm.pr_throughput) as throughput,
                AVG(dm.pr_cycle_time_hours) as cycle_time,
                AVG(dm.dxi_score) as dxi
            FROM developer_metrics dm
            JOIN ai_usage_cohorts auc ON dm.developer_id = auc.developer_id
            WHERE auc.usage_cohort = 'heavy'
        """))
        heavy = cursor.fetchone()
        
        # Non-users
        cursor.execute(sql("""
            SELECT
                AVG(dm.pr_throughput) as throughput,
                AVG(dm.pr_cycle_time_hours) as cycle_time,
                AVG(dm.dxi_score) as dxi
            FROM developer_metrics dm
            JOIN ai_usage_cohorts auc ON dm.developer_id = auc.developer_id
            WHERE auc.usage_cohort = 'none'
        """))
        none = cursor.fetchone()
        
        comparison = {
            "heavy_users": {
                "throughput": heavy["throughput"] or 0,
                "cycle_time": heavy["cycle_time"] or 0,
                "dxi": heavy["dxi"] or 0
            },
            "non_users": {
                "throughput": none["throughput"] or 0,
                "cycle_time": none["cycle_time"] or 0,
                "dxi": none["dxi"] or 0
            }
        }
    
    # Calculate productivity lift
    productivity_lift = 0
    if comparison and comparison.get("non_users", {}).get("throughput", 0) > 0:
        heavy_tp = comparison.get("heavy_users", {}).get("throughput", 0)
        non_tp = comparison.get("non_users", {}).get("throughput", 0)
        productivity_lift = ((heavy_tp - non_tp) / non_tp) * 100 if non_tp > 0 else 0
    
    return AIImpactMetrics(
        time_savings_hours_weekly=time_saved,
        satisfaction_score=satisfaction,
        productivity_lift_pct=productivity_lift,
        before_after_comparison=comparison
    )

@app.get("/api/v1/metrics/dxi", response_model=DXIScore)
async def get_dxi_score(
    team_id: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get Developer Experience Index (DXI) score."""
    cursor = db.cursor()
    
    # Get current DXI from latest surveys
    cursor.execute(sql("""
        SELECT AVG(dxi_score) as overall_dxi
        FROM survey_responses sr
        JOIN developers d ON sr.developer_id = d.id
        WHERE d.organization_id = ?
        AND sr.submitted_at > datetime('now', '-90 days')
    """), (auth["org_id"],))
    overall = cursor.fetchone()["overall_dxi"] or 0
    
    # Get DXI trend over time
    cursor.execute(sql("""
        SELECT 
            strftime('%Y-%m', metric_date) as month,
            AVG(dxi_score) as dxi
        FROM daily_metrics
        WHERE organization_id = ?
        GROUP BY strftime('%Y-%m', metric_date)
        ORDER BY month DESC
        LIMIT 12
    """), (auth["org_id"],))
    trend = [{"month": row["month"], "dxi": row["dxi"]} for row in cursor.fetchall()]
    
    # Components breakdown (simulated - would come from survey questions)
    components = {
        "ease_of_delivery": overall * 0.95,
        "code_quality_confidence": overall * 1.02,
        "technical_debt_perception": overall * 0.98,
        "tooling_satisfaction": overall * 1.05,
        "documentation_quality": overall * 0.92
    }
    
    return DXIScore(
        overall=overall,
        components=components,
        trend=trend,
        benchmark=72.0  # Industry benchmark
    )

# ============================================================================
# AI Tool Sessions
# ============================================================================

@app.post("/api/v1/ai-sessions")
async def record_ai_session(
    session: AISessionCreate,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Record an AI tool usage session."""
    cursor = db.cursor()
    session_id = secrets.token_hex(16)
    
    cursor.execute(sql("""
        INSERT INTO ai_tool_sessions
        (id, developer_id, tool, session_date, session_count, total_duration_minutes,
         prompts_count, completions_accepted, completions_rejected, lines_generated, ide)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(developer_id, tool, session_date) DO UPDATE SET
            session_count = ai_tool_sessions.session_count + excluded.session_count,
            total_duration_minutes = ai_tool_sessions.total_duration_minutes + excluded.total_duration_minutes,
            prompts_count = ai_tool_sessions.prompts_count + excluded.prompts_count,
            completions_accepted = ai_tool_sessions.completions_accepted + excluded.completions_accepted,
            completions_rejected = ai_tool_sessions.completions_rejected + excluded.completions_rejected,
            lines_generated = ai_tool_sessions.lines_generated + excluded.lines_generated
    """), (session_id, auth["user_id"], session.tool, session.session_date,
          session.session_count, session.total_duration_minutes, session.prompts_count,
          session.completions_accepted, session.completions_rejected,
          session.lines_generated, session.ide))
    
    db.commit()
    return {"id": session_id, "status": "recorded"}

# ============================================================================
# Surveys
# ============================================================================

@app.get("/api/v1/surveys")
async def list_surveys(auth: dict = Depends(verify_jwt_token), db=Depends(get_db)):
    """List all surveys for organization."""
    cursor = db.cursor()
    cursor.execute(
        sql("SELECT * FROM surveys WHERE organization_id = ?"),
        (auth["org_id"],)
    )
    surveys = cursor.fetchall()
    return [dict(s) for s in surveys]

@app.post("/api/v1/surveys")
async def create_survey(
    survey: SurveyCreate,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Create a new survey."""
    cursor = db.cursor()
    survey_id = secrets.token_hex(16)
    
    cursor.execute(sql("""
        INSERT INTO surveys (id, organization_id, name, description, type, questions, frequency)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """), (survey_id, auth["org_id"], survey.name, survey.description, 
          survey.type, json.dumps(survey.questions), survey.frequency))
    
    db.commit()
    return {"id": survey_id, "name": survey.name}

@app.post("/api/v1/surveys/{survey_id}/respond")
async def submit_survey_response(
    survey_id: str,
    response: SurveyResponseCreate,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Submit a survey response."""
    cursor = db.cursor()
    response_id = secrets.token_hex(16)
    
    # Calculate DXI score from responses (simplified)
    dxi_score = sum(
        v for v in response.responses.values() 
        if isinstance(v, (int, float))
    ) / max(len(response.responses), 1) * 10
    
    cursor.execute(sql("""
        INSERT INTO survey_responses 
        (id, survey_id, developer_id, responses, dxi_score, time_saved_hours_weekly)
        VALUES (?, ?, ?, ?, ?, ?)
    """), (response_id, survey_id, auth["user_id"], json.dumps(response.responses),
          dxi_score, response.time_saved_hours_weekly))
    
    db.commit()
    return {"id": response_id, "dxi_score": dxi_score}

# ============================================================================
# Integrations
# ============================================================================

@app.get("/api/v1/integrations")
async def list_integrations(auth: dict = Depends(verify_jwt_token), db=Depends(get_db)):
    """List all integrations for organization."""
    cursor = db.cursor()
    cursor.execute(
        sql("SELECT id, provider, name, status, last_sync_at FROM integrations WHERE organization_id = ?"),
        (auth["org_id"],)
    )
    integrations = cursor.fetchall()
    return [dict(i) for i in integrations]

@app.post("/api/v1/integrations")
async def create_integration(
    integration: IntegrationCreate,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Create a new integration."""
    cursor = db.cursor()
    integration_id = secrets.token_hex(16)
    
    cursor.execute(sql("""
        INSERT INTO integrations (id, organization_id, provider, name, config)
        VALUES (?, ?, ?, ?, ?)
    """), (integration_id, auth["org_id"], integration.provider, 
          integration.name, json.dumps(integration.config)))
    
    db.commit()
    return {"id": integration_id, "provider": integration.provider}

@app.post("/api/v1/integrations/{integration_id}/sync")
async def trigger_sync(
    integration_id: str,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Trigger a sync for an integration."""
    cursor = db.cursor()
    job_id = secrets.token_hex(16)
    
    cursor.execute(sql("""
        INSERT INTO sync_jobs (id, integration_id, status, job_type, started_at)
        VALUES (?, ?, 'running', 'incremental', datetime('now'))
    """), (job_id, integration_id))
    
    db.commit()
    
    # In production, this would queue a background job
    return {"job_id": job_id, "status": "running"}

# ============================================================================
# Reports
# ============================================================================

@app.get("/api/v1/reports/executive")
async def get_executive_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Generate executive summary report."""
    cursor = db.cursor()
    
    if not end_date:
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    # Get aggregate metrics
    cursor.execute(sql("""
        SELECT 
            COUNT(DISTINCT d.id) as total_developers,
            AVG(dm.dxi_score) as avg_dxi,
            AVG(dm.pr_throughput) as avg_throughput,
            AVG(dm.change_failure_rate) as avg_cfr
        FROM developers d
        LEFT JOIN daily_metrics dm ON dm.organization_id = d.organization_id
        WHERE d.organization_id = ? AND dm.metric_date BETWEEN ? AND ?
    """), (auth["org_id"], start_date, end_date))
    
    metrics = cursor.fetchone()
    
    # Get AI metrics
    cursor.execute(sql("""
        SELECT 
            COUNT(DISTINCT developer_id) as ai_users,
            AVG(total_duration_minutes) as avg_ai_time
        FROM ai_tool_sessions
        WHERE session_date BETWEEN ? AND ?
    """), (start_date, end_date))
    
    ai_metrics = cursor.fetchone()
    
    return {
        "period": {"start": start_date, "end": end_date},
        "summary": {
            "total_developers": metrics["total_developers"] or 0,
            "avg_dxi_score": round(metrics["avg_dxi"] or 0, 1),
            "avg_throughput": round(metrics["avg_throughput"] or 0, 1),
            "change_failure_rate": round((metrics["avg_cfr"] or 0) * 100, 1),
            "ai_adoption_rate": round(
                ((ai_metrics["ai_users"] or 0) / max(metrics["total_developers"] or 1, 1)) * 100, 1
            )
        },
        "highlights": [
            f"DXI Score: {round(metrics['avg_dxi'] or 0, 1)}/100",
            f"AI Adoption: {ai_metrics['ai_users'] or 0} developers",
            f"Avg PR Throughput: {round(metrics['avg_throughput'] or 0, 1)}/week"
        ]
    }

@app.get("/api/v1/reports/ai-impact")
async def get_ai_impact_report(
    team_id: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Generate AI impact analysis report."""
    utilization = await get_ai_utilization(team_id, auth=auth, db=db)
    impact = await get_ai_impact(team_id, auth=auth, db=db)
    
    return {
        "utilization": utilization.dict(),
        "impact": impact.dict(),
        "recommendations": [
            "Increase AI tool adoption among moderate users",
            "Focus on stack trace analysis use cases",
            "Share best practices from power users"
        ]
    }

# ============================================================================
# Trends & Analytics
# ============================================================================

@app.get("/api/v1/metrics/trends")
async def get_metrics_trends(
    metric: str,
    granularity: str = "daily",  # daily, weekly, monthly
    team_id: Optional[str] = None,
    auth: dict = Depends(verify_jwt_token),
    db=Depends(get_db)
):
    """Get metric trends over time."""
    cursor = db.cursor()
    
    valid_metrics = [
        "dxi_score", "pr_throughput", "pr_cycle_time_hours",
        "change_failure_rate", "ai_dau", "ai_generated_code_pct"
    ]
    
    if metric not in valid_metrics:
        raise HTTPException(status_code=400, detail=f"Invalid metric. Choose from: {valid_metrics}")
    
    if granularity == "daily":
        date_format = "%Y-%m-%d"
        days_back = 30
    elif granularity == "weekly":
        date_format = "%Y-W%W"
        days_back = 90
    else:  # monthly
        date_format = "%Y-%m"
        days_back = 365
    
    start_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d")
    
    query = f"""
        SELECT 
            strftime('{date_format}', metric_date) as period,
            AVG({metric}) as value
        FROM daily_metrics
        WHERE organization_id = ? AND metric_date >= ?
    """
    params = [auth["org_id"], start_date]
    
    if team_id:
        query += " AND team_id = ?"
        params.append(team_id)
    
    query += f" GROUP BY strftime('{date_format}', metric_date) ORDER BY period"

    cursor.execute(sql(query), params)
    results = cursor.fetchall()
    
    return {
        "metric": metric,
        "granularity": granularity,
        "data": [{"period": r["period"], "value": r["value"]} for r in results]
    }

# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
