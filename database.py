"""
Database Layer for Research Library

Stores all research reports, sources, facts, and metadata.
Allows browsing, searching, and retrieving past research.
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# Database path
DB_PATH = "research_library.db"


class ResearchLibraryDB:
    """Manages the research library database."""

    def __init__(self, db_path: str = DB_PATH):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None
        self.init_database()

    def init_database(self):
        """Create database and tables if they don't exist."""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()

        # Table 1: Research Reports
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                title TEXT NOT NULL,
                abstract TEXT,
                markdown_content TEXT,
                total_words INTEGER,
                sources_used INTEGER,
                total_citations INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Table 1.5: Research Sessions (REAL-TIME STATUS TRACKING)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS research_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                topic TEXT NOT NULL,
                status TEXT DEFAULT 'queued',
                current_agent INTEGER DEFAULT 0,
                total_agents INTEGER DEFAULT 0,
                progress_percent INTEGER DEFAULT 0,
                current_step TEXT,
                started_at TIMESTAMP,
                estimated_completion TIMESTAMP,
                completed_at TIMESTAMP,
                error_message TEXT,
                final_report_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (final_report_id) REFERENCES reports(id)
            )
        """)

        # Table 1.6: Research Logs (LIVE LOG OF EXECUTION)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS research_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                level TEXT,
                agent_number INTEGER,
                agent_name TEXT,
                message TEXT,
                FOREIGN KEY (session_id) REFERENCES research_sessions(session_id)
            )
        """)

        # Table 2: Sources
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                source_domain TEXT,
                source_title TEXT,
                url TEXT,
                credibility_score REAL,
                date_found TEXT,
                summary TEXT,
                FOREIGN KEY (report_id) REFERENCES reports(id)
            )
        """)

        # Table 3: Verified Facts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS verified_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                fact_text TEXT,
                confidence_score REAL,
                num_sources INTEGER,
                source_citations TEXT,
                FOREIGN KEY (report_id) REFERENCES reports(id)
            )
        """)

        # Table 4: Research Sessions (metadata)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS research_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                topic TEXT,
                agents_used TEXT,
                total_sources INTEGER,
                execution_time_seconds REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (report_id) REFERENCES reports(id)
            )
        """)

        self.conn.commit()
        logger.info(f"Database initialized: {self.db_path}")

    def save_report(self, topic: str, title: str, abstract: str,
                   markdown_content: str, total_words: int,
                   sources_used: int, total_citations: int) -> int:
        """
        Save a research report to database.

        Args:
            topic: Research topic
            title: Report title
            abstract: Abstract text
            markdown_content: Full markdown report
            total_words: Word count
            sources_used: Number of sources
            total_citations: Number of citations

        Returns:
            Report ID
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO reports
            (topic, title, abstract, markdown_content, total_words, sources_used, total_citations)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (topic, title, abstract, markdown_content, total_words, sources_used, total_citations))

        self.conn.commit()
        report_id = cursor.lastrowid

        logger.info(f"Report saved: ID {report_id}, Topic: {topic}")
        return report_id

    def save_sources(self, report_id: int, sources: List[Dict]):
        """
        Save sources for a report.

        Args:
            report_id: Report ID
            sources: List of source dicts
        """
        cursor = self.conn.cursor()

        for source in sources:
            cursor.execute("""
                INSERT INTO sources
                (report_id, source_domain, source_title, url, credibility_score, date_found, summary)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                report_id,
                source.get("source_domain"),
                source.get("source_title"),
                source.get("url"),
                source.get("credibility_score"),
                source.get("date"),
                source.get("summary", "")
            ))

        self.conn.commit()
        logger.info(f"Saved {len(sources)} sources for report {report_id}")

    def save_facts(self, report_id: int, facts: List[Dict]):
        """
        Save verified facts for a report.

        Args:
            report_id: Report ID
            facts: List of fact dicts with confidence scores
        """
        cursor = self.conn.cursor()

        for fact in facts:
            citations = json.dumps(fact.get("source_citations", []))

            cursor.execute("""
                INSERT INTO verified_facts
                (report_id, fact_text, confidence_score, num_sources, source_citations)
                VALUES (?, ?, ?, ?, ?)
            """, (
                report_id,
                fact.get("fact"),
                fact.get("confidence_score"),
                fact.get("num_sources"),
                citations
            ))

        self.conn.commit()
        logger.info(f"Saved {len(facts)} facts for report {report_id}")

    def get_all_reports(self) -> List[Dict]:
        """Get all reports in library."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, topic, title, total_words, sources_used,
                   total_citations, created_at
            FROM reports
            ORDER BY created_at DESC
        """)

        reports = []
        for row in cursor.fetchall():
            reports.append(dict(row))

        return reports

    def get_report(self, report_id: int) -> Optional[Dict]:
        """Get a specific report."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM reports WHERE id = ?
        """, (report_id,))

        row = cursor.fetchone()
        return dict(row) if row else None

    def get_report_sources(self, report_id: int) -> List[Dict]:
        """Get all sources for a report."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM sources
            WHERE report_id = ?
            ORDER BY credibility_score DESC
        """, (report_id,))

        sources = []
        for row in cursor.fetchall():
            sources.append(dict(row))

        return sources

    def get_report_facts(self, report_id: int, min_confidence: float = 6.0) -> List[Dict]:
        """Get verified facts for a report."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM verified_facts
            WHERE report_id = ? AND confidence_score >= ?
            ORDER BY confidence_score DESC
        """, (report_id, min_confidence))

        facts = []
        for row in cursor.fetchall():
            fact_dict = dict(row)
            # Parse JSON citations
            fact_dict["source_citations"] = json.loads(fact_dict.get("source_citations", "[]"))
            facts.append(fact_dict)

        return facts

    def search_reports(self, query: str) -> List[Dict]:
        """Search reports by topic or title."""
        cursor = self.conn.cursor()
        search_term = f"%{query}%"
        cursor.execute("""
            SELECT id, topic, title, total_words, sources_used,
                   total_citations, created_at
            FROM reports
            WHERE topic LIKE ? OR title LIKE ?
            ORDER BY created_at DESC
        """, (search_term, search_term))

        reports = []
        for row in cursor.fetchall():
            reports.append(dict(row))

        return reports

    def get_library_stats(self) -> Dict:
        """Get overall library statistics."""
        cursor = self.conn.cursor()

        # Total reports
        cursor.execute("SELECT COUNT(*) as count FROM reports")
        total_reports = cursor.fetchone()["count"]

        # Total sources
        cursor.execute("SELECT COUNT(*) as count FROM sources")
        total_sources = cursor.fetchone()["count"]

        # Total facts
        cursor.execute("SELECT COUNT(*) as count FROM verified_facts")
        total_facts = cursor.fetchone()["count"]

        # Total words
        cursor.execute("SELECT SUM(total_words) as total FROM reports")
        total_words = cursor.fetchone()["total"] or 0

        # Total citations
        cursor.execute("SELECT SUM(total_citations) as total FROM reports")
        total_citations = cursor.fetchone()["total"] or 0

        return {
            "total_reports": total_reports,
            "total_sources": total_sources,
            "total_facts": total_facts,
            "total_words": total_words,
            "total_citations": total_citations
        }

    def create_research_session(self, session_id: str, topic: str, total_agents: int) -> bool:
        """Create a new research session for tracking progress."""
        cursor = self.conn.cursor()
        try:
            now = datetime.now()
            # Estimate: ~5 minutes per agent + 2 min overhead
            estimated_minutes = (total_agents * 5) + 2
            estimated_completion = now + timedelta(minutes=estimated_minutes)

            cursor.execute("""
                INSERT INTO research_sessions
                (session_id, topic, status, total_agents, started_at, estimated_completion)
                VALUES (?, ?, 'running', ?, ?, ?)
            """, (session_id, topic, total_agents, now, estimated_completion))
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error creating research session: {e}")
            return False

    def update_session_status(self, session_id: str, status: str, agent_num: int = 0,
                             step: str = "", progress: int = 0):
        """Update research session status."""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                UPDATE research_sessions
                SET status = ?, current_agent = ?, current_step = ?,
                    progress_percent = ?, updated_at = ?
                WHERE session_id = ?
            """, (status, agent_num, step, progress, datetime.now(), session_id))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error updating session status: {e}")

    def add_research_log(self, session_id: str, level: str, message: str,
                        agent_num: int = 0, agent_name: str = ""):
        """Add log entry for research execution."""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO research_logs
                (session_id, timestamp, level, agent_number, agent_name, message)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session_id, datetime.now(), level, agent_num, agent_name, message))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error adding research log: {e}")

    def get_session_status(self, session_id: str) -> Optional[Dict]:
        """Get current status of a research session."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM research_sessions WHERE session_id = ?
        """, (session_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_session_logs(self, session_id: str) -> List[Dict]:
        """Get all logs for a research session."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT timestamp, level, agent_number, agent_name, message
            FROM research_logs
            WHERE session_id = ?
            ORDER BY timestamp ASC
        """, (session_id,))
        logs = []
        for row in cursor.fetchall():
            logs.append(dict(row))
        return logs

    def complete_session(self, session_id: str, report_id: int = None, error_msg: str = ""):
        """Mark research session as complete."""
        cursor = self.conn.cursor()
        status = "error" if error_msg else "completed"
        try:
            cursor.execute("""
                UPDATE research_sessions
                SET status = ?, completed_at = ?,
                    final_report_id = ?, error_message = ?, updated_at = ?
                WHERE session_id = ?
            """, (status, datetime.now(), report_id, error_msg, datetime.now(), session_id))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error completing session: {e}")

    def get_report_by_id(self, report_id: int) -> Optional[Dict]:
        """Get a report by ID."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM reports WHERE id = ?
        """, (report_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


# Example usage
if __name__ == "__main__":
    db = ResearchLibraryDB()

    # Get stats
    stats = db.get_library_stats()
    print("\nLibrary Statistics:")
    print(f"  Reports: {stats['total_reports']}")
    print(f"  Sources: {stats['total_sources']}")
    print(f"  Facts: {stats['total_facts']}")
    print(f"  Total words: {stats['total_words']}")

    # List all reports
    reports = db.get_all_reports()
    print(f"\nReports in library: {len(reports)}")
    for report in reports[:5]:  # Show first 5
        print(f"  - {report['topic']} ({report['total_words']} words)")

    db.close()
