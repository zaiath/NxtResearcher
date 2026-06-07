"""
Status Display - Streamlit UI components for showing research progress

Shows real-time status, progress bar, logs, completion, and errors.
Includes cancel button, notifications, and time estimation.
"""

import streamlit as st
from datetime import datetime, timedelta
from research_runner import get_research_status, get_research_logs, cancel_research
from report_preview import show_report_preview, show_live_research_log, show_completion_summary


def display_research_status(session_id: str):
    """
    Display real-time research status with progress, logs, and completion.

    Args:
        session_id: Research session ID
    """

    # Get status
    status = get_research_status(session_id)

    if not status:
        st.error(f"Research session {session_id[:8]} not found")
        return

    # ======= STATUS HEADER =======
    col1, col2, col3 = st.columns([2, 2, 2])

    status_text = status.get("status", "unknown").upper()
    status_emoji = {
        "queued": "⏳",
        "planning": "🧠",
        "researching": "🔬",
        "synthesizing": "📝",
        "saving": "💾",
        "completed": "✅",
        "error": "❌"
    }.get(status_text.lower(), "❓")

    with col1:
        st.metric("Status", f"{status_emoji} {status_text}")

    with col2:
        progress = status.get("progress_percent", 0)
        st.metric("Progress", f"{progress}%")

    with col3:
        if status.get("status") == "completed":
            st.metric("Result", "✅ Ready")
        elif status.get("status") == "error":
            st.metric("Result", "❌ Failed")
        else:
            st.metric("Result", "🔄 Running")

    st.divider()

    # ======= PROGRESS BAR WITH CONTROLS =======
    col1, col2, col3 = st.columns([3, 1, 1])

    with col1:
        progress_val = status.get("progress_percent", 0) / 100.0
        st.progress(progress_val, text=f"{status.get('progress_percent', 0)}% Complete")

    with col2:
        # Refresh button
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()

    with col3:
        # Cancel button
        if status.get("status") not in ["completed", "error"]:
            if st.button("🛑 Cancel", use_container_width=True):
                cancel_research(session_id)
                st.warning("Research cancelled")
                st.rerun()

    # ======= CURRENT STEP =======
    current_step = status.get("current_step", "Initializing...")
    current_agent = status.get("current_agent", 0)
    total_agents = status.get("total_agents", 0)

    st.markdown(f"### 🔄 Current: {current_step}")
    if total_agents > 0:
        st.caption(f"Agent {current_agent}/{total_agents}")

    st.divider()

    # ======= TIMELINE =======
    col1, col2, col3 = st.columns(3)

    started = status.get("started_at")
    completed = status.get("completed_at")

    with col1:
        if started:
            start_time = datetime.fromisoformat(started).strftime("%H:%M:%S")
            st.caption(f"⏱️ Started: {start_time}")
        else:
            st.caption("⏱️ Not started")

    with col2:
        # Calculate and show estimated completion
        if status.get("status") not in ["completed", "error"]:
            progress = status.get("progress_percent", 0)
            if progress > 0 and started:
                start_dt = datetime.fromisoformat(started)
                elapsed = (datetime.now() - start_dt).total_seconds()
                estimated_total = (elapsed / progress * 100) if progress > 0 else 300
                est_remaining = int(estimated_total - elapsed)
                est_complete_time = datetime.now() + timedelta(seconds=est_remaining)
                est_time_str = est_complete_time.strftime("%H:%M:%S")
                st.caption(f"⏰ Est. Complete: {est_time_str}")
            else:
                st.caption("⏰ Calculating time...")
        elif completed:
            comp_time = datetime.fromisoformat(completed).strftime("%H:%M:%S")
            st.caption(f"✓ Completed: {comp_time}")

    with col3:
        if started:
            start_dt = datetime.fromisoformat(started)
            now = datetime.now()
            elapsed = (now - start_dt).total_seconds()
            mins = int(elapsed // 60)
            secs = int(elapsed % 60)
            st.caption(f"⏳ Elapsed: {mins}m {secs}s")

    st.divider()

    # ======= TABS: PREVIEW & LOGS =======
    tab_status, tab_preview, tab_logs = st.tabs(["📊 Status", "📄 Preview", "📋 Logs"])

    with tab_status:
        st.markdown("### Current Activity")
        current_step = status.get("current_step", "Initializing...")
        st.info(f"🔄 {current_step}")

        if status.get("total_agents", 0) > 0:
            st.markdown(f"""
            **Progress Details:**
            - Current Agent: {status.get('current_agent', 0)}/{status.get('total_agents', 0)}
            - Overall Progress: {status.get('progress_percent', 0)}%
            - Status: {status.get('status', 'unknown').upper()}
            """)

    with tab_preview:
        if status.get("status") == "completed":
            show_completion_summary(session_id, status.get('final_report_id'))
        else:
            show_report_preview(session_id)

    with tab_logs:
        show_live_research_log(session_id, max_lines=20)

    st.divider()

    # ======= ERROR DISPLAY =======
    error_msg = status.get("error_message")
    if error_msg:
        st.error(f"⚠️ **Error**: {error_msg}")

    # ======= COMPLETION DISPLAY =======
    if status.get("status") == "completed":
        # Show confetti/celebration
        st.balloons()
        st.success("✅ Research Complete!")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Report ID", status.get('final_report_id', 'N/A'))
        with col2:
            if completed:
                comp_time = datetime.fromisoformat(completed)
                duration = (comp_time - datetime.fromisoformat(started)).total_seconds()
                mins = int(duration // 60)
                st.metric("Total Time", f"{mins}m {int(duration % 60)}s")

        st.divider()

        st.markdown(f"""
        ### 📊 Research Summary
        - **Topic**: {status.get('topic')}
        - **Report ID**: {status.get('final_report_id')}
        - **Status**: ✅ Ready to View

        ### Next Steps:
        1. Click "View in Library" below
        2. Search for your topic
        3. Download PDF or read markdown
        """)

        st.divider()

        # Completion buttons
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📖 View in Library", use_container_width=True):
                st.session_state.view_report_id = status.get('final_report_id')
                st.info("📖 Go to the Library tab to view your research!")

        with col2:
            if st.button("📝 Start New Research", use_container_width=True):
                st.session_state.active_research_session = None
                st.rerun()

        with col3:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()

    # Auto-refresh if still running
    if status.get("status") not in ["completed", "error"]:
        st.markdown("---")
        st.caption("⏳ Auto-refreshing every 2 seconds...")
        st.session_state.auto_refresh = True


def display_quick_status(session_id: str):
    """
    Display compact status bar (for sidebar or header).

    Args:
        session_id: Research session ID
    """

    status = get_research_status(session_id)

    if not status:
        st.warning(f"Research {session_id[:8]}: Not found")
        return

    status_text = status.get("status", "unknown").upper()
    progress = status.get("progress_percent", 0)
    topic = status.get("topic", "Unknown")
    current_step = status.get("current_step", "")

    if status_text == "COMPLETED":
        st.success(f"✅ **{topic}** - Complete!")
    elif status_text == "ERROR":
        st.error(f"❌ **{topic}** - Failed")
    else:
        st.info(f"🔄 **{topic}** ({progress}%) - {current_step}")
