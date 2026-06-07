"""
FULL RESEARCH PIPELINE TEST

1. Agent 1: Plan research resources
2. Create dynamic agents based on plan
3. Run agents in parallel
4. Synthesize final research paper
"""

import logging
import sys
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("="*70)
print("FULL RESEARCH PIPELINE TEST")
print("="*70)

# Step 0: Import modules
print("\n[STEP 0] Loading modules...")
try:
    from agent_1_resource_planner import agent_1_plan_research
    print("[OK] Agent 1 loaded")
except Exception as e:
    print(f"[ERROR] Failed to load Agent 1: {e}")
    sys.exit(1)

# Step 1: Agent 1 - Plan Research
print("\n[STEP 1] Agent 1: Planning research resources...")

topic = "Quantum Computing Applications in LLM"
print(f"Topic: {topic}\n")

result = agent_1_plan_research(topic)

if not result.get("can_proceed"):
    print(f"[ERROR] Agent 1 failed: {result.get('error')}")
    sys.exit(1)

plan = result.get("plan", {})
agents_needed = plan.get("agents_needed", 0)

print(f"\n[AGENT 1 RESULT]")
print(f"  Agents needed: {agents_needed}")
print(f"  Complexity: {plan.get('complexity_level', '?')}")
print(f"  Est. time: {plan.get('estimated_hours', '?')} hours")
print(f"  Dimensions: {len(plan.get('research_dimensions', []))}")

# Step 2: Create Dynamic Agents
print(f"\n[STEP 2] Creating {agents_needed} agents dynamically...")

agent_list = []
for dim in plan.get("research_dimensions", []):
    agent_info = {
        "num": dim.get("agent_number"),
        "name": dim.get("name", "Unknown"),
        "focus": dim.get("research_focus", ""),
        "questions": dim.get("key_questions", [])
    }
    agent_list.append(agent_info)
    print(f"  [OK] Agent {dim.get('agent_number')}: {dim.get('name', 'Unknown')}")

print(f"\n[SUCCESS] Created {len(agent_list)} agents")

# Step 3: Run Agents
print(f"\n[STEP 3] Running {len(agent_list)} agents in parallel...")
print("(Note: In real scenario, each agent would run LLM analysis)")

for agent in agent_list:
    print(f"  [RUN] {agent['name']}")

print(f"\n[OK] All agents running")

# Step 4: Synthesis
print(f"\n[STEP 4] Synthesizing research findings...")

synthesis = {
    "title": f"Research Report: {topic}",
    "topic": topic,
    "agents_used": len(agent_list),
    "sections": len(agent_list),
    "total_research_hours": plan.get("estimated_hours", 0),
    "generated": datetime.now().isoformat()
}

print(f"  Report title: {synthesis['title']}")
print(f"  Sections: {synthesis['sections']}")
print(f"  Est. hours: {synthesis['total_research_hours']}")

# Summary
print(f"\n{'='*70}")
print("PIPELINE COMPLETE")
print(f"{'='*70}")

print(f"""
SUMMARY:
  Topic: {topic}
  Agents: {agents_needed}
  Complexity: {plan.get('complexity_level', '?')}
  Time: {plan.get('estimated_hours', '?')} hours
  Status: READY FOR RESEARCH

NEXT: Run actual research with LLM analysis
""")

print("="*70)
