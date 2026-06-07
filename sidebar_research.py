"""
Sidebar Research Tracker - Show ongoing research in sidebar

Displays active/recent research sessions so user can switch between them
without losing progress.
"""

import streamlit as st
from database import ResearchLibraryDB
from datetime import datetime


def show_active_research_sidebar():
    """Display active research sessions in sidebar."""

    db = ResearchLibraryDB()

    with st.sidebar:
        st.markdown("## 📊 Active Research")
        st.divider()

        # Get active sessions
        cursor = db.conn.cursor()
        cursor.execute("""
            SELECT id, session_id, topic, status, progress_percent, current_step,
                   started_at, estimated_completion
            FROM research_sessions
            WHERE status IN ('planning', 'researching', 'synthesizing', 'saving')
            ORDER BY updated_at DESC
            LIMIT 5
        """)

        active_sessions = []
        for row in cursor.fetchall():
            active_sessions.append(dict(row))

        if not active_sessions:
            st.caption("No active research")
            return

        # Show each active session
        for session in active_sessions:
            session_id = session.get("session_id", "")
            topic = session.get("topic", "Unknown")
            progress = session.get("progress_percent", 0)
            status = session.get("status", "unknown")
            current_step = session.get("current_step", "")

            # Compact display
            with st.container(border=True):
                # Title and progress
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.caption(f"**{topic[:30]}...**" if len(topic) > 30 else f"**{topic}**")
                with col2:
                    st.caption(f"{progress}%")

                # Status and step
                status_emoji = {
                    "planning": "🧠",
                    "researching": "🔬",
                    "synthesizing": "📝",
                    "saving": "💾"
                }.get(status, "❓")

                st.caption(f"{status_emoji} {current_step[:40]}")

                # Click to view
                if st.button(
                    "👁️ View Details",
                    key=f"sidebar_view_{session_id}",
                    use_container_width=True
                ):
                    st.session_state.active_research_session = session_id
                    st.rerun()

        st.divider()

        # Recent completed
        st.markdown("## 📚 Recent Reports")

        cursor.execute("""
            SELECT id, topic, title, created_at
            FROM reports
            ORDER BY created_at DESC
            LIMIT 3
        """)

        recent = []
        for row in cursor.fetchall():
            recent.append(dict(row))

        if recent:
            for report in recent:
                st.caption(report.get("topic", "Unknown")[:30])
                if st.button(
                    "📖 Open",
                    key=f"sidebar_open_{report.get('id')}",
                    use_container_width=True
                ):
                    st.session_state.view_report_id = report.get("id")
                    st.rerun()
        else:
            st.caption("No recent reports")
