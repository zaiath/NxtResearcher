"""
Analytics Module - Charts and statistics about research library

Generate analytics visualizations about research topics, sources, and trends.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from collections import Counter
from typing import List, Dict


def render_analytics_dashboard(db):
    """
    Render complete analytics dashboard.

    Args:
        db: ResearchLibraryDB instance
    """

    st.subheader("📊 Analytics Dashboard")

    # Get all data
    reports = db.get_all_reports()
    stats = db.get_library_stats()

    if not reports:
        st.info("No reports yet. Create your first research report to see analytics.")
        return

    # ====================================================================
    # KEY METRICS
    # ====================================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Reports", len(reports), delta="research projects")

    with col2:
        avg_words = stats.get('total_words', 0) // len(reports) if len(reports) > 0 else 0
        st.metric("Avg Words/Report", f"{avg_words:,}", delta="per report")

    with col3:
        avg_sources = stats.get('total_sources', 0) // len(reports) if len(reports) > 0 else 0
        st.metric("Avg Sources/Report", f"{avg_sources}", delta="per report")

    with col4:
        avg_words_total = f"{stats.get('total_words', 0):,}"
        st.metric("Total Words", avg_words_total, delta="across all reports")

    st.divider()

    # ====================================================================
    # TOPICS CHART
    # ====================================================================

    st.markdown("#### 🎯 Most Researched Topics")

    topics = [r['topic'] for r in reports]
    topic_counts = Counter(topics)

    if topic_counts:
        # Get top 10 topics
        top_topics = dict(topic_counts.most_common(10))

        fig = px.bar(
            x=list(top_topics.values()),
            y=list(top_topics.keys()),
            orientation='h',
            labels={'x': 'Number of Reports', 'y': 'Topic'},
            color=list(top_topics.values()),
            color_continuous_scale='Blues'
        )

        fig.update_layout(
            height=300,
            showlegend=False,
            margin=dict(l=200, r=50, t=50, b=50)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No topics to display yet")

    st.divider()

    # ====================================================================
    # RESEARCH TREND (Over Time)
    # ====================================================================

    st.markdown("#### 📈 Research Activity Over Time")

    # Parse dates and count by day
    date_counts = Counter()
    for report in reports:
        created_at = report.get('created_at', '')
        if created_at:
            # Extract just the date part
            date_part = created_at.split(' ')[0]
            date_counts[date_part] += 1

    if date_counts:
        # Sort by date
        sorted_dates = sorted(date_counts.items())
        dates = [item[0] for item in sorted_dates]
        counts = [item[1] for item in sorted_dates]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=counts,
            mode='lines+markers',
            name='Reports Created',
            line=dict(color='#1f77b4', width=2),
            marker=dict(size=8)
        ))

        fig.update_layout(
            title="Reports Created Over Time",
            xaxis_title="Date",
            yaxis_title="Number of Reports",
            height=300,
            hovermode='x unified'
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough data for trend chart")

    st.divider()

    # ====================================================================
    # REPORT LENGTH DISTRIBUTION
    # ====================================================================

    st.markdown("#### 📊 Report Length Distribution")

    word_counts = [r['total_words'] for r in reports]

    if word_counts:
        fig = px.histogram(
            x=word_counts,
            nbins=20,
            labels={'x': 'Words per Report', 'count': 'Number of Reports'},
            color_discrete_sequence=['#1f77b4']
        )

        fig.update_layout(
            height=300,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

        # Statistics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Min Words", min(word_counts))

        with col2:
            st.metric("Max Words", max(word_counts))

        with col3:
            avg = sum(word_counts) // len(word_counts)
            st.metric("Avg Words", avg)

        with col4:
            median = sorted(word_counts)[len(word_counts)//2]
            st.metric("Median Words", median)

    else:
        st.info("No reports to analyze")

    st.divider()

    # ====================================================================
    # SOURCE CREDIBILITY TRENDS
    # ====================================================================

    st.markdown("#### ⭐ Source Credibility Overview")

    # Aggregate credibility data
    all_sources = []
    for report in reports:
        report_id = report['id']
        sources = db.get_report_sources(report_id)
        all_sources.extend(sources)

    if all_sources:
        credibility_scores = [s.get('credibility_score', 0) for s in all_sources]

        # Create histogram of credibility scores
        fig = px.histogram(
            x=credibility_scores,
            nbins=10,
            labels={'x': 'Credibility Score (0-10)', 'count': 'Number of Sources'},
            color_discrete_sequence=['#ff7f0e']
        )

        fig.update_layout(
            height=300,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

        # Credibility statistics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            avg_credibility = sum(credibility_scores) / len(credibility_scores)
            st.metric("Avg Credibility", f"{avg_credibility:.1f}/10")

        with col2:
            high_credibility = len([s for s in credibility_scores if s >= 8])
            pct = (high_credibility / len(credibility_scores)) * 100 if credibility_scores else 0
            st.metric("High Quality (%)", f"{pct:.1f}%")

        with col3:
            medium_credibility = len([s for s in credibility_scores if 6 <= s < 8])
            pct = (medium_credibility / len(credibility_scores)) * 100 if credibility_scores else 0
            st.metric("Medium Quality (%)", f"{pct:.1f}%")

        with col4:
            low_credibility = len([s for s in credibility_scores if s < 6])
            pct = (low_credibility / len(credibility_scores)) * 100 if credibility_scores else 0
            st.metric("Low Quality (%)", f"{pct:.1f}%")

    else:
        st.info("No source data to display")

    st.divider()

    # ====================================================================
    # REPORT COMPARISON TABLE
    # ====================================================================

    st.markdown("#### 📋 Report Comparison")

    if reports:
        comparison_df = pd.DataFrame([
            {
                'Topic': r['topic'],
                'Words': r['total_words'],
                'Sources': r['sources_used'],
                'Citations': r['total_citations'],
                'Created': r['created_at'][:10]  # Just the date
            }
            for r in reports
        ])

        st.dataframe(
            comparison_df.sort_values('Words', ascending=False),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ====================================================================
    # FACTS CONFIDENCE DISTRIBUTION
    # ====================================================================

    st.markdown("#### ✓ Fact Confidence Distribution")

    all_facts = []
    for report in reports:
        report_id = report['id']
        facts = db.get_report_facts(report_id, min_confidence=0)
        all_facts.extend(facts)

    if all_facts:
        confidence_scores = [f.get('confidence_score', 0) for f in all_facts]

        fig = px.histogram(
            x=confidence_scores,
            nbins=15,
            labels={'x': 'Confidence Score (0-10)', 'count': 'Number of Facts'},
            color_discrete_sequence=['#2ca02c']
        )

        fig.update_layout(
            height=300,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

        # Fact statistics
        col1, col2, col3 = st.columns(3)

        with col1:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            st.metric("Avg Confidence", f"{avg_confidence:.1f}/10")

        with col2:
            high_confidence = len([s for s in confidence_scores if s >= 7])
            st.metric("High Confidence Facts", high_confidence)

        with col3:
            total_facts = len(confidence_scores)
            st.metric("Total Facts", total_facts)

    else:
        st.info("No verified facts to analyze")

    st.divider()

    # ====================================================================
    # DOWNLOAD ANALYTICS
    # ====================================================================

    st.markdown("#### 📥 Export Analytics Data")

    if reports:
        col1, col2 = st.columns(2)

        with col1:
            # Export reports summary
            export_df = pd.DataFrame([
                {
                    'Topic': r['topic'],
                    'Words': r['total_words'],
                    'Sources': r['sources_used'],
                    'Citations': r['total_citations'],
                    'Created': r['created_at']
                }
                for r in reports
            ])

            csv_data = export_df.to_csv(index=False)

            st.download_button(
                label="📥 Download Reports Summary (CSV)",
                data=csv_data,
                file_name="research_library_reports.csv",
                mime="text/csv"
            )

        with col2:
            # Export detailed stats
            stats_text = f"""# Research Library Analytics

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overall Statistics
- Total Reports: {len(reports)}
- Total Words: {stats.get('total_words', 0):,}
- Total Sources: {stats.get('total_sources', 0)}
- Total Verified Facts: {stats.get('total_facts', 0)}
- Total Citations: {stats.get('total_citations', 0)}

## Per-Report Averages
- Avg Words: {stats.get('total_words', 0) // len(reports) if len(reports) > 0 else 0}
- Avg Sources: {stats.get('total_sources', 0) // len(reports) if len(reports) > 0 else 0}
- Avg Citations: {stats.get('total_citations', 0) // len(reports) if len(reports) > 0 else 0}
"""

            st.download_button(
                label="📥 Download Analytics Summary (TXT)",
                data=stats_text,
                file_name="research_library_analytics.txt",
                mime="text/plain"
            )


# Example usage
if __name__ == "__main__":
    st.set_page_config(page_title="Analytics Test", page_icon="📊", layout="wide")

    st.title("📊 Analytics Test")

    from database import ResearchLibraryDB

    db = ResearchLibraryDB()
    render_analytics_dashboard(db)
    db.close()
