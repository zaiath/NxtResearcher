"""
COMPREHENSIVE TEST SUITE

Test the complete pipeline with multiple topics
"""

import sys
from datetime import datetime

test_topics = [
    "Quantum Computing Applications in Large Language Models",
    "Climate Change Solutions and Technology",
    "Artificial Intelligence Safety Framework",
    "Renewable Energy and Grid Optimization",
    "Blockchain and Distributed Ledger Technology"
]

print("="*70)
print("COMPREHENSIVE RESEARCH PIPELINE TEST SUITE")
print("="*70)

from agent_1_resource_planner import agent_1_plan_research

print("\n[TESTING] Agent 1 - Resource Planning\n")

results = {}

for i, topic in enumerate(test_topics, 1):
    print(f"[TEST {i}/{len(test_topics)}] {topic}")
    
    try:
        result = agent_1_plan_research(topic)
        
        if result.get("can_proceed"):
            plan = result.get("plan", {})
            agents_needed = plan.get("agents_needed", 0)
            complexity = plan.get("complexity_level", "unknown")
            
            results[topic] = {
                "status": "PASS",
                "agents": agents_needed,
                "complexity": complexity,
                "time_hours": plan.get("estimated_hours", 0)
            }
            
            print(f"  [PASS] Agents: {agents_needed}, Complexity: {complexity}")
        else:
            results[topic] = {
                "status": "FAIL",
                "reason": result.get("error", "Unknown")
            }
            print(f"  [FAIL] {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        results[topic] = {
            "status": "ERROR",
            "error": str(e)
        }
        print(f"  [ERROR] {e}")

# Summary
print(f"\n{'='*70}")
print("TEST SUMMARY")
print(f"{'='*70}\n")

passed = sum(1 for r in results.values() if r.get("status") == "PASS")
failed = sum(1 for r in results.values() if r.get("status") == "FAIL")
errors = sum(1 for r in results.values() if r.get("status") == "ERROR")

print(f"Total Tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Errors: {errors}")

print(f"\nDetailed Results:")
for topic, result in results.items():
    status = result.get("status")
    if status == "PASS":
        print(f"\n[PASS] {topic[:50]}")
        print(f"  Agents: {result.get('agents')}")
        print(f"  Complexity: {result.get('complexity')}")
        print(f"  Time: {result.get('time_hours')} hours")
    else:
        print(f"\n[{status}] {topic[:50]}")
        print(f"  Reason: {result.get('reason') or result.get('error')}")

print(f"\n{'='*70}")

if passed == len(results):
    print("ALL TESTS PASSED!")
    sys.exit(0)
else:
    print(f"Some tests failed: {failed + errors}/{len(results)}")
    sys.exit(1)
