-- AEGIS Database Schema
-- AI Engineering Governance & Intelligence System
-- Compatible with PostgreSQL 15+ and SQLite (development)

-- ============================================================================
-- CORE ENTITIES
-- ============================================================================

-- Organizations (tenants)
CREATE TABLE IF NOT EXISTS organizations (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Teams within organizations
CREATE TABLE IF NOT EXISTS teams (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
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
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    name TEXT,
    avatar_url TEXT,
    role TEXT DEFAULT 'developer', -- developer, lead, manager, admin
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
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    role TEXT DEFAULT 'member', -- member, lead
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(team_id, developer_id)
);

-- ============================================================================
-- INTEGRATIONS & DATA SOURCES
-- ============================================================================

-- Integration configurations
CREATE TABLE IF NOT EXISTS integrations (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    provider TEXT NOT NULL, -- github, gitlab, gerrit, gitolite, jira, linear, claude_code, copilot, etc.
    name TEXT NOT NULL,
    config JSONB NOT NULL DEFAULT '{}', -- encrypted credentials, endpoints, etc.
    status TEXT DEFAULT 'active', -- active, paused, error
    last_sync_at TIMESTAMP,
    sync_error TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, provider, name)
);

-- Repositories tracked
CREATE TABLE IF NOT EXISTS repositories (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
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

-- Repository team assignments
CREATE TABLE IF NOT EXISTS repository_teams (
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    PRIMARY KEY (repository_id, team_id)
);

-- ============================================================================
-- PULL REQUEST & CODE METRICS
-- ============================================================================

-- Pull Requests
CREATE TABLE IF NOT EXISTS pull_requests (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    external_id TEXT NOT NULL,
    number INTEGER NOT NULL,
    title TEXT,
    author_id TEXT REFERENCES developers(id),
    state TEXT NOT NULL, -- open, merged, closed
    is_draft BOOLEAN DEFAULT FALSE,
    
    -- Timestamps for cycle time calculation
    created_at TIMESTAMP NOT NULL,
    first_commit_at TIMESTAMP,
    first_review_at TIMESTAMP,
    approved_at TIMESTAMP,
    merged_at TIMESTAMP,
    closed_at TIMESTAMP,
    
    -- Size metrics
    additions INTEGER DEFAULT 0,
    deletions INTEGER DEFAULT 0,
    changed_files INTEGER DEFAULT 0,
    commits_count INTEGER DEFAULT 0,
    
    -- AI metrics
    ai_assisted BOOLEAN DEFAULT FALSE,
    ai_generated_lines INTEGER DEFAULT 0,
    ai_tool_used TEXT, -- claude_code, copilot, cursor, etc.
    
    -- Complexity score (TrueThroughput equivalent)
    complexity_score REAL,
    
    -- Quality indicators
    was_reverted BOOLEAN DEFAULT FALSE,
    revert_pr_id TEXT,
    
    labels JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(repository_id, external_id)
);

-- Commits
CREATE TABLE IF NOT EXISTS commits (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    pull_request_id TEXT REFERENCES pull_requests(id) ON DELETE SET NULL,
    sha TEXT NOT NULL,
    author_id TEXT REFERENCES developers(id),
    message TEXT,
    
    -- Timestamps
    authored_at TIMESTAMP NOT NULL,
    committed_at TIMESTAMP NOT NULL,
    
    -- Size metrics
    additions INTEGER DEFAULT 0,
    deletions INTEGER DEFAULT 0,
    changed_files INTEGER DEFAULT 0,
    
    -- AI detection
    ai_generated BOOLEAN DEFAULT FALSE,
    ai_confidence REAL, -- 0.0 to 1.0
    ai_tool_detected TEXT,
    
    metadata JSONB DEFAULT '{}',
    UNIQUE(repository_id, sha)
);

-- Code Reviews
CREATE TABLE IF NOT EXISTS code_reviews (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    pull_request_id TEXT NOT NULL REFERENCES pull_requests(id) ON DELETE CASCADE,
    reviewer_id TEXT REFERENCES developers(id),
    state TEXT NOT NULL, -- pending, approved, changes_requested, commented
    submitted_at TIMESTAMP NOT NULL,
    comments_count INTEGER DEFAULT 0,
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- CI/CD & DEPLOYMENT METRICS
-- ============================================================================

-- Pipeline Runs (CI/CD)
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    external_id TEXT NOT NULL,
    name TEXT,
    ref TEXT, -- branch or tag
    sha TEXT,
    status TEXT NOT NULL, -- pending, running, success, failed, canceled
    
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    duration_seconds INTEGER,
    
    trigger_type TEXT, -- push, pr, schedule, manual
    triggered_by_id TEXT REFERENCES developers(id),
    
    metadata JSONB DEFAULT '{}',
    UNIQUE(repository_id, external_id)
);

-- Deployments
CREATE TABLE IF NOT EXISTS deployments (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    repository_id TEXT NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    environment TEXT NOT NULL, -- production, staging, development
    sha TEXT NOT NULL,
    status TEXT NOT NULL, -- pending, in_progress, success, failed, rolled_back
    
    deployed_at TIMESTAMP NOT NULL,
    deployed_by_id TEXT REFERENCES developers(id),
    
    -- Incident tracking
    caused_incident BOOLEAN DEFAULT FALSE,
    rollback_at TIMESTAMP,
    
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- ISSUE & PROJECT TRACKING
-- ============================================================================

-- Issues/Tickets
CREATE TABLE IF NOT EXISTS issues (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    integration_id TEXT REFERENCES integrations(id) ON DELETE SET NULL,
    external_id TEXT NOT NULL,
    key TEXT, -- JIRA key like PROJ-123
    
    title TEXT NOT NULL,
    description TEXT,
    type TEXT, -- bug, feature, task, story, epic
    status TEXT NOT NULL,
    priority TEXT,
    
    assignee_id TEXT REFERENCES developers(id),
    reporter_id TEXT REFERENCES developers(id),
    team_id TEXT REFERENCES teams(id),
    
    -- Cycle time tracking
    created_at TIMESTAMP NOT NULL,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    
    -- Story points / estimation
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

-- AI Tool Sessions
CREATE TABLE IF NOT EXISTS ai_tool_sessions (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    tool TEXT NOT NULL, -- claude_code, copilot, cursor, chatgpt, etc.
    session_date DATE NOT NULL,
    
    -- Usage metrics
    session_count INTEGER DEFAULT 1,
    total_duration_minutes INTEGER DEFAULT 0,
    prompts_count INTEGER DEFAULT 0,
    completions_accepted INTEGER DEFAULT 0,
    completions_rejected INTEGER DEFAULT 0,
    lines_generated INTEGER DEFAULT 0,
    
    -- Context
    ide TEXT, -- vscode, intellij, neovim, etc.
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, tool, session_date)
);

-- AI Tool Usage Cohorts (aggregated)
CREATE TABLE IF NOT EXISTS ai_usage_cohorts (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    
    -- Cohort classification
    usage_cohort TEXT NOT NULL, -- none, light, moderate, heavy
    
    -- Aggregated metrics
    tools_used JSONB DEFAULT '[]',
    total_sessions INTEGER DEFAULT 0,
    total_duration_minutes INTEGER DEFAULT 0,
    avg_daily_usage_minutes REAL DEFAULT 0,
    
    -- Impact metrics
    ai_assisted_prs INTEGER DEFAULT 0,
    ai_generated_lines INTEGER DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, period_start, period_end)
);

-- ============================================================================
-- SURVEYS & DEVELOPER EXPERIENCE
-- ============================================================================

-- Survey Definitions
CREATE TABLE IF NOT EXISTS surveys (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL, -- quarterly_snapshot, pulse, ai_satisfaction, custom
    questions JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Scheduling
    frequency TEXT, -- weekly, monthly, quarterly
    next_send_at TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Survey Responses
CREATE TABLE IF NOT EXISTS survey_responses (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    survey_id TEXT NOT NULL REFERENCES surveys(id) ON DELETE CASCADE,
    developer_id TEXT REFERENCES developers(id) ON DELETE SET NULL,
    
    -- Response data
    responses JSONB NOT NULL,
    
    -- Computed scores
    dxi_score REAL, -- Developer Experience Index
    satisfaction_score REAL,
    ai_satisfaction_score REAL,
    
    -- Time savings self-report
    time_saved_hours_weekly REAL,
    
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'
);

-- ============================================================================
-- METRICS & ANALYTICS
-- ============================================================================

-- Daily Metrics (time-series)
CREATE TABLE IF NOT EXISTS daily_metrics (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    team_id TEXT REFERENCES teams(id) ON DELETE CASCADE,
    metric_date DATE NOT NULL,
    
    -- Speed metrics
    pr_throughput INTEGER DEFAULT 0,
    pr_cycle_time_hours REAL,
    pr_review_time_hours REAL,
    deployment_frequency REAL,
    lead_time_hours REAL,
    
    -- Quality metrics
    change_failure_rate REAL,
    pr_revert_rate REAL,
    bug_count INTEGER DEFAULT 0,
    incidents_count INTEGER DEFAULT 0,
    
    -- Effectiveness metrics
    dxi_score REAL,
    developer_satisfaction REAL,
    
    -- AI metrics
    ai_dau INTEGER DEFAULT 0,
    ai_wau INTEGER DEFAULT 0,
    ai_assisted_prs INTEGER DEFAULT 0,
    ai_generated_code_pct REAL,
    ai_time_saved_hours REAL,
    ai_satisfaction REAL,
    
    -- Throughput
    true_throughput REAL, -- complexity-weighted
    commits_count INTEGER DEFAULT 0,
    lines_added INTEGER DEFAULT 0,
    lines_removed INTEGER DEFAULT 0,
    
    -- Feature development
    feature_dev_pct REAL,
    bug_fix_pct REAL,
    tech_debt_pct REAL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, team_id, metric_date)
);

-- Weekly Aggregated Metrics
CREATE TABLE IF NOT EXISTS weekly_metrics (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    team_id TEXT REFERENCES teams(id) ON DELETE CASCADE,
    week_start DATE NOT NULL,
    
    -- All metrics from daily_metrics aggregated
    metrics JSONB NOT NULL,
    
    -- Computed comparisons
    wow_changes JSONB, -- week-over-week changes
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(organization_id, team_id, week_start)
);

-- Developer Individual Metrics
CREATE TABLE IF NOT EXISTS developer_metrics (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    developer_id TEXT NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
    metric_date DATE NOT NULL,
    
    -- Activity
    prs_opened INTEGER DEFAULT 0,
    prs_merged INTEGER DEFAULT 0,
    prs_reviewed INTEGER DEFAULT 0,
    commits_count INTEGER DEFAULT 0,
    
    -- AI usage
    ai_sessions INTEGER DEFAULT 0,
    ai_tool_primary TEXT,
    ai_generated_lines INTEGER DEFAULT 0,
    
    -- Survey responses (if available)
    dxi_score REAL,
    ai_satisfaction REAL,
    time_saved_hours REAL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(developer_id, metric_date)
);

-- ============================================================================
-- REPORTS & EXPORTS
-- ============================================================================

-- Saved Reports
CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    type TEXT NOT NULL, -- executive, team, ai_impact, custom
    config JSONB NOT NULL, -- filters, metrics, date range, etc.
    
    -- Scheduling
    schedule TEXT, -- cron expression
    recipients JSONB DEFAULT '[]',
    
    created_by_id TEXT REFERENCES developers(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Report Exports
CREATE TABLE IF NOT EXISTS report_exports (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    report_id TEXT REFERENCES reports(id) ON DELETE SET NULL,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    
    format TEXT NOT NULL, -- pdf, csv, xlsx
    status TEXT DEFAULT 'pending', -- pending, processing, completed, failed
    file_url TEXT,
    error_message TEXT,
    
    requested_by_id TEXT REFERENCES developers(id),
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- ============================================================================
-- AUDIT & SYSTEM
-- ============================================================================

-- Audit Log
CREATE TABLE IF NOT EXISTS audit_log (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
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

-- Sync Jobs
CREATE TABLE IF NOT EXISTS sync_jobs (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    integration_id TEXT NOT NULL REFERENCES integrations(id) ON DELETE CASCADE,
    
    status TEXT DEFAULT 'pending', -- pending, running, completed, failed
    job_type TEXT NOT NULL, -- full, incremental
    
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
