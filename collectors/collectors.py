"""
AEGIS Data Collectors
Integrations for GitHub, GitLab, Jira, Linear, and AI Tools

These collectors sync data from external services into AEGIS.
"""

import asyncio
import aiohttp
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import json
import re
import sqlite3
import secrets


class BaseCollector(ABC):
    """Base class for all data collectors."""
    
    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        self.db_path = db_path
        self.config = integration_config
        self.integration_id = integration_config.get("integration_id")
        self.org_id = integration_config.get("organization_id")
    
    def get_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    @abstractmethod
    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        """Run sync and return stats."""
        pass
    
    @abstractmethod
    async def test_connection(self) -> bool:
        """Test if the integration is configured correctly."""
        pass


# ============================================================================
# GitHub Collector
# ============================================================================

class GitHubCollector(BaseCollector):
    """Collector for GitHub repositories, PRs, and commits."""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.token = integration_config.get("access_token")
        self.org_name = integration_config.get("github_org")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    async def test_connection(self) -> bool:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.BASE_URL}/user",
                headers=self.headers
            ) as resp:
                return resp.status == 200
    
    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        stats = {
            "repos_synced": 0,
            "prs_synced": 0,
            "commits_synced": 0,
            "reviews_synced": 0,
            "errors": 0
        }
        
        async with aiohttp.ClientSession() as session:
            # Sync repositories
            repos = await self._fetch_repositories(session)
            for repo in repos:
                try:
                    await self._sync_repository(session, repo)
                    stats["repos_synced"] += 1
                    
                    # Sync PRs for this repo
                    pr_count = await self._sync_pull_requests(session, repo, full_sync)
                    stats["prs_synced"] += pr_count
                    
                    # Sync commits
                    commit_count = await self._sync_commits(session, repo, full_sync)
                    stats["commits_synced"] += commit_count
                    
                except Exception as e:
                    stats["errors"] += 1
                    print(f"Error syncing repo {repo['full_name']}: {e}")
        
        return stats
    
    async def _fetch_repositories(self, session: aiohttp.ClientSession) -> List[Dict]:
        repos = []
        page = 1
        
        while True:
            async with session.get(
                f"{self.BASE_URL}/orgs/{self.org_name}/repos",
                headers=self.headers,
                params={"page": page, "per_page": 100}
            ) as resp:
                if resp.status != 200:
                    break
                data = await resp.json()
                if not data:
                    break
                repos.extend(data)
                page += 1
        
        return repos
    
    async def _sync_repository(self, session: aiohttp.ClientSession, repo: Dict):
        conn = self.get_db()
        cursor = conn.cursor()
        
        repo_id = secrets.token_hex(16)
        
        cursor.execute("""
            INSERT INTO repositories (id, organization_id, integration_id, external_id, name, full_name, url, default_branch, language)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, external_id) DO UPDATE SET
                name = excluded.name,
                full_name = excluded.full_name,
                url = excluded.url,
                default_branch = excluded.default_branch,
                language = excluded.language,
                updated_at = CURRENT_TIMESTAMP
        """, (repo_id, self.org_id, self.integration_id, str(repo["id"]),
              repo["name"], repo["full_name"], repo["html_url"],
              repo.get("default_branch", "main"), repo.get("language")))
        
        conn.commit()
        conn.close()
    
    async def _sync_pull_requests(
        self, 
        session: aiohttp.ClientSession, 
        repo: Dict,
        full_sync: bool
    ) -> int:
        conn = self.get_db()
        cursor = conn.cursor()
        
        # Get internal repo ID
        cursor.execute(
            "SELECT id FROM repositories WHERE external_id = ? AND organization_id = ?",
            (str(repo["id"]), self.org_id)
        )
        repo_row = cursor.fetchone()
        if not repo_row:
            conn.close()
            return 0
        
        internal_repo_id = repo_row["id"]
        count = 0
        page = 1
        
        while True:
            params = {
                "state": "all",
                "sort": "updated",
                "direction": "desc",
                "page": page,
                "per_page": 100
            }
            
            async with session.get(
                f"{self.BASE_URL}/repos/{repo['full_name']}/pulls",
                headers=self.headers,
                params=params
            ) as resp:
                if resp.status != 200:
                    break
                prs = await resp.json()
                if not prs:
                    break
                
                for pr in prs:
                    await self._save_pull_request(cursor, internal_repo_id, pr)
                    count += 1
                
                # For incremental sync, stop after first page
                if not full_sync:
                    break
                    
                page += 1
        
        conn.commit()
        conn.close()
        return count
    
    async def _save_pull_request(self, cursor, repo_id: str, pr: Dict):
        pr_id = secrets.token_hex(16)
        
        # Detect AI-assisted PRs from labels or title patterns
        ai_assisted = self._detect_ai_assisted(pr)
        ai_tool = self._detect_ai_tool(pr)
        
        # Calculate complexity score (simplified TrueThroughput)
        complexity = self._calculate_complexity(pr)
        
        cursor.execute("""
            INSERT INTO pull_requests 
            (id, repository_id, external_id, number, title, state, is_draft,
             created_at, merged_at, closed_at, additions, deletions, changed_files,
             ai_assisted, ai_tool_used, complexity_score, labels, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(repository_id, external_id) DO UPDATE SET
                title = excluded.title,
                state = excluded.state,
                merged_at = excluded.merged_at,
                closed_at = excluded.closed_at,
                additions = excluded.additions,
                deletions = excluded.deletions,
                changed_files = excluded.changed_files,
                ai_assisted = excluded.ai_assisted,
                complexity_score = excluded.complexity_score,
                updated_at = CURRENT_TIMESTAMP
        """, (
            pr_id, repo_id, str(pr["id"]), pr["number"], pr["title"],
            "merged" if pr.get("merged_at") else pr["state"],
            pr.get("draft", False),
            pr["created_at"], pr.get("merged_at"), pr.get("closed_at"),
            pr.get("additions", 0), pr.get("deletions", 0), pr.get("changed_files", 0),
            ai_assisted, ai_tool, complexity,
            json.dumps([l["name"] for l in pr.get("labels", [])]),
            json.dumps({"url": pr["html_url"]})
        ))
    
    def _detect_ai_assisted(self, pr: Dict) -> bool:
        """Detect if PR was AI-assisted based on signals."""
        signals = [
            "copilot" in pr.get("title", "").lower(),
            "claude" in pr.get("title", "").lower(),
            "ai-generated" in pr.get("title", "").lower(),
            "ai-assisted" in pr.get("title", "").lower(),
            any("ai" in l["name"].lower() for l in pr.get("labels", [])),
            any("copilot" in l["name"].lower() for l in pr.get("labels", [])),
        ]
        return any(signals)
    
    def _detect_ai_tool(self, pr: Dict) -> Optional[str]:
        """Detect which AI tool was used."""
        title = pr.get("title", "").lower()
        labels = [l["name"].lower() for l in pr.get("labels", [])]
        
        if "copilot" in title or any("copilot" in l for l in labels):
            return "copilot"
        if "claude" in title or any("claude" in l for l in labels):
            return "claude_code"
        if "cursor" in title or any("cursor" in l for l in labels):
            return "cursor"
        return None
    
    def _calculate_complexity(self, pr: Dict) -> float:
        """Calculate complexity score for TrueThroughput metric."""
        additions = pr.get("additions", 0)
        deletions = pr.get("deletions", 0)
        changed_files = pr.get("changed_files", 1)
        
        # Logarithmic scaling for lines changed
        lines_score = (additions + deletions) ** 0.5
        
        # File spread factor
        file_factor = min(changed_files / 5, 2.0)
        
        # Base complexity
        complexity = lines_score * (1 + file_factor * 0.2)
        
        return round(complexity, 2)
    
    async def _sync_commits(
        self, 
        session: aiohttp.ClientSession, 
        repo: Dict,
        full_sync: bool
    ) -> int:
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id FROM repositories WHERE external_id = ? AND organization_id = ?",
            (str(repo["id"]), self.org_id)
        )
        repo_row = cursor.fetchone()
        if not repo_row:
            conn.close()
            return 0
        
        internal_repo_id = repo_row["id"]
        count = 0
        
        # Get commits from last 30 days (or all for full sync)
        since = None if full_sync else (datetime.utcnow() - timedelta(days=30)).isoformat()
        
        params = {"per_page": 100}
        if since:
            params["since"] = since
        
        async with session.get(
            f"{self.BASE_URL}/repos/{repo['full_name']}/commits",
            headers=self.headers,
            params=params
        ) as resp:
            if resp.status != 200:
                conn.close()
                return 0
            
            commits = await resp.json()
            
            for commit in commits:
                commit_id = secrets.token_hex(16)
                commit_data = commit.get("commit", {})
                
                # Detect AI-generated commits
                ai_generated, ai_confidence = self._detect_ai_commit(commit)
                
                cursor.execute("""
                    INSERT INTO commits
                    (id, repository_id, sha, message, authored_at, committed_at, 
                     ai_generated, ai_confidence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(repository_id, sha) DO NOTHING
                """, (
                    commit_id, internal_repo_id, commit["sha"],
                    commit_data.get("message", "")[:500],
                    commit_data.get("author", {}).get("date"),
                    commit_data.get("committer", {}).get("date"),
                    ai_generated, ai_confidence
                ))
                count += 1
        
        conn.commit()
        conn.close()
        return count
    
    def _detect_ai_commit(self, commit: Dict) -> tuple:
        """Detect if commit was AI-generated."""
        message = commit.get("commit", {}).get("message", "").lower()
        
        # Patterns that suggest AI generation
        ai_patterns = [
            r"generated by.*ai",
            r"copilot",
            r"claude",
            r"ai-generated",
            r"auto-generated",
        ]
        
        for pattern in ai_patterns:
            if re.search(pattern, message):
                return True, 0.9
        
        # Check for suspicious patterns (very generic commit messages)
        generic_patterns = [
            r"^update \w+$",
            r"^fix \w+$",
            r"^add \w+$",
        ]
        
        for pattern in generic_patterns:
            if re.match(pattern, message):
                return False, 0.3
        
        return False, 0.1


# ============================================================================
# GitLab Collector
# ============================================================================

class GitLabCollector(BaseCollector):
    """Collector for GitLab repositories, MRs, and commits."""
    
    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.base_url = integration_config.get("gitlab_url", "https://gitlab.com")
        self.token = integration_config.get("access_token")
        self.group_id = integration_config.get("group_id")
        self.headers = {"PRIVATE-TOKEN": self.token}
    
    async def test_connection(self) -> bool:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}/api/v4/user",
                headers=self.headers
            ) as resp:
                return resp.status == 200
    
    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        stats = {"repos_synced": 0, "mrs_synced": 0, "commits_synced": 0, "errors": 0}
        
        async with aiohttp.ClientSession() as session:
            # Fetch projects from group
            projects = await self._fetch_projects(session)
            
            for project in projects:
                try:
                    await self._sync_project(session, project)
                    stats["repos_synced"] += 1
                    
                    # Sync merge requests
                    mr_count = await self._sync_merge_requests(session, project, full_sync)
                    stats["mrs_synced"] += mr_count
                    
                except Exception as e:
                    stats["errors"] += 1
                    print(f"Error syncing project {project['path_with_namespace']}: {e}")
        
        return stats
    
    async def _fetch_projects(self, session: aiohttp.ClientSession) -> List[Dict]:
        projects = []
        page = 1
        
        endpoint = f"{self.base_url}/api/v4/groups/{self.group_id}/projects"
        
        while True:
            async with session.get(
                endpoint,
                headers=self.headers,
                params={"page": page, "per_page": 100, "include_subgroups": True}
            ) as resp:
                if resp.status != 200:
                    break
                data = await resp.json()
                if not data:
                    break
                projects.extend(data)
                page += 1
        
        return projects
    
    async def _sync_project(self, session: aiohttp.ClientSession, project: Dict):
        conn = self.get_db()
        cursor = conn.cursor()
        
        repo_id = secrets.token_hex(16)
        
        cursor.execute("""
            INSERT INTO repositories 
            (id, organization_id, integration_id, external_id, name, full_name, url, default_branch)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, external_id) DO UPDATE SET
                name = excluded.name,
                full_name = excluded.full_name,
                updated_at = CURRENT_TIMESTAMP
        """, (
            repo_id, self.org_id, self.integration_id, str(project["id"]),
            project["name"], project["path_with_namespace"], project["web_url"],
            project.get("default_branch", "main")
        ))
        
        conn.commit()
        conn.close()
    
    async def _sync_merge_requests(
        self, 
        session: aiohttp.ClientSession, 
        project: Dict,
        full_sync: bool
    ) -> int:
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id FROM repositories WHERE external_id = ? AND organization_id = ?",
            (str(project["id"]), self.org_id)
        )
        repo_row = cursor.fetchone()
        if not repo_row:
            conn.close()
            return 0
        
        internal_repo_id = repo_row["id"]
        count = 0
        
        params = {"state": "all", "per_page": 100}
        if not full_sync:
            params["updated_after"] = (datetime.utcnow() - timedelta(days=7)).isoformat()
        
        async with session.get(
            f"{self.base_url}/api/v4/projects/{project['id']}/merge_requests",
            headers=self.headers,
            params=params
        ) as resp:
            if resp.status != 200:
                conn.close()
                return 0
            
            mrs = await resp.json()
            
            for mr in mrs:
                pr_id = secrets.token_hex(16)
                
                state = "merged" if mr.get("merged_at") else mr["state"]
                
                cursor.execute("""
                    INSERT INTO pull_requests
                    (id, repository_id, external_id, number, title, state,
                     created_at, merged_at, closed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(repository_id, external_id) DO UPDATE SET
                        title = excluded.title,
                        state = excluded.state,
                        merged_at = excluded.merged_at,
                        updated_at = CURRENT_TIMESTAMP
                """, (
                    pr_id, internal_repo_id, str(mr["id"]), mr["iid"], mr["title"],
                    state, mr["created_at"], mr.get("merged_at"), mr.get("closed_at")
                ))
                count += 1
        
        conn.commit()
        conn.close()
        return count


# ============================================================================
# Gerrit Collector
# ============================================================================

class GerritCollector(BaseCollector):
    """Collector for Gerrit code review system.

    Gerrit is a web-based code review tool built on Git. It tracks:
    - Changes (equivalent to PRs/MRs)
    - Patchsets (revisions of changes)
    - Reviews and approvals
    - Projects/repositories
    """

    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.base_url = integration_config.get("gerrit_url", "").rstrip("/")
        self.username = integration_config.get("username")
        self.password = integration_config.get("password")  # HTTP password from Gerrit settings
        self.project_prefix = integration_config.get("project_prefix", "")  # Filter projects

    async def test_connection(self) -> bool:
        """Test Gerrit API connection."""
        auth = aiohttp.BasicAuth(self.username, self.password)
        async with aiohttp.ClientSession() as session:
            # Gerrit returns )]}' prefix for JSON responses
            async with session.get(
                f"{self.base_url}/a/accounts/self",
                auth=auth
            ) as resp:
                return resp.status == 200

    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        """Sync Gerrit data: projects and changes."""
        stats = {
            "projects_synced": 0,
            "changes_synced": 0,
            "patchsets_synced": 0,
            "errors": 0
        }

        auth = aiohttp.BasicAuth(self.username, self.password)
        async with aiohttp.ClientSession() as session:
            # Sync projects
            projects = await self._fetch_projects(session, auth)
            for project_name, project_info in projects.items():
                try:
                    if self.project_prefix and not project_name.startswith(self.project_prefix):
                        continue

                    await self._sync_project(project_name, project_info)
                    stats["projects_synced"] += 1

                    # Sync changes for this project
                    change_count = await self._sync_changes(session, auth, project_name, full_sync)
                    stats["changes_synced"] += change_count

                except Exception as e:
                    stats["errors"] += 1
                    print(f"Error syncing Gerrit project {project_name}: {e}")

        return stats

    async def _fetch_projects(self, session: aiohttp.ClientSession, auth) -> Dict:
        """Fetch all projects from Gerrit."""
        async with session.get(
            f"{self.base_url}/a/projects/",
            auth=auth
        ) as resp:
            if resp.status != 200:
                return {}

            # Remove Gerrit's XSSI protection prefix
            text = await resp.text()
            if text.startswith(")]}'"):
                text = text[4:]

            return json.loads(text)

    async def _sync_project(self, project_name: str, project_info: Dict):
        """Save a Gerrit project as a repository."""
        conn = self.get_db()
        cursor = conn.cursor()

        repo_id = secrets.token_hex(16)

        cursor.execute("""
            INSERT INTO repositories
            (id, organization_id, integration_id, external_id, name, full_name, url, default_branch)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, external_id) DO UPDATE SET
                name = excluded.name,
                full_name = excluded.full_name,
                updated_at = CURRENT_TIMESTAMP
        """, (
            repo_id, self.org_id, self.integration_id, project_name,
            project_name.split("/")[-1], project_name,
            f"{self.base_url}/q/project:{project_name}",
            project_info.get("HEAD", "refs/heads/master").replace("refs/heads/", "")
        ))

        conn.commit()
        conn.close()

    async def _sync_changes(
        self,
        session: aiohttp.ClientSession,
        auth,
        project_name: str,
        full_sync: bool
    ) -> int:
        """Sync Gerrit changes (equivalent to pull requests)."""
        conn = self.get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM repositories WHERE external_id = ? AND organization_id = ?",
            (project_name, self.org_id)
        )
        repo_row = cursor.fetchone()
        if not repo_row:
            conn.close()
            return 0

        internal_repo_id = repo_row["id"]
        count = 0

        # Build query for changes
        query_parts = [f"project:{project_name}"]
        if not full_sync:
            # Only get changes from last 30 days
            query_parts.append("-age:30d")

        query = "+".join(query_parts)

        async with session.get(
            f"{self.base_url}/a/changes/",
            auth=auth,
            params={
                "q": query,
                "n": 500,  # Max changes per request
                "o": ["CURRENT_REVISION", "DETAILED_LABELS", "DETAILED_ACCOUNTS"]
            }
        ) as resp:
            if resp.status != 200:
                conn.close()
                return 0

            text = await resp.text()
            if text.startswith(")]}'"):
                text = text[4:]

            changes = json.loads(text)

            for change in changes:
                pr_id = secrets.token_hex(16)

                # Map Gerrit status to PR state
                status = change.get("status", "NEW")
                if status == "MERGED":
                    state = "merged"
                elif status == "ABANDONED":
                    state = "closed"
                else:
                    state = "open"

                # Detect AI-assisted changes
                ai_assisted = self._detect_ai_assisted(change)
                ai_tool = self._detect_ai_tool(change)

                # Calculate complexity
                complexity = self._calculate_complexity(change)

                cursor.execute("""
                    INSERT INTO pull_requests
                    (id, repository_id, external_id, number, title, state, is_draft,
                     created_at, merged_at, additions, deletions, changed_files,
                     ai_assisted, ai_tool_used, complexity_score, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(repository_id, external_id) DO UPDATE SET
                        title = excluded.title,
                        state = excluded.state,
                        merged_at = excluded.merged_at,
                        additions = excluded.additions,
                        deletions = excluded.deletions,
                        updated_at = CURRENT_TIMESTAMP
                """, (
                    pr_id, internal_repo_id, str(change["_number"]), change["_number"],
                    change.get("subject", ""),
                    state,
                    change.get("work_in_progress", False),
                    change.get("created"),
                    change.get("submitted") if status == "MERGED" else None,
                    change.get("insertions", 0),
                    change.get("deletions", 0),
                    len(change.get("current_revision", {}).get("files", {})) if "current_revision" in change else 0,
                    ai_assisted, ai_tool, complexity,
                    json.dumps({"change_id": change.get("change_id"), "url": f"{self.base_url}/c/{project_name}/+/{change['_number']}"})
                ))
                count += 1

        conn.commit()
        conn.close()
        return count

    def _detect_ai_assisted(self, change: Dict) -> bool:
        """Detect if change was AI-assisted."""
        subject = change.get("subject", "").lower()
        topic = change.get("topic", "").lower() if change.get("topic") else ""

        ai_signals = [
            "copilot" in subject, "claude" in subject, "ai-generated" in subject,
            "ai-assisted" in subject, "copilot" in topic, "claude" in topic
        ]
        return any(ai_signals)

    def _detect_ai_tool(self, change: Dict) -> Optional[str]:
        """Detect which AI tool was used."""
        text = f"{change.get('subject', '')} {change.get('topic', '')}".lower()

        if "copilot" in text:
            return "copilot"
        if "claude" in text:
            return "claude_code"
        if "cursor" in text:
            return "cursor"
        return None

    def _calculate_complexity(self, change: Dict) -> float:
        """Calculate complexity score."""
        insertions = change.get("insertions", 0)
        deletions = change.get("deletions", 0)

        lines_score = (insertions + deletions) ** 0.5
        return round(lines_score, 2)


# ============================================================================
# Gitolite Collector
# ============================================================================

class GitoliteCollector(BaseCollector):
    """Collector for Gitolite-managed Git repositories.

    Gitolite is a Git hosting solution that provides access control.
    Since Gitolite doesn't have a web API, this collector:
    - Connects via SSH to enumerate repositories
    - Clones/fetches repos to analyze commits
    - Parses git log for commit history

    Note: Requires SSH access to the Gitolite server.
    """

    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.gitolite_host = integration_config.get("gitolite_host")  # e.g., git@gitolite.example.com
        self.ssh_key_path = integration_config.get("ssh_key_path", "~/.ssh/id_rsa")
        self.repos_path = integration_config.get("repos_path", "/tmp/aegis-gitolite")  # Local clone path
        self.repo_filter = integration_config.get("repo_filter", "")  # Regex to filter repos

    async def test_connection(self) -> bool:
        """Test SSH connection to Gitolite server."""
        import subprocess
        try:
            # Gitolite info command lists accessible repos
            result = subprocess.run(
                ["ssh", "-i", self.ssh_key_path, self.gitolite_host, "info"],
                capture_output=True, text=True, timeout=30
            )
            return result.returncode == 0 and "hello" in result.stdout.lower()
        except Exception:
            return False

    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        """Sync Gitolite repositories and commits."""
        import subprocess
        import os

        stats = {
            "repos_synced": 0,
            "commits_synced": 0,
            "errors": 0
        }

        # Ensure repos path exists
        os.makedirs(self.repos_path, exist_ok=True)

        # Get list of repos from Gitolite
        repos = await self._get_repo_list()

        for repo_name in repos:
            try:
                # Filter repos if pattern specified
                if self.repo_filter:
                    if not re.match(self.repo_filter, repo_name):
                        continue

                # Sync repository metadata
                await self._sync_repository(repo_name)
                stats["repos_synced"] += 1

                # Clone or fetch the repository
                repo_path = os.path.join(self.repos_path, repo_name.replace("/", "_"))
                await self._clone_or_fetch(repo_name, repo_path)

                # Sync commits
                commit_count = await self._sync_commits(repo_name, repo_path, full_sync)
                stats["commits_synced"] += commit_count

            except Exception as e:
                stats["errors"] += 1
                print(f"Error syncing Gitolite repo {repo_name}: {e}")

        return stats

    async def _get_repo_list(self) -> List[str]:
        """Get list of accessible repositories from Gitolite."""
        import subprocess

        result = subprocess.run(
            ["ssh", "-i", self.ssh_key_path, self.gitolite_host, "info"],
            capture_output=True, text=True, timeout=60
        )

        if result.returncode != 0:
            return []

        repos = []
        for line in result.stdout.split("\n"):
            # Gitolite info output: " R W    repo-name" or " R      repo-name"
            line = line.strip()
            if line and not line.startswith("hello"):
                parts = line.split()
                if len(parts) >= 2:
                    # Last part is the repo name
                    repo_name = parts[-1]
                    if repo_name not in ["@all", "gitolite-admin", "testing"]:
                        repos.append(repo_name)

        return repos

    async def _sync_repository(self, repo_name: str):
        """Save a Gitolite repository."""
        conn = self.get_db()
        cursor = conn.cursor()

        repo_id = secrets.token_hex(16)

        cursor.execute("""
            INSERT INTO repositories
            (id, organization_id, integration_id, external_id, name, full_name, url, default_branch)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, external_id) DO UPDATE SET
                name = excluded.name,
                updated_at = CURRENT_TIMESTAMP
        """, (
            repo_id, self.org_id, self.integration_id, repo_name,
            repo_name.split("/")[-1], repo_name,
            f"{self.gitolite_host}:{repo_name}",
            "master"  # Default, will be updated after clone
        ))

        conn.commit()
        conn.close()

    async def _clone_or_fetch(self, repo_name: str, repo_path: str):
        """Clone or fetch a repository."""
        import subprocess
        import os

        git_url = f"{self.gitolite_host}:{repo_name}"
        env = os.environ.copy()
        env["GIT_SSH_COMMAND"] = f"ssh -i {self.ssh_key_path} -o StrictHostKeyChecking=no"

        if os.path.exists(os.path.join(repo_path, ".git")):
            # Fetch updates
            subprocess.run(
                ["git", "-C", repo_path, "fetch", "--all"],
                env=env, capture_output=True, timeout=300
            )
        else:
            # Clone repo
            subprocess.run(
                ["git", "clone", "--bare", git_url, repo_path],
                env=env, capture_output=True, timeout=600
            )

    async def _sync_commits(self, repo_name: str, repo_path: str, full_sync: bool) -> int:
        """Sync commits from a Gitolite repository."""
        import subprocess
        import os

        if not os.path.exists(repo_path):
            return 0

        conn = self.get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM repositories WHERE external_id = ? AND organization_id = ?",
            (repo_name, self.org_id)
        )
        repo_row = cursor.fetchone()
        if not repo_row:
            conn.close()
            return 0

        internal_repo_id = repo_row["id"]
        count = 0

        # Get git log
        since_arg = [] if full_sync else ["--since=30 days ago"]

        result = subprocess.run(
            ["git", "-C", repo_path, "log", "--all", "--format=%H|%an|%ae|%at|%s"] + since_arg,
            capture_output=True, text=True, timeout=120
        )

        if result.returncode != 0:
            conn.close()
            return 0

        for line in result.stdout.strip().split("\n"):
            if not line:
                continue

            parts = line.split("|", 4)
            if len(parts) < 5:
                continue

            sha, author_name, author_email, timestamp, message = parts

            commit_id = secrets.token_hex(16)
            commit_date = datetime.fromtimestamp(int(timestamp)).isoformat()

            # Detect AI-generated commits
            ai_generated, ai_confidence = self._detect_ai_commit(message)

            cursor.execute("""
                INSERT INTO commits
                (id, repository_id, sha, message, authored_at, committed_at,
                 author_name, author_email, ai_generated, ai_confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(repository_id, sha) DO NOTHING
            """, (
                commit_id, internal_repo_id, sha, message[:500],
                commit_date, commit_date, author_name, author_email,
                ai_generated, ai_confidence
            ))
            count += 1

        conn.commit()
        conn.close()
        return count

    def _detect_ai_commit(self, message: str) -> tuple:
        """Detect if commit was AI-generated."""
        message_lower = message.lower()

        ai_patterns = [
            r"generated by.*ai", r"copilot", r"claude",
            r"ai-generated", r"auto-generated"
        ]

        for pattern in ai_patterns:
            if re.search(pattern, message_lower):
                return True, 0.9

        return False, 0.1


# ============================================================================
# Jira Collector
# ============================================================================

class JiraCollector(BaseCollector):
    """Collector for Jira issues and projects."""
    
    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.base_url = integration_config.get("jira_url")
        self.email = integration_config.get("email")
        self.api_token = integration_config.get("api_token")
        self.project_keys = integration_config.get("project_keys", [])
    
    async def test_connection(self) -> bool:
        auth = aiohttp.BasicAuth(self.email, self.api_token)
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}/rest/api/3/myself",
                auth=auth
            ) as resp:
                return resp.status == 200
    
    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        stats = {"issues_synced": 0, "errors": 0}
        auth = aiohttp.BasicAuth(self.email, self.api_token)
        
        async with aiohttp.ClientSession() as session:
            for project_key in self.project_keys:
                try:
                    count = await self._sync_project_issues(session, auth, project_key, full_sync)
                    stats["issues_synced"] += count
                except Exception as e:
                    stats["errors"] += 1
                    print(f"Error syncing Jira project {project_key}: {e}")
        
        return stats
    
    async def _sync_project_issues(
        self, 
        session: aiohttp.ClientSession, 
        auth: aiohttp.BasicAuth,
        project_key: str,
        full_sync: bool
    ) -> int:
        conn = self.get_db()
        cursor = conn.cursor()
        count = 0
        start_at = 0
        
        # JQL query
        jql = f"project = {project_key}"
        if not full_sync:
            jql += " AND updated >= -7d"
        jql += " ORDER BY updated DESC"
        
        while True:
            async with session.get(
                f"{self.base_url}/rest/api/3/search",
                auth=auth,
                params={
                    "jql": jql,
                    "startAt": start_at,
                    "maxResults": 100,
                    "fields": "summary,status,issuetype,priority,assignee,reporter,created,resolutiondate,timeestimate,timespent,labels"
                }
            ) as resp:
                if resp.status != 200:
                    break
                
                data = await resp.json()
                issues = data.get("issues", [])
                
                if not issues:
                    break
                
                for issue in issues:
                    await self._save_issue(cursor, issue)
                    count += 1
                
                start_at += len(issues)
                
                if start_at >= data.get("total", 0):
                    break
        
        conn.commit()
        conn.close()
        return count
    
    async def _save_issue(self, cursor, issue: Dict):
        issue_id = secrets.token_hex(16)
        fields = issue.get("fields", {})
        
        # Map Jira status to generic status
        status_name = fields.get("status", {}).get("name", "Unknown")
        
        # Determine issue type
        issue_type = fields.get("issuetype", {}).get("name", "task").lower()
        if "bug" in issue_type:
            issue_type = "bug"
        elif "story" in issue_type:
            issue_type = "story"
        elif "epic" in issue_type:
            issue_type = "epic"
        else:
            issue_type = "task"
        
        cursor.execute("""
            INSERT INTO issues
            (id, organization_id, integration_id, external_id, key, title, type, status,
             priority, created_at, completed_at, time_estimate_hours, time_spent_hours, labels)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, external_id) DO UPDATE SET
                title = excluded.title,
                status = excluded.status,
                completed_at = excluded.completed_at,
                time_spent_hours = excluded.time_spent_hours,
                updated_at = CURRENT_TIMESTAMP
        """, (
            issue_id, self.org_id, self.integration_id, issue["id"], issue["key"],
            fields.get("summary", ""),
            issue_type,
            status_name,
            fields.get("priority", {}).get("name"),
            fields.get("created"),
            fields.get("resolutiondate"),
            (fields.get("timeestimate") or 0) / 3600,  # Convert seconds to hours
            (fields.get("timespent") or 0) / 3600,
            json.dumps(fields.get("labels", []))
        ))


# ============================================================================
# Claude Code Collector
# ============================================================================

class ClaudeCodeCollector(BaseCollector):
    """
    Collector for Claude Code CLI usage.
    
    This collector reads from local log files generated by the Claude Code CLI
    or from a centralized telemetry endpoint if configured.
    """
    
    def __init__(self, db_path: str, integration_config: Dict[str, Any]):
        super().__init__(db_path, integration_config)
        self.log_paths = integration_config.get("log_paths", [])
        self.telemetry_endpoint = integration_config.get("telemetry_endpoint")
    
    async def test_connection(self) -> bool:
        # Check if log paths exist or telemetry endpoint is reachable
        if self.telemetry_endpoint:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.telemetry_endpoint}/health") as resp:
                    return resp.status == 200
        return len(self.log_paths) > 0
    
    async def sync(self, full_sync: bool = False) -> Dict[str, int]:
        stats = {"sessions_synced": 0, "errors": 0}
        
        if self.telemetry_endpoint:
            stats = await self._sync_from_telemetry(full_sync)
        else:
            stats = await self._sync_from_logs(full_sync)
        
        return stats
    
    async def _sync_from_telemetry(self, full_sync: bool) -> Dict[str, int]:
        """Sync from centralized telemetry endpoint."""
        stats = {"sessions_synced": 0, "errors": 0}
        
        async with aiohttp.ClientSession() as session:
            params = {}
            if not full_sync:
                params["since"] = (datetime.utcnow() - timedelta(days=1)).isoformat()
            
            async with session.get(
                f"{self.telemetry_endpoint}/sessions",
                params=params
            ) as resp:
                if resp.status != 200:
                    stats["errors"] += 1
                    return stats
                
                sessions = await resp.json()
                conn = self.get_db()
                cursor = conn.cursor()
                
                for session_data in sessions:
                    await self._save_session(cursor, session_data)
                    stats["sessions_synced"] += 1
                
                conn.commit()
                conn.close()
        
        return stats
    
    async def _sync_from_logs(self, full_sync: bool) -> Dict[str, int]:
        """Sync from local log files."""
        stats = {"sessions_synced": 0, "errors": 0}
        
        import os
        
        conn = self.get_db()
        cursor = conn.cursor()
        
        for log_path in self.log_paths:
            if not os.path.exists(log_path):
                continue
            
            try:
                with open(log_path, 'r') as f:
                    for line in f:
                        try:
                            session_data = json.loads(line)
                            await self._save_session(cursor, session_data)
                            stats["sessions_synced"] += 1
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                stats["errors"] += 1
                print(f"Error reading log {log_path}: {e}")
        
        conn.commit()
        conn.close()
        return stats
    
    async def _save_session(self, cursor, session_data: Dict):
        """Save a Claude Code session to the database."""
        session_id = secrets.token_hex(16)
        
        # Map email to developer ID
        developer_email = session_data.get("user_email")
        developer_id = None
        
        if developer_email:
            cursor.execute(
                "SELECT id FROM developers WHERE email = ? AND organization_id = ?",
                (developer_email, self.org_id)
            )
            dev_row = cursor.fetchone()
            if dev_row:
                developer_id = dev_row["id"]
        
        if not developer_id:
            return
        
        session_date = session_data.get("date", datetime.utcnow().strftime("%Y-%m-%d"))
        
        cursor.execute("""
            INSERT INTO ai_tool_sessions
            (id, developer_id, tool, session_date, session_count, total_duration_minutes,
             prompts_count, completions_accepted, completions_rejected, lines_generated, ide)
            VALUES (?, ?, 'claude_code', ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(developer_id, tool, session_date) DO UPDATE SET
                session_count = session_count + excluded.session_count,
                total_duration_minutes = total_duration_minutes + excluded.total_duration_minutes,
                prompts_count = prompts_count + excluded.prompts_count,
                completions_accepted = completions_accepted + excluded.completions_accepted,
                lines_generated = lines_generated + excluded.lines_generated
        """, (
            session_id, developer_id, session_date,
            session_data.get("session_count", 1),
            session_data.get("duration_minutes", 0),
            session_data.get("prompts", 0),
            session_data.get("accepted", 0),
            session_data.get("rejected", 0),
            session_data.get("lines_generated", 0),
            session_data.get("ide", "cli")
        ))


# ============================================================================
# AI Code Detection Analyzer
# ============================================================================

class AICodeAnalyzer:
    """
    Analyzes code changes to detect AI-generated content.
    
    Uses multiple signals:
    - Commit message patterns
    - Code style consistency
    - Batch modification patterns (keystroke analysis proxy)
    - Comment patterns
    """
    
    AI_PATTERNS = [
        r"// Generated by AI",
        r"# AI-generated",
        r"\/\* Copilot \*\/",
        r"// Claude",
        r"TODO: Review AI-generated code",
    ]
    
    SUSPICIOUS_PATTERNS = [
        r"^(Add|Update|Fix|Create|Implement) \w+ (feature|function|method|class)$",
        r"^Refactor \w+$",
    ]
    
    @classmethod
    def analyze_commit(cls, message: str, diff: str = None) -> Dict[str, Any]:
        """Analyze a commit for AI generation signals."""
        result = {
            "is_ai_generated": False,
            "confidence": 0.0,
            "signals": [],
            "tool_detected": None
        }
        
        message_lower = message.lower()
        
        # Check for explicit AI mentions
        if "copilot" in message_lower:
            result["is_ai_generated"] = True
            result["confidence"] = 0.95
            result["signals"].append("explicit_copilot_mention")
            result["tool_detected"] = "copilot"
            return result
        
        if "claude" in message_lower:
            result["is_ai_generated"] = True
            result["confidence"] = 0.95
            result["signals"].append("explicit_claude_mention")
            result["tool_detected"] = "claude_code"
            return result
        
        # Check for AI patterns in message
        for pattern in cls.AI_PATTERNS:
            if re.search(pattern, message, re.IGNORECASE):
                result["is_ai_generated"] = True
                result["confidence"] = 0.85
                result["signals"].append("ai_pattern_in_message")
                return result
        
        # Check for suspicious generic patterns
        for pattern in cls.SUSPICIOUS_PATTERNS:
            if re.match(pattern, message, re.IGNORECASE):
                result["confidence"] = max(result["confidence"], 0.3)
                result["signals"].append("generic_pattern")
        
        # If diff is provided, analyze code patterns
        if diff:
            code_analysis = cls._analyze_diff(diff)
            result["confidence"] = max(result["confidence"], code_analysis["confidence"])
            result["signals"].extend(code_analysis["signals"])
        
        result["is_ai_generated"] = result["confidence"] >= 0.7
        return result
    
    @classmethod
    def _analyze_diff(cls, diff: str) -> Dict[str, Any]:
        """Analyze diff content for AI signals."""
        signals = []
        confidence = 0.0
        
        # Check for AI comment patterns
        for pattern in cls.AI_PATTERNS:
            if re.search(pattern, diff):
                signals.append("ai_comment_in_code")
                confidence = max(confidence, 0.8)
        
        # Check for unusually consistent formatting
        lines = diff.split('\n')
        added_lines = [l[1:] for l in lines if l.startswith('+') and not l.startswith('+++')]
        
        if len(added_lines) > 10:
            # Check indentation consistency
            indents = [len(l) - len(l.lstrip()) for l in added_lines if l.strip()]
            if indents and len(set(indents)) <= 2:
                signals.append("unusual_consistency")
                confidence = max(confidence, 0.4)
        
        return {"confidence": confidence, "signals": signals}


# ============================================================================
# Metrics Calculator
# ============================================================================

class MetricsCalculator:
    """Calculate derived metrics from raw data."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def get_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def calculate_daily_metrics(self, org_id: str, date: str, team_id: str = None):
        """Calculate all daily metrics for an organization/team."""
        conn = self.get_db()
        cursor = conn.cursor()
        
        metrics = {
            "organization_id": org_id,
            "team_id": team_id,
            "metric_date": date
        }
        
        # PR Throughput
        metrics["pr_throughput"] = self._calc_pr_throughput(cursor, org_id, team_id, date)
        
        # PR Cycle Time
        metrics["pr_cycle_time_hours"] = self._calc_pr_cycle_time(cursor, org_id, team_id, date)
        
        # Change Failure Rate
        metrics["change_failure_rate"] = self._calc_cfr(cursor, org_id, team_id, date)
        
        # PR Revert Rate
        metrics["pr_revert_rate"] = self._calc_revert_rate(cursor, org_id, team_id, date)
        
        # AI Metrics
        ai_metrics = self._calc_ai_metrics(cursor, org_id, team_id, date)
        metrics.update(ai_metrics)
        
        # True Throughput (complexity-weighted)
        metrics["true_throughput"] = self._calc_true_throughput(cursor, org_id, team_id, date)
        
        # Save metrics
        self._save_daily_metrics(cursor, metrics)
        
        conn.commit()
        conn.close()
        
        return metrics
    
    def _calc_pr_throughput(self, cursor, org_id: str, team_id: str, date: str) -> int:
        """Calculate number of PRs merged on date."""
        query = """
            SELECT COUNT(*) as count
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
        """
        cursor.execute(query, (org_id, date))
        return cursor.fetchone()["count"]
    
    def _calc_pr_cycle_time(self, cursor, org_id: str, team_id: str, date: str) -> float:
        """Calculate average PR cycle time in hours."""
        query = """
            SELECT AVG(
                (julianday(merged_at) - julianday(created_at)) * 24
            ) as avg_hours
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
            AND pr.merged_at IS NOT NULL
        """
        cursor.execute(query, (org_id, date))
        result = cursor.fetchone()["avg_hours"]
        return round(result, 2) if result else 0
    
    def _calc_cfr(self, cursor, org_id: str, team_id: str, date: str) -> float:
        """Calculate change failure rate."""
        # Deployments that caused incidents / total deployments
        query = """
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN caused_incident = 1 THEN 1 ELSE 0 END) as failed
            FROM deployments d
            JOIN repositories r ON d.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(d.deployed_at) = ?
        """
        cursor.execute(query, (org_id, date))
        result = cursor.fetchone()
        total = result["total"] or 1
        failed = result["failed"] or 0
        return round(failed / total, 4)
    
    def _calc_revert_rate(self, cursor, org_id: str, team_id: str, date: str) -> float:
        """Calculate PR revert rate."""
        query = """
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN was_reverted = 1 THEN 1 ELSE 0 END) as reverted
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
        """
        cursor.execute(query, (org_id, date))
        result = cursor.fetchone()
        total = result["total"] or 1
        reverted = result["reverted"] or 0
        return round(reverted / total, 4)
    
    def _calc_ai_metrics(self, cursor, org_id: str, team_id: str, date: str) -> Dict:
        """Calculate AI-related metrics."""
        # DAU
        cursor.execute("""
            SELECT COUNT(DISTINCT developer_id) as dau
            FROM ai_tool_sessions
            WHERE session_date = ?
        """, (date,))
        dau = cursor.fetchone()["dau"] or 0
        
        # AI-assisted PRs
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN ai_assisted = 1 THEN 1 ELSE 0 END) as ai_assisted
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
        """, (org_id, date))
        pr_result = cursor.fetchone()
        total_prs = pr_result["total"] or 1
        ai_prs = pr_result["ai_assisted"] or 0
        
        # AI-generated code percentage
        cursor.execute("""
            SELECT 
                SUM(additions + deletions) as total_lines,
                SUM(ai_generated_lines) as ai_lines
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
        """, (org_id, date))
        code_result = cursor.fetchone()
        total_lines = code_result["total_lines"] or 1
        ai_lines = code_result["ai_lines"] or 0
        
        return {
            "ai_dau": dau,
            "ai_assisted_prs": ai_prs,
            "ai_generated_code_pct": round((ai_lines / total_lines) * 100, 2) if total_lines > 0 else 0
        }
    
    def _calc_true_throughput(self, cursor, org_id: str, team_id: str, date: str) -> float:
        """Calculate complexity-weighted throughput."""
        query = """
            SELECT SUM(complexity_score) as total_complexity
            FROM pull_requests pr
            JOIN repositories r ON pr.repository_id = r.id
            WHERE r.organization_id = ? AND DATE(pr.merged_at) = ?
        """
        cursor.execute(query, (org_id, date))
        result = cursor.fetchone()["total_complexity"]
        return round(result, 2) if result else 0
    
    def _save_daily_metrics(self, cursor, metrics: Dict):
        """Save calculated metrics to database."""
        cursor.execute("""
            INSERT INTO daily_metrics
            (id, organization_id, team_id, metric_date, pr_throughput, pr_cycle_time_hours,
             change_failure_rate, pr_revert_rate, ai_dau, ai_assisted_prs, ai_generated_code_pct,
             true_throughput)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(organization_id, team_id, metric_date) DO UPDATE SET
                pr_throughput = excluded.pr_throughput,
                pr_cycle_time_hours = excluded.pr_cycle_time_hours,
                change_failure_rate = excluded.change_failure_rate,
                pr_revert_rate = excluded.pr_revert_rate,
                ai_dau = excluded.ai_dau,
                ai_assisted_prs = excluded.ai_assisted_prs,
                ai_generated_code_pct = excluded.ai_generated_code_pct,
                true_throughput = excluded.true_throughput
        """, (
            secrets.token_hex(16),
            metrics["organization_id"],
            metrics.get("team_id"),
            metrics["metric_date"],
            metrics.get("pr_throughput", 0),
            metrics.get("pr_cycle_time_hours", 0),
            metrics.get("change_failure_rate", 0),
            metrics.get("pr_revert_rate", 0),
            metrics.get("ai_dau", 0),
            metrics.get("ai_assisted_prs", 0),
            metrics.get("ai_generated_code_pct", 0),
            metrics.get("true_throughput", 0)
        ))
    
    def update_ai_cohorts(self, org_id: str, period_start: str, period_end: str):
        """Update AI usage cohorts for developers."""
        conn = self.get_db()
        cursor = conn.cursor()
        
        # Get all developers
        cursor.execute(
            "SELECT id FROM developers WHERE organization_id = ?",
            (org_id,)
        )
        developers = cursor.fetchall()
        
        for dev in developers:
            dev_id = dev["id"]
            
            # Calculate usage stats
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT session_date) as active_days,
                    SUM(total_duration_minutes) as total_minutes,
                    GROUP_CONCAT(DISTINCT tool) as tools
                FROM ai_tool_sessions
                WHERE developer_id = ? AND session_date BETWEEN ? AND ?
            """, (dev_id, period_start, period_end))
            
            result = cursor.fetchone()
            active_days = result["active_days"] or 0
            total_minutes = result["total_minutes"] or 0
            
            # Determine cohort
            if active_days == 0:
                cohort = "none"
            elif active_days <= 5:
                cohort = "light"
            elif active_days <= 15:
                cohort = "moderate"
            else:
                cohort = "heavy"
            
            # Save cohort
            cursor.execute("""
                INSERT INTO ai_usage_cohorts
                (id, developer_id, period_start, period_end, usage_cohort, 
                 total_sessions, total_duration_minutes, tools_used)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(developer_id, period_start, period_end) DO UPDATE SET
                    usage_cohort = excluded.usage_cohort,
                    total_sessions = excluded.total_sessions,
                    total_duration_minutes = excluded.total_duration_minutes
            """, (
                secrets.token_hex(16), dev_id, period_start, period_end,
                cohort, active_days, total_minutes,
                json.dumps((result["tools"] or "").split(","))
            ))
        
        conn.commit()
        conn.close()


# ============================================================================
# Collector Factory
# ============================================================================

def get_collector(provider: str, db_path: str, config: Dict[str, Any]) -> BaseCollector:
    """Factory function to get appropriate collector."""
    collectors = {
        "github": GitHubCollector,
        "gitlab": GitLabCollector,
        "gerrit": GerritCollector,
        "gitolite": GitoliteCollector,
        "jira": JiraCollector,
        "claude_code": ClaudeCodeCollector,
    }
    
    collector_class = collectors.get(provider)
    if not collector_class:
        raise ValueError(f"Unknown provider: {provider}")
    
    return collector_class(db_path, config)


# ============================================================================
# Sync Runner
# ============================================================================

async def run_sync(db_path: str, org_id: str, integration_id: str = None, full_sync: bool = False):
    """Run sync for all or specific integrations."""
    import sqlite3
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get integrations to sync
    if integration_id:
        cursor.execute(
            "SELECT * FROM integrations WHERE id = ? AND status = 'active'",
            (integration_id,)
        )
    else:
        cursor.execute(
            "SELECT * FROM integrations WHERE organization_id = ? AND status = 'active'",
            (org_id,)
        )
    
    integrations = cursor.fetchall()
    conn.close()
    
    results = {}
    
    for integration in integrations:
        provider = integration["provider"]
        config = json.loads(integration["config"])
        config["integration_id"] = integration["id"]
        config["organization_id"] = org_id
        
        try:
            collector = get_collector(provider, db_path, config)
            stats = await collector.sync(full_sync)
            results[integration["id"]] = {"status": "success", "stats": stats}
        except Exception as e:
            results[integration["id"]] = {"status": "error", "error": str(e)}
    
    # Calculate metrics after sync
    calculator = MetricsCalculator(db_path)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    calculator.calculate_daily_metrics(org_id, today)
    
    # Update cohorts monthly
    month_start = datetime.utcnow().replace(day=1).strftime("%Y-%m-%d")
    calculator.update_ai_cohorts(org_id, month_start, today)
    
    return results
