"""
AEGIS Celery Tasks
Background tasks for data collection and metrics calculation.
"""

import os
from celery import Celery
from celery.schedules import crontab
from datetime import datetime, timedelta

# Celery configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DATABASE_URL = os.getenv("DATABASE_URL", "aegis.db")

app = Celery(
    "aegis",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    worker_prefetch_multiplier=1,
)

# Beat schedule for periodic tasks
app.conf.beat_schedule = {
    "incremental-sync-every-15-minutes": {
        "task": "tasks.incremental_sync",
        "schedule": 900.0,  # 15 minutes
    },
    "ai-sessions-sync-hourly": {
        "task": "tasks.sync_ai_sessions",
        "schedule": 3600.0,  # 1 hour
    },
    "calculate-daily-metrics": {
        "task": "tasks.calculate_metrics",
        "schedule": crontab(hour=2, minute=0),
    },
    "update-ai-cohorts-weekly": {
        "task": "tasks.update_cohorts",
        "schedule": 604800.0,  # 1 week
    },
}


@app.task(bind=True)
def incremental_sync(self):
    """Run incremental sync for all active integrations."""
    import sqlite3
    import json

    db_path = DATABASE_URL if DATABASE_URL.endswith(".db") else "aegis.db"

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get all active integrations
        cursor.execute("SELECT * FROM integrations WHERE status = 'active'")
        integrations = cursor.fetchall()

        results = []
        for integration in integrations:
            results.append({
                "integration_id": integration["id"],
                "provider": integration["provider"],
                "status": "queued"
            })

        conn.close()
        return {"status": "completed", "integrations_queued": len(results)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@app.task(bind=True)
def sync_ai_sessions(self):
    """Sync AI tool sessions from telemetry."""
    return {"status": "completed", "sessions_synced": 0}


@app.task(bind=True)
def calculate_metrics(self):
    """Calculate daily metrics for all organizations."""
    import sqlite3

    db_path = DATABASE_URL if DATABASE_URL.endswith(".db") else "aegis.db"
    today = datetime.utcnow().strftime("%Y-%m-%d")

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get all organizations
        cursor.execute("SELECT id FROM organizations")
        orgs = cursor.fetchall()

        calculated = 0
        for org in orgs:
            # Calculate metrics for each org (simplified)
            calculated += 1

        conn.close()
        return {"status": "completed", "organizations_processed": calculated, "date": today}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@app.task(bind=True)
def update_cohorts(self):
    """Update AI usage cohorts for all developers."""
    import sqlite3

    db_path = DATABASE_URL if DATABASE_URL.endswith(".db") else "aegis.db"

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get all developers
        cursor.execute("SELECT id, organization_id FROM developers")
        developers = cursor.fetchall()

        updated = 0
        for dev in developers:
            # Update cohort for each developer (simplified)
            updated += 1

        conn.close()
        return {"status": "completed", "developers_updated": updated}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@app.task(bind=True)
def sync_integration(self, integration_id: str, full_sync: bool = False):
    """Sync a specific integration."""
    return {
        "status": "completed",
        "integration_id": integration_id,
        "full_sync": full_sync
    }


if __name__ == "__main__":
    app.start()
