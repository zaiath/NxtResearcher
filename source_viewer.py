"""
Source Viewer - Display detailed source information and preview

Allows users to view full details about sources found during research.
"""

import streamlit as st
from datetime import datetime

def display_source_detail(source: dict):
    """
    Display detailed information about a single source.

    Args:
        source: Source dictionary with metadata
    """

    with st.container(border=True):
        # Header with title and credibility
        col1, col2 = st.columns([4, 1])

        with col1:
            st.markdown(f"### {source.get('source_title', 'Untitled Source')}")

        with col2:
            credibility = source.get('credibility_score', 0)
            if credibility >= 8:
                color = "🟢 High"
            elif credibility >= 6:
                color = "🟡 Medium"
            else:
                color = "🔴 Low"
            st.metric("Credibility", f"{credibility:.1f}/10", delta=color)

        # URL and domain
        url = source.get('url', '#')
        domain = source.get('source_domain', 'Unknown Domain')

        col1, col2 = st.columns([3, 1])
        with col1:
            if url and url != '#':
                st.markdown(f"[🔗 {domain}]({url})")
            else:
                st.caption(f"📍 {domain}")

        with col2:
            date_found = source.get('date_found')
            if date_found:
                st.caption(f"📅 {date_found}")

        st.divider()

        # Source metadata
        col1, col2, col3 = st.columns(3)

        with col1:
            if source.get('date'):
                st.metric("Source Date", source.get('date', 'N/A'))

        with col2:
            if source.get('summary'):
                st.metric("Has Summary", "Yes", delta="✓")
            else:
                st.metric("Has Summary", "No", delta="✗")

        with col3:
            if url and url != '#':
                st.metric("Accessible", "Yes", delta="✓")
            else:
                st.metric("Accessible", "No", delta="✗")

        st.divider()

        # Summary
        if source.get('summary'):
            st.markdown("#### Summary")
            st.markdown(source.get('summary'))
            st.divider()

        # Full URL for reference
        if url and url != '#':
            st.markdown("#### Full URL")
            st.code(url, language="text")

            col1, col2 = st.columns(2)
            with col1:
                st.link_button("🌐 Open in Browser", url)
            with col2:
                st.button("📋 Copy URL", key=f"copy_{source.get('id', 'unknown')}")


def render_sources_comparison(sources: list):
    """
    Render comparison view of multiple sources.

    Args:
        sources: List of source dictionaries
    """

    if not sources:
        st.info("No sources to compare")
        return

    st.subheader("📊 Sources Comparison")

    # Create comparison data
    comparison_data = []
    for source in sources:
        comparison_data.append({
            "Title": source.get('source_title', 'Unknown')[:50],
            "Domain": source.get('source_domain', 'Unknown'),
            "Credibility": f"{source.get('credibility_score', 0):.1f}",
            "Date": source.get('date_found', 'N/A')
        })

    # Display as table
    import pandas as pd
    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()


def render_source_browser(sources: list):
    """
    Render interactive source browser with filtering.

    Args:
        sources: List of source dictionaries
    """

    st.subheader("🔍 Source Browser")

    if not sources:
        st.info("No sources found")
        return

    # Filter options
    col1, col2, col3 = st.columns(3)

    with col1:
        min_credibility = st.slider(
            "Minimum Credibility",
            min_value=0.0,
            max_value=10.0,
            value=0.0,
            step=0.5
        )

    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Credibility (High→Low)", "Credibility (Low→High)", "Date (Newest)", "Date (Oldest)"]
        )

    with col3:
        search_term = st.text_input("Search sources...", placeholder="Title or domain")

    # Filter sources
    filtered_sources = []
    for source in sources:
        credibility = source.get('credibility_score', 0)
        if credibility < min_credibility:
            continue

        if search_term:
            title = source.get('source_title', '').lower()
            domain = source.get('source_domain', '').lower()
            search_lower = search_term.lower()

            if search_lower not in title and search_lower not in domain:
                continue

        filtered_sources.append(source)

    # Sort sources
    if "High→Low" in sort_by:
        filtered_sources = sorted(filtered_sources, key=lambda x: x.get('credibility_score', 0), reverse=True)
    elif "Low→High" in sort_by:
        filtered_sources = sorted(filtered_sources, key=lambda x: x.get('credibility_score', 0))
    elif "Newest" in sort_by:
        filtered_sources = sorted(filtered_sources, key=lambda x: x.get('date_found', ''), reverse=True)
    else:  # Oldest
        filtered_sources = sorted(filtered_sources, key=lambda x: x.get('date_found', ''))

    # Display filtered sources
    st.info(f"📚 Showing {len(filtered_sources)} of {len(sources)} sources")

    for idx, source in enumerate(filtered_sources, 1):
        with st.expander(f"#{idx} {source.get('source_title', 'Untitled')[:60]}...", expanded=False):
            display_source_detail(source)


def render_credibility_indicators(source: dict) -> str:
    """
    Generate visual credibility indicator for a source.

    Args:
        source: Source dictionary

    Returns:
        HTML/markdown for credibility indicator
    """

    credibility = source.get('credibility_score', 0)

    if credibility >= 9:
        return "🟢🟢🟢 Highly Credible"
    elif credibility >= 7:
        return "🟢🟢⚪ Very Credible"
    elif credibility >= 5:
        return "🟡🟡⚪ Moderately Credible"
    elif credibility >= 3:
        return "🟡⚪⚪ Somewhat Credible"
    else:
        return "🔴⚪⚪ Low Credibility"


# Example usage
if __name__ == "__main__":
    st.set_page_config(page_title="Source Viewer Test", page_icon="📚", layout="wide")

    st.title("📚 Source Viewer Test")

    # Sample sources
    sample_sources = [
        {
            "id": 1,
            "source_title": "MIT News - Artificial Intelligence Safety Research",
            "source_domain": "news.mit.edu",
            "url": "https://news.mit.edu/2024/ai-safety",
            "credibility_score": 9.5,
            "date_found": "2024-11-15",
            "date": "2024-11-10",
            "summary": "A comprehensive study from MIT researchers on the latest developments in AI safety and ethics."
        },
        {
            "id": 2,
            "source_title": "Stanford AI Index Report 2024",
            "source_domain": "aiindex.stanford.edu",
            "url": "https://aiindex.stanford.edu/report/",
            "credibility_score": 8.8,
            "date_found": "2024-11-10",
            "date": "2024-11-01",
            "summary": "Annual comprehensive report on AI trends, capabilities, and impact."
        },
        {
            "id": 3,
            "source_title": "Medium Article on AI Ethics",
            "source_domain": "medium.com",
            "url": "https://medium.com/ai-ethics",
            "credibility_score": 6.2,
            "date_found": "2024-11-14",
            "date": "2024-11-14",
            "summary": "Blog post discussing various ethical considerations in AI development."
        },
    ]

    # Test components
    st.markdown("### Single Source Detail")
    display_source_detail(sample_sources[0])

    st.divider()

    st.markdown("### Sources Comparison")
    render_sources_comparison(sample_sources)

    st.divider()

    st.markdown("### Source Browser")
    render_source_browser(sample_sources)
