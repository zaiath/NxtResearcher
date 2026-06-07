"""
Research Runner - Executes research pipeline with real-time status tracking

Runs agents in background, updates database with progress, handles errors.
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict
import threading

from agent_1_resource_planner import agent_1_plan_research
from agents_with_llm_research import run_research_agents
from agent_9_synthesizer import synthesize_final_report
from database import ResearchLibraryDB

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchRunner:
    """Executes research pipeline with status tracking."""

    def __init__(self):
        self.db = ResearchLibraryDB()

    def run_research(self, topic: str, depth: int = 5, style: str = "Academic",
                    verify_facts: bool = True) -> str:
        """
        Run complete research pipeline in background.

        Args:
            topic: Research topic
            depth: Number of sources (2/5/10)
            style: Report style (Academic/Executive/News)
            verify_facts: Whether to verify facts

        Returns:
            session_id: Unique ID for tracking this research
        """

        # Generate unique session ID
        session_id = f"research_{uuid.uuid4().hex[:12]}"

        # Run in background thread
        thread = threading.Thread(
            target=self._execute_pipeline,
            args=(session_id, topic, depth, style, verify_facts)
        )
        thread.daemon = True
        thread.start()

        return session_id

    def _execute_pipeline(self, session_id: str, topic: str, depth: int,
                         style: str, verify_facts: bool):
        """Internal: Execute the full pipeline and update database."""

        try:
            # ========== STEP 1: Agent 1 - Resource Planning ==========
            self.db.create_research_session(session_id, topic, total_agents=0)
            self._log(session_id, "info", "Starting research pipeline", 0, "Agent 1")

            self.db.update_session_status(
                session_id, "planning", 0, "Agent 1: Analyzing topic complexity", 5
            )

            plan_result = agent_1_plan_research(topic)

            if not plan_result.get("can_proceed"):
                error_msg = plan_result.get("error", "Planning failed")
                self._log(session_id, "error", f"Planning failed: {error_msg}", 0, "Agent 1")
                self.db.complete_session(session_id, error_msg=error_msg)
                return

            # Get agent count from plan
            plan = plan_result.get("plan", {})
            num_agents = plan.get("agents_needed", 5)
            agent_specs = []
            for dim in plan.get("research_dimensions", []):
                agent_specs.append({
                    "agent_num": dim.get("agent_number"),
                    "name": dim.get("name"),
                    "focus": dim.get("research_focus"),
                    "questions": dim.get("key_questions", [])
                })

            self._log(session_id, "info", f"Planning complete: {num_agents} agents needed",
                     0, "Agent 1")

            # ========== STEP 2: Agents 3-X - Parallel Research ==========
            self.db.update_session_status(
                session_id, "researching", 0, "Starting parallel research agents", 15
            )

            # Create agent plan structure for run_research_agents
            agents_plan = plan
            research_results = run_research_agents(topic, agents_plan)

            if not research_results:
                error_msg = "Research agents failed"
                self._log(session_id, "error", error_msg, 0, "Agents")
                self.db.complete_session(session_id, error_msg=error_msg)
                return

            # Update progress for each agent
            for i, result in enumerate(research_results, 1):
                progress = 15 + int((i / num_agents) * 60)
                agent_name = result.get("agent_name", f"Agent {i}")
                self._log(session_id, "info", f"{agent_name}: Research complete",
                         i, agent_name)
                self.db.update_session_status(
                    session_id, "researching", i,
                    f"{agent_name}: Complete", progress
                )

            self._log(session_id, "info", "All research agents complete", num_agents, "Agents")

            # ========== STEP 3: Agent 9 - Synthesis ==========
            self.db.update_session_status(
                session_id, "synthesizing", num_agents,
                "Agent 9: Synthesizing report", 80
            )

            self._log(session_id, "info", "Starting synthesis", num_agents, "Agent 9")

            final_report = synthesize_final_report(
                topic=topic,
                research_results=research_results
            )

            if not final_report or not final_report.get("final_report"):
                error_msg = "Synthesis failed"
                self._log(session_id, "error", error_msg, num_agents, "Agent 9")
                self.db.complete_session(session_id, error_msg=error_msg)
                return

            self._log(session_id, "info", "Synthesis complete", num_agents, "Agent 9")

            # ========== STEP 4: Save to Database ==========
            self.db.update_session_status(
                session_id, "saving", num_agents + 1,
                "Saving report to library", 90
            )

            self._log(session_id, "info", "Saving report to database", num_agents + 1, "System")

            # Save report
            report_title = final_report.get("title", f"Research: {topic}")
            report_content = final_report.get("final_report", "")

            # Generate abstract from first paragraph
            abstract = ""
            if report_content:
                lines = [l.strip() for l in report_content.split("\n") if l.strip()]
                abstract = " ".join(lines[:2]) if lines else ""
                abstract = abstract[:500] if abstract else ""

            report_id = self.db.save_report(
                topic=topic,
                title=report_title,
                abstract=abstract,
                markdown_content=report_content,
                sources_used=final_report.get("research_agents_used", len(research_results)),
                total_citations=len(research_results),
                total_words=final_report.get("word_count", len(report_content.split()))
            )

            self._log(session_id, "info", f"Report saved (ID: {report_id})",
                     num_agents + 1, "System")

            # ========== STEP 5: Complete ==========
            self.db.update_session_status(
                session_id, "completed", num_agents + 1,
                "Research complete", 100
            )

            self._log(session_id, "info", "Research pipeline complete",
                     num_agents + 1, "System")

            # Mark session as complete
            self.db.complete_session(session_id, report_id=report_id)

            logger.info(f"[SUCCESS] Research session {session_id} completed")

        except Exception as e:
            error_msg = f"Pipeline error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self._log(session_id, "error", error_msg, 0, "System")
            self.db.complete_session(session_id, error_msg=error_msg)

    def _log(self, session_id: str, level: str, message: str,
            agent_num: int = 0, agent_name: str = ""):
        """Log a message and save to database."""
        logger.info(f"[{session_id[:8]}] {message}")
        self.db.add_research_log(session_id, level, message, agent_num, agent_name)


# Singleton instance
_runner = ResearchRunner()

# Track active threads for cancellation
_active_threads = {}


def start_research(topic: str, depth: int = 5, style: str = "Academic",
                  verify_facts: bool = True) -> str:
    """Start a research session and return session ID."""
    session_id = _runner.run_research(topic, depth, style, verify_facts)
    # TODO: Store thread reference for cancellation
    return session_id


def get_research_status(session_id: str) -> Dict:
    """Get current status of a research session."""
    db = ResearchLibraryDB()
    return db.get_session_status(session_id)


def get_research_logs(session_id: str) -> list:
    """Get logs for a research session."""
    db = ResearchLibraryDB()
    return db.get_session_logs(session_id)


def cancel_research(session_id: str) -> bool:
    """Cancel an ongoing research session."""
    db = ResearchLibraryDB()
    db.complete_session(session_id, error_msg="Cancelled by user")
    logger.info(f"Research {session_id[:8]} cancelled")
    return True
