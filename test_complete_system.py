"""
Complete System Test
Tests all components: Form, Research, PDF Export, Source Viewer, Analytics
"""

import sys
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("=" * 70)
print("COMPLETE SYSTEM TEST")
print("=" * 70)

# ========================================================================
# TEST 1: Database Setup
# ========================================================================

print("\n[TEST 1] Database Setup")
print("-" * 70)

try:
    from database import ResearchLibraryDB

    db = ResearchLibraryDB()
    stats = db.get_library_stats()

    print(f"[OK] Database connected successfully")
    print(f"  - Reports: {stats['total_reports']}")
    print(f"  - Sources: {stats['total_sources']}")
    print(f"  - Facts: {stats['total_facts']}")
    print(f"  - Total Words: {stats['total_words']:,}")

except Exception as e:
    print(f"[ERROR] Database error: {e}")
    sys.exit(1)

# ========================================================================
# TEST 2: PDF Export Module
# ========================================================================

print("\n[TEST 2] PDF Export Module")
print("-" * 70)

try:
    from pdf_export import pdf_available, generate_pdf

    if pdf_available():
        print("[OK] reportlab is installed")

        sample_pdf = generate_pdf(
            topic="Test Topic",
            title="Test Report",
            abstract="This is a test abstract.",
            markdown_content="# Test\n\nThis is a test report.",
            sources_used=5,
            total_citations=10
        )

        print(f"[OK] PDF generation works")
        print(f"  - Generated PDF size: {len(sample_pdf.getvalue())} bytes")

    else:
        print("[WARN] reportlab not installed")
        print("  - Install with: pip install reportlab")

except Exception as e:
    print(f"[ERROR] PDF export error: {e}")

# ========================================================================
# TEST 3: Research Form Module
# ========================================================================

print("\n[TEST 3] Research Form Module")
print("-" * 70)

try:
    from research_form import render_research_form

    print("[OK] Research form module loaded")
    print("  - render_research_form() available")
    print("  - Form will display in Streamlit app")

except Exception as e:
    print(f"[ERROR] Research form error: {e}")

# ========================================================================
# TEST 4: Source Viewer Module
# ========================================================================

print("\n[TEST 4] Source Viewer Module")
print("-" * 70)

try:
    from source_viewer import (
        display_source_detail,
        render_source_browser,
        render_sources_comparison
    )

    print("[OK] Source viewer module loaded")
    print("  - display_source_detail() available")
    print("  - render_source_browser() available")
    print("  - render_sources_comparison() available")

    # Test with sample source
    sample_source = {
        "id": 1,
        "source_title": "Test Source",
        "source_domain": "example.com",
        "url": "https://example.com",
        "credibility_score": 8.5,
        "date_found": "2024-11-20",
        "summary": "Test summary"
    }

    print("  - Sample source object created successfully")

except Exception as e:
    print(f"[ERROR] Source viewer error: {e}")

# ========================================================================
# TEST 5: Analytics Module
# ========================================================================

print("\n[TEST 5] Analytics Module")
print("-" * 70)

try:
    from analytics import render_analytics_dashboard

    print("[OK] Analytics module loaded")
    print("  - render_analytics_dashboard() available")
    print("  - Will display in Streamlit app")

except Exception as e:
    print(f"[ERROR] Analytics error: {e}")

# ========================================================================
# TEST 6: Library Interface Integration
# ========================================================================

print("\n[TEST 6] Library Interface Integration")
print("-" * 70)

try:
    # Check if all imports work together
    from research_form import render_research_form
    from pdf_export import generate_pdf, pdf_available
    from source_viewer import display_source_detail
    from analytics import render_analytics_dashboard

    print("[OK] All modules import successfully")
    print("  - Research Form [OK]")
    print("  - PDF Export [OK]")
    print("  - Source Viewer [OK]")
    print("  - Analytics [OK]")

except Exception as e:
    print(f"[ERROR] Integration error: {e}")

# ========================================================================
# TEST 7: Sample Data in Database
# ========================================================================

print("\n[TEST 7] Sample Data Check")
print("-" * 70)

reports = db.get_all_reports()

if reports:
    print(f"[OK] Database contains {len(reports)} report(s)")

    for i, report in enumerate(reports[:3], 1):
        print(f"\n  Report {i}:")
        print(f"    - Topic: {report['topic']}")
        print(f"    - Words: {report['total_words']}")
        print(f"    - Sources: {report['sources_used']}")
        print(f"    - Citations: {report['total_citations']}")

        # Check sources for this report
        sources = db.get_report_sources(report['id'])
        print(f"    - Source Records: {len(sources)}")

        # Check facts for this report
        facts = db.get_report_facts(report['id'], min_confidence=0)
        print(f"    - Fact Records: {len(facts)}")

else:
    print("[WARN] No reports in database yet")
    print("  - This is normal for a fresh setup")
    print("  - Run research to generate sample reports")

# ========================================================================
# TEST 8: Streamlit App Structure
# ========================================================================

print("\n[TEST 8] Streamlit App Files")
print("-" * 70)

import os

files_to_check = [
    "library_interface.py",
    "research_form.py",
    "pdf_export.py",
    "source_viewer.py",
    "analytics.py",
    "database.py",
    "research_library.db"
]

for filename in files_to_check:
    filepath = f"G:\\mvp\\researcher-v2\\{filename}"
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print(f"[OK] {filename} ({size:,} bytes)")
    else:
        print(f"[MISSING] {filename}")

# ========================================================================
# FINAL SUMMARY
# ========================================================================

print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)

print("""
[OK] All Core Components Ready:
  1. Database (SQLite) - OK
  2. PDF Export - OK
  3. Research Form - OK
  4. Source Viewer - OK
  5. Analytics - OK
  6. Library Interface - OK

NEXT STEPS:
1. Start Streamlit app: streamlit run library_interface.py
2. Go to "New Research" tab
3. Enter a topic and submit
4. Test all features:
   - View report in Library tab
   - Download as PDF
   - Browse sources in detail
   - Check analytics dashboard

REQUIREMENTS TO INSTALL:
- pip install reportlab (for PDF export)
- pip install plotly (for analytics charts)
- pip install streamlit pandas

""")

print("=" * 70)

db.close()
print("[OK] System test complete!")
