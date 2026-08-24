"""SQLite Database Persistence Service.

Handles:
- User Profile storage & retrieval
- Saved / Bookmarked Opportunities
- Workflow Execution History & Audit Logs
- Notification Logs & Preferences
"""
import json
import sqlite3
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

from config.settings import settings
from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.workflow import OpportunityReport, WorkflowResult, WorkflowParameters
from src.models.notification import NotificationLog

logger = logging.getLogger(__name__)


class DatabaseService:
    """Thread-safe SQLite database manager for application state persistence."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.sqlite_db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Create a connection with row factory enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Create tables if they do not exist."""
        # Ensure parent folder exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # User Profiles table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    data_json TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Saved Opportunities table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS saved_opportunities (
                    id TEXT PRIMARY KEY,
                    opportunity_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    organization TEXT NOT NULL,
                    category TEXT NOT NULL,
                    overall_score REAL NOT NULL,
                    urgency TEXT,
                    source_url TEXT,
                    report_json TEXT NOT NULL,
                    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT DEFAULT ''
                )
            """)
            
            # Workflow Run History table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    workflow_id TEXT PRIMARY KEY,
                    timestamp TIMESTAMP NOT NULL,
                    search_query TEXT,
                    candidates_count INTEGER DEFAULT 0,
                    accepted_count INTEGER DEFAULT 0,
                    duration_seconds REAL DEFAULT 0.0,
                    status TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
            """)
            
            # Notification Logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notification_logs (
                    id TEXT PRIMARY KEY,
                    channel TEXT NOT NULL,
                    title TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    error_message TEXT,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()

    # --- Profile Operations ---

    def save_user_profile(self, profile: UserProfile) -> None:
        """Insert or update user profile."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO user_profiles (id, name, data_json, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    data_json = excluded.data_json,
                    updated_at = excluded.updated_at
            """, (profile.id, profile.name, profile.model_dump_json(), datetime.utcnow().isoformat()))
            conn.commit()

    def get_user_profile(self, profile_id: str = "user_default") -> Optional[UserProfile]:
        """Fetch user profile by ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT data_json FROM user_profiles WHERE id = ?", (profile_id,))
            row = cursor.fetchone()
            if row:
                return UserProfile.model_validate_json(row["data_json"])
        return None

    # --- Saved Opportunity Operations ---

    def save_opportunity_report(self, report: OpportunityReport, notes: str = "") -> None:
        """Bookmark an opportunity report."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO saved_opportunities 
                (id, opportunity_id, title, organization, category, overall_score, urgency, source_url, report_json, saved_at, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report.id,
                report.opportunity.id,
                report.opportunity.title,
                report.opportunity.organization,
                report.opportunity.category.value,
                report.score.overall_score,
                report.score.urgency.value,
                report.opportunity.source_url,
                report.model_dump_json(),
                datetime.utcnow().isoformat(),
                notes
            ))
            conn.commit()

    def get_saved_opportunities(self) -> List[OpportunityReport]:
        """Retrieve all bookmarked opportunity reports."""
        reports: List[OpportunityReport] = []
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT report_json FROM saved_opportunities ORDER BY saved_at DESC")
            for row in cursor.fetchall():
                try:
                    reports.append(OpportunityReport.model_validate_json(row["report_json"]))
                except Exception as e:
                    logger.warning(f"Error deserializing saved report: {e}")
        return reports

    def is_opportunity_saved(self, report_id: str) -> bool:
        """Check if an opportunity is already saved."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM saved_opportunities WHERE id = ?", (report_id,))
            return cursor.fetchone() is not None

    def delete_saved_opportunity(self, report_id: str) -> bool:
        """Remove a saved opportunity."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM saved_opportunities WHERE id = ?", (report_id,))
            conn.commit()
            return cursor.rowcount > 0

    # --- Workflow Run History Operations ---

    def save_workflow_run(self, result: WorkflowResult) -> None:
        """Save a complete workflow run to audit history."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO workflow_runs 
                (workflow_id, timestamp, search_query, candidates_count, accepted_count, duration_seconds, status, result_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                result.workflow_id,
                result.timestamp.isoformat(),
                result.parameters.search_query,
                result.candidate_count,
                result.accepted_reports_count,
                result.execution_duration_seconds,
                result.status,
                result.model_dump_json()
            ))
            conn.commit()

    def get_recent_workflow_runs(self, limit: int = 20) -> List[WorkflowResult]:
        """Fetch past workflow executions."""
        runs: List[WorkflowResult] = []
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT result_json FROM workflow_runs ORDER BY timestamp DESC LIMIT ?", (limit,))
            for row in cursor.fetchall():
                try:
                    runs.append(WorkflowResult.model_validate_json(row["result_json"]))
                except Exception as e:
                    logger.warning(f"Error deserializing workflow run: {e}")
        return runs

    # --- Notification Log Operations ---

    def log_notification(self, log: NotificationLog) -> None:
        """Insert notification log entry."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO notification_logs (id, channel, title, recipient, success, error_message, sent_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                log.id,
                log.channel.value,
                log.title,
                log.recipient,
                1 if log.success else 0,
                log.error_message,
                log.sent_at.isoformat()
            ))
            conn.commit()


# Singleton database instance
db = DatabaseService()
