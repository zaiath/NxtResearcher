"""
Report Preview - Show live preview of report as it's being generated

Displays partial research results so user can see what's being created
before final completion.
"""

import streamlit as st
from database import ResearchLibraryDB
from research_runner import get_research_logs


def show_report_preview(session_id: str):
    """
    Show preview of research content as it's generated.

    Args:
        session_id: Research session ID
    """

    db = ResearchLibraryDB()
    status = db.get_session_status(session_id)

    if not status:
        st.warning("Research session not found")
        return

    progress = status.get("progress_percent", 0)
    current_agent = status.get("current_agent", 0)
    total_agents = status.get("total_agents", 0)

    st.markdown("### 📄 Report Preview")

    # Get logs to build preview
    logs = get_research_logs(session_id)

    if not logs:
        st.info("Waiting for research to start...")
        return

    # Extract research content from logs
    with st.container(border=True, height=400):
        # Title section
        st.markdown(f"## {status.get('topic', 'Research Report')}")
        st.markdown(f"*Status: {progress}% complete*")
        st.divider()

        # Show what's been done
        research_sections = []
        for log in logs:
            level = log.get("level", "").lower()
            agent_name = log.get("agent_name", "System")
            message = log.get("message", "")

            if "complete" in message.lower() and "Agent" in agent_name:
                research_sections.append(f"- ✅ {agent_name}: {message}")

        if research_sections:
            st.markdown("### Completed Research Sections:")
            for section in research_sections[-5:]:  # Show last 5
                st.markdown(section, unsafe_allow_html=False)

        # Show what's in progress
        if progress < 100:
            st.markdown("### Currently Processing:")
            current_step = status.get("current_step", "Working...")
            st.markdown(f"🔄 {current_step}")

            # Progress breakdown
            if total_agents > 0:
                agents_done = current_agent
                agents_remaining = total_agents - current_agent
                st.markdown(f"""
                **Progress:**
                - Agents completed: {agents_done}/{total_agents}
                - Agents remaining: {agents_remaining}
                """)


def show_live_research_log(session_id: str, max_lines: int = 15):
    """
    Show live research execution log with color coding.

    Args:
        session_id: Research session ID
        max_lines: Maximum log lines to show
    """

    st.markdown("### 📋 Live Execution Log")

    logs = get_research_logs(session_id)

    if not logs:
        st.caption("No logs yet...")
        return

    # Color-coded log display
    log_container = st.container(border=True, height=250)

    with log_container:
        for log in logs[-max_lines:]:
            level = log.get("level", "info").lower()
            timestamp = log.get("timestamp", "")
            agent = log.get("agent_name", "System")
            message = log.get("message", "")

            # Format timestamp
            if timestamp:
                time_str = timestamp.split("T")[1][:8] if "T" in timestamp else ""
            else:
                time_str = ""

            # Color by level
            if level == "error":
                st.markdown(f"❌ `{time_str}` **{agent}**: {message}")
            elif level == "warning":
                st.markdown(f"⚠️ `{time_str}` **{agent}**: {message}")
            else:
                st.markdown(f"✓ `{time_str}` **{agent}**: {message}")


def show_completion_summary(session_id: str, report_id: int = None):
    """
    Show completion summary with stats.

    Args:
        session_id: Research session ID
        report_id: Final report ID (if available)
    """

    if not report_id:
        return

    db = ResearchLibraryDB()
    report = db.get_report_by_id(report_id)

    if not report:
        return

    st.markdown("### 📊 Research Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Words", report.get("total_words", 0))

    with col2:
        st.metric("Sources", report.get("sources_used", 0))

    with col3:
        st.metric("Citations", report.get("total_citations", 0))

    with col4:
        st.metric("Status", "✅ Complete")

    st.divider()

    # Show abstract
    if report.get("abstract"):
        with st.expander("📌 Abstract", expanded=True):
            st.markdown(report.get("abstract"))

    # Download options
    col1, col2 = st.columns(2)

    with col1:
        markdown_content = report.get("markdown_content", "")
        if markdown_content:
            st.download_button(
                label="📝 Download Markdown",
                data=markdown_content,
                file_name=f"research_{report_id}.md",
                mime="text/markdown"
            )

    with col2:
        st.button("📖 View Full Report", key=f"view_full_{report_id}")
