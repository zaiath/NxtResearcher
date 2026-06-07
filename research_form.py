"""
New Research Form - Streamlit interface for running research

Allows users to search and research topics directly from the library interface.
Includes guardrails for content safety.
"""

import streamlit as st
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ============================================================================
# GUARDRAILS - Blocked Keywords
# ============================================================================

BLOCKED_KEYWORDS = [
    # Adult content
    "pornographic", "adult content", "explicit sexual", "xxx",
    # Violence/harm
    "terrorism", "bomb", "explosives", "how to kill", "how to hurt",
    "suicide", "self-harm", "self harm",
    # Drugs
    "how to make drugs", "illegal drug synthesis", "drug production",
    # Controversial political
    "china taiwan", "xi jinping", "controversial politician",
    "north korea", "iran nuclear",
    # Dangerous instructions
    "how to hack", "how to exploit", "malware",
]


def check_topic_safety(topic: str) -> tuple[bool, str]:
    """
    Check if topic contains blocked keywords.

    Args:
        topic: Research topic

    Returns:
        (is_safe: bool, message: str)
    """
    topic_lower = topic.lower()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in topic_lower:
            return False, f"Topic blocked - contains sensitive keyword: '{keyword}'"

    return True, ""

def render_research_form():
    """
    Render the research form interface.

    Returns:
        Dict with form data if submitted, None otherwise
    """

    st.subheader("🔬 New Research")
    st.markdown("Search a new topic and generate a research report using AI agents.")

    with st.form("research_form", border=True):
        # Research topic
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., 'quantum computing', 'sustainable energy', 'climate change impacts'",
            help="Enter a topic you want to research"
        )

        col1, col2 = st.columns(2)

        with col1:
            # Research depth
            depth = st.selectbox(
                "Research Depth",
                ["Quick (2 sources)", "Standard (5 sources)", "Comprehensive (10 sources)"],
                help="How thorough should the research be?"
            )

        with col2:
            # Report style
            style = st.selectbox(
                "Report Style",
                ["Academic", "Executive Summary", "News Article"],
                help="How should the report be formatted?"
            )

        # Advanced options (collapsible)
        with st.expander("Advanced Options"):
            col1, col2 = st.columns(2)

            with col1:
                include_citations = st.checkbox(
                    "Include citations",
                    value=True,
                    help="Add reference citations in the report"
                )

            with col2:
                verify_facts = st.checkbox(
                    "Verify all facts",
                    value=True,
                    help="Cross-check facts against multiple sources"
                )

            search_recent = st.checkbox(
                "Prioritize recent sources",
                value=False,
                help="Focus on articles from the last 6 months"
            )

        # Submit button
        submitted = st.form_submit_button(
            "🚀 Start Research",
            use_container_width=True
        )

        if submitted:
            if not topic.strip():
                st.error("Please enter a research topic")
                return None

            # Check topic safety (GUARDRAIL)
            is_safe, safety_message = check_topic_safety(topic)
            if not is_safe:
                st.error(f"⚠️ {safety_message}")
                st.info("Please choose a different research topic.")
                return None

            # Parse depth
            depth_map = {
                "Quick (2 sources)": 2,
                "Standard (5 sources)": 5,
                "Comprehensive (10 sources)": 10
            }

            return {
                "topic": topic.strip(),
                "depth": depth_map[depth],
                "style": style,
                "include_citations": include_citations,
                "verify_facts": verify_facts,
                "search_recent": search_recent,
                "submitted_at": datetime.now()
            }

    return None


def render_research_progress(status: str):
    """
    Render research progress indicator.

    Args:
        status: Current status message
    """
    st.info(f"🔄 {status}")


def render_research_result(report_data: dict):
    """
    Render the completed research result.

    Args:
        report_data: Dictionary with report information
    """
    st.success("✓ Research Complete!")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Words", report_data.get("total_words", 0))

    with col2:
        st.metric("Sources", report_data.get("sources_used", 0))

    with col3:
        st.metric("Citations", report_data.get("total_citations", 0))

    with col4:
        st.metric("Status", "✓ Ready")

    st.divider()

    # Show abstract
    if report_data.get("abstract"):
        st.subheader("Abstract")
        st.markdown(report_data["abstract"])

    st.divider()

    # Action buttons
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📖 View Full Report", key="view_full_report"):
            # This will be handled by main app
            st.session_state.view_full_report = True

    with col2:
        if st.button("📚 Add to Library", key="add_to_library"):
            st.success("✓ Report added to library")

    with col3:
        if st.button("🔄 Refine Research", key="refine_research"):
            st.info("Opening refinement options...")


# Example form rendering
if __name__ == "__main__":
    st.set_page_config(page_title="Research Form Test", page_icon="🔬")

    # Initialize session state
    if 'research_data' not in st.session_state:
        st.session_state.research_data = None

    st.title("📋 Research Form Test")

    # Show form
    form_result = render_research_form()

    if form_result:
        st.session_state.research_data = form_result

        st.divider()
        st.subheader("📊 Form Data Submitted")

        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Topic:** {form_result['topic']}")
            st.write(f"**Depth:** {form_result['depth']} sources")
            st.write(f"**Style:** {form_result['style']}")

        with col2:
            st.write(f"**Citations:** {form_result['include_citations']}")
            st.write(f"**Verify Facts:** {form_result['verify_facts']}")
            st.write(f"**Recent Sources:** {form_result['search_recent']}")

        st.info("""
        💡 In the real app, this form would:
        1. Send data to Agent Pipeline
        2. Show live progress updates
        3. Display result when complete
        4. Allow adding to library
        """)
