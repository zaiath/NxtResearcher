"""
Test PDF Export Functionality
"""

import sys
from pdf_export import pdf_available, generate_pdf

print("=" * 60)
print("PDF EXPORT TEST")
print("=" * 60)

# Check if reportlab is available
if not pdf_available():
    print("\n⚠️  reportlab not installed!")
    print("Install with: pip install reportlab")
    print("\nAttempting to install...")
    import subprocess
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
        print("✓ reportlab installed successfully")
    except Exception as e:
        print(f"✗ Failed to install reportlab: {e}")
        sys.exit(1)

# Test PDF generation with sample data
print("\n📝 Testing PDF generation with sample data...")

sample_markdown = """# Artificial Intelligence Ethics

## Introduction

This is a test report about AI ethics. It covers various aspects of how AI systems are developed and deployed responsibly.

## Key Findings

- AI systems should be transparent and explainable
- Bias in training data can lead to unfair outcomes
- Regular audits and testing are essential for safety

## Conclusion

AI ethics is a critical field that requires ongoing research and collaboration.
"""

try:
    pdf_buffer = generate_pdf(
        topic="Artificial Intelligence Ethics",
        title="Research Report: AI Ethics",
        abstract="A comprehensive study of ethical considerations in AI development.",
        markdown_content=sample_markdown,
        sources_used=15,
        total_citations=20
    )

    # Save test PDF
    with open("test_report.pdf", "wb") as f:
        f.write(pdf_buffer.getvalue())

    print(f"✓ PDF generated successfully!")
    print(f"  File: test_report.pdf")
    print(f"  Size: {len(pdf_buffer.getvalue())} bytes")

except Exception as e:
    print(f"✗ PDF generation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("PDF EXPORT READY ✓")
print("=" * 60)
