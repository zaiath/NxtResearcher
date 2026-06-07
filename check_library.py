"""Check library database contents"""

from database import ResearchLibraryDB

db = ResearchLibraryDB()
stats = db.get_library_stats()

print('=' * 60)
print('LIBRARY DATABASE STATUS')
print('=' * 60)
print(f"Total Reports: {stats['total_reports']}")
print(f"Total Sources: {stats['total_sources']}")
print(f"Total Verified Facts: {stats['total_facts']}")
print(f"Total Words: {stats['total_words']}")

print(f"\nReports in Library:")
reports = db.get_all_reports()
for r in reports:
    print(f"  ID {r['id']}: {r['topic']}")
    print(f"    Words: {r['total_words']} | Sources: {r['sources_used']} | Citations: {r['total_citations']}")
    print(f"    Created: {r['created_at']}")

db.close()
