-- AEGIS Database Schema for PostgreSQL
-- AI Engineering Governance & Intelligence System

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- CORE ENTITIES
-- ============================================================================

-- Organizations (tenants)
CREATE TABLE IF NOT EXISTS organizations (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Teams within organizations
CREATE TABLE IF NOT EXISTS teams (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    parent_team_id TEXT REFERENCES teams(id),
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, slug)
);

-- Developers/Users
CREATE TABLE IF NOT EXISTS developers (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    name TEXT,
    avatar_url TEXT,
    role TEXT DEFAULT 'developer',
    github_username TEXT,
    gitlab_username TEXT,
    gerrit_username TEXT,
    gitolite_username TEXT,
    jira_username TEXT,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, email)
);

-- Team memberships
CREATE TABLE IF NOT EXISTS team_memberships (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    role TEXT DEFAULT 'member',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(team_id, developer_id)
);

-- ============================================================================
-- INTEGRATIONS & DATA SOURCES
-- ============================================================================

CREATE TABLE IF NOT EXISTS integrations (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    provider TEXT NOT NULL,
    name TEXT NOT NULL,
    config JSONB NOT NULL DEFAULT '{}',
    status TEXT DEFAULT 'active',
    last_sync_at TIMESTAMP,
    sync_error TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, provider, name)
);

CREATE TABLE IF NOT EXISTS repositories (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    integration_id TEXT REFERENCES integrations(id) ON DELETE SET NULL,
    external_id TEXT NOT NULL,
    name TEXT NOT NULL,
    full_name TEXT NOT NULL,
    url TEXT,
    default_branch TEXT DEFAULT 'main',
    language TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, external_id)
);

CREATE TABLE IF NOT EXISTS repository_teams (
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    PRIMARY KEY (repository_id, team_id)
);

-- ============================================================================
-- PULL REQUEST & CODE METRICS
-- ============================================================================

CREATE TABLE IF NOT EXISTS pull_requests (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    external_id TEXT NOT NULL,
    number INTEGER NOT NULL,
    title TEXT,
    author_id TEXT REFERENCES developers(id),
    state TEXT NOT NULL,
    is_draft BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL,
    first_commit_at TIMESTAMP,
    first_review_at TIMESTAMP,
    approved_at TIMESTAMP,
    merged_at TIMESTAMP,
    closed_at TIMESTAMP,
    additions INTEGER DEFAULT 0,
    deletions INTEGER DEFAULT 0,
    changed_files INTEGER DEFAULT 0,
    commits_count INTEGER DEFAULT 0,
    ai_assisted BOOLEAN DEFAULT FALSE,
    ai_generated_lines INTEGER DEFAULT 0,
    ai_tool_used TEXT,
    complexity_score REAL,
    was_reverted BOOLEAN DEFAULT FALSE,
    revert_pr_id TEXT,
    labels JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(repository_id, external_id)
);

CREATE TABLE IF NOT EXISTS commits (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    pull_request_id TEXT REFERENCES pull_requests(id) ON DELETE SET NULL,
    sha TEXT NOT NULL,
    author_id TEXT REFERENCES developers(id),
    message TEXT,
    authored_at TIMESTAMP NOT NULL,
    committed_at TIMESTAMP NOT NULL,
    additions INTEGER DEFAULT 0,
    deletions INTEGER DEFAULT 0,
    changed_files INTEGER DEFAULT 0,
    ai_generated BOOLEAN DEFAULT FALSE,
    ai_confidence REAL,
    ai_tool_detected TEXT,
    metadata JSONB DEFAULT '{}',
    UNIQUE(repository_id, sha)
);

CREATE TABLE IF NOT EXISTS code_reviews (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    pull_request_id TEXT NOT NULL REFERENCES pull_requests(id) ON DELETE CASCADE,
    reviewer_id TEXT REFERENCES developers(id),
    state TEXT NOT NULL,
    submitted_at TIMESTAMP NOT NULL,
    comments_count INTEGER DEFAULT 0,
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- CI/CD & DEPLOYMENT METRICS
-- ============================================================================

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    external_id TEXT NOT NULL,
    name TEXT,
    ref TEXT,
    sha TEXT,
    status TEXT NOT NULL,
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    duration_seconds INTEGER,
    trigger_type TEXT,
    triggered_by_id TEXT REFERENCES developers(id),
    metadata JSONB DEFAULT '{}',
    UNIQUE(repository_id, external_id)
);

CREATE TABLE IF NOT EXISTS deployments (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    environment TEXT NOT NULL,
    sha TEXT NOT NULL,
    status TEXT NOT NULL,
    deployed_at TIMESTAMP NOT NULL,
    deployed_by_id TEXT REFERENCES developers(id),
    caused_incident BOOLEAN DEFAULT FALSE,
    rollback_at TIMESTAMP,
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- ISSUE & PROJECT TRACKING
-- ============================================================================

CREATE TABLE IF NOT EXISTS issues (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    integration_id TEXT REFERENCES integrations(id) ON DELETE SET NULL,
    external_id TEXT NOT NULL,
    key TEXT,
    title TEXT NOT NULL,
    description TEXT,
    type TEXT,
    status TEXT NOT NULL,
    priority TEXT,
    assignee_id TEXT REFERENCES developers(id),
    reporter_id TEXT REFERENCES developers(id),
    team_id TEXT REFERENCES teams(id),
    created_at TIMESTAMP NOT NULL,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    story_points REAL,
    time_estimate_hours REAL,
    time_spent_hours REAL,
    labels JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, external_id)
);

-- ============================================================================
-- AI TOOL USAGE TRACKING
-- ============================================================================

CREATE TABLE IF NOT EXISTS ai_tool_sessions (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    tool TEXT NOT NULL,
    session_date DATE NOT NULL,
    session_count INTEGER DEFAULT 1,
    total_duration_minutes INTEGER DEFAULT 0,
    prompts_count INTEGER DEFAULT 0,
    completions_accepted INTEGER DEFAULT 0,
    completions_rejected INTEGER DEFAULT 0,
    lines_generated INTEGER DEFAULT 0,
    ide TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, tool, session_date)
);

CREATE TABLE IF NOT EXISTS ai_usage_cohorts (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    usage_cohort TEXT NOT NULL,
    tools_used JSONB DEFAULT '[]',
    total_sessions INTEGER DEFAULT 0,
    total_duration_minutes INTEGER DEFAULT 0,
    avg_daily_usage_minutes REAL DEFAULT 0,
    ai_assisted_prs INTEGER DEFAULT 0,
    ai_generated_lines INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, period_start, period_end)
);

-- ============================================================================
-- SURVEYS & DEVELOPER EXPERIENCE
-- ============================================================================

CREATE TABLE IF NOT EXISTS surveys (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL,
    questions JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    frequency TEXT,
    next_send_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS survey_responses (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    survey_id TEXT NOT NULL REFERENCES surveys(id) ON DELETE CASCADE,
    developer_id TEXT REFERENCES developers(id) ON DELETE SET NULL,
    responses JSONB NOT NULL,
    dxi_score REAL,
    satisfaction_score REAL,
    ai_satisfaction_score REAL,
    time_saved_hours_weekly REAL,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- METRICS & ANALYTICS
-- ============================================================================

CREATE TABLE IF NOT EXISTS daily_metrics (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    team_id TEXT REFERENCES teams(id) ON DELETE CASCADE,
    metric_date DATE NOT NULL,
    pr_throughput INTEGER DEFAULT 0,
    pr_cycle_time_hours REAL,
    pr_review_time_hours REAL,
    deployment_frequency REAL,
    lead_time_hours REAL,
    change_failure_rate REAL,
    pr_revert_rate REAL,
    bug_count INTEGER DEFAULT 0,
    incidents_count INTEGER DEFAULT 0,
    dxi_score REAL,
    developer_satisfaction REAL,
    ai_dau INTEGER DEFAULT 0,
    ai_wau INTEGER DEFAULT 0,
    ai_assisted_prs INTEGER DEFAULT 0,
    ai_generated_code_pct REAL,
    ai_time_saved_hours REAL,
    ai_satisfaction REAL,
    true_throughput REAL,
    commits_count INTEGER DEFAULT 0,
    lines_added INTEGER DEFAULT 0,
    lines_removed INTEGER DEFAULT 0,
    feature_dev_pct REAL,
    bug_fix_pct REAL,
    tech_debt_pct REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, team_id, metric_date)
);

CREATE TABLE IF NOT EXISTS weekly_metrics (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    team_id TEXT REFERENCES teams(id) ON DELETE CASCADE,
    week_start DATE NOT NULL,
    metrics JSONB NOT NULL,
    wow_changes JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, team_id, week_start)
);

CREATE TABLE IF NOT EXISTS developer_metrics (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    metric_date DATE NOT NULL,
    prs_opened INTEGER DEFAULT 0,
    prs_merged INTEGER DEFAULT 0,
    prs_reviewed INTEGER DEFAULT 0,
    commits_count INTEGER DEFAULT 0,
    ai_sessions INTEGER DEFAULT 0,
    ai_tool_primary TEXT,
    ai_generated_lines INTEGER DEFAULT 0,
    dxi_score REAL,
    ai_satisfaction REAL,
    time_saved_hours REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, metric_date)
);

-- ============================================================================
-- REPORTS & EXPORTS
-- ============================================================================

CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    config JSONB NOT NULL,
    schedule TEXT,
    recipients JSONB DEFAULT '[]',
    created_by_id TEXT REFERENCES developers(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS report_exports (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    report_id TEXT REFERENCES reports(id) ON DELETE SET NULL,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    format TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    file_url TEXT,
    error_message TEXT,
    requested_by_id TEXT REFERENCES developers(id),
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- ============================================================================
-- AUDIT & SYSTEM
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_log (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    organization_id TEXT REFERENCES organizations(id) ON DELETE CASCADE,
    actor_id TEXT REFERENCES developers(id) ON DELETE SET NULL,
    action TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT,
    old_values JSONB,
    new_values JSONB,
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sync_jobs (
    id TEXT PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    integration_id TEXT NOT NULL REFERENCES integrations(id) ON DELETE CASCADE,
    status TEXT DEFAULT 'pending',
    job_type TEXT NOT NULL,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    records_processed INTEGER DEFAULT 0,
    records_created INTEGER DEFAULT 0,
    records_updated INTEGER DEFAULT 0,
    errors_count INTEGER DEFAULT 0,
    error_log JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_developers_org ON developers(organization_id);
CREATE INDEX IF NOT EXISTS idx_developers_email ON developers(email);
CREATE INDEX IF NOT EXISTS idx_teams_org ON teams(organization_id);
CREATE INDEX IF NOT EXISTS idx_pull_requests_repo ON pull_requests(repository_id);
CREATE INDEX IF NOT EXISTS idx_pull_requests_author ON pull_requests(author_id);
CREATE INDEX IF NOT EXISTS idx_pull_requests_created ON pull_requests(created_at);
CREATE INDEX IF NOT EXISTS idx_pull_requests_merged ON pull_requests(merged_at);
CREATE INDEX IF NOT EXISTS idx_commits_repo ON commits(repository_id);
CREATE INDEX IF NOT EXISTS idx_commits_author ON commits(author_id);
CREATE INDEX IF NOT EXISTS idx_ai_sessions_developer ON ai_tool_sessions(developer_id);
CREATE INDEX IF NOT EXISTS idx_ai_sessions_date ON ai_tool_sessions(session_date);
CREATE INDEX IF NOT EXISTS idx_daily_metrics_org_date ON daily_metrics(organization_id, metric_date);
CREATE INDEX IF NOT EXISTS idx_daily_metrics_team_date ON daily_metrics(team_id, metric_date);
CREATE INDEX IF NOT EXISTS idx_survey_responses_survey ON survey_responses(survey_id);
CREATE INDEX IF NOT EXISTS idx_survey_responses_developer ON survey_responses(developer_id);
CREATE INDEX IF NOT EXISTS idx_issues_org ON issues(organization_id);
CREATE INDEX IF NOT EXISTS idx_issues_team ON issues(team_id);
CREATE INDEX IF NOT EXISTS idx_deployments_repo ON deployments(repository_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_org ON audit_log(organization_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_created ON audit_log(created_at);
