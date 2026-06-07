"""
AGENT 1: TOPIC ANALYZER + RESOURCE PLANNER (REBUILT)

What this agent does:
1. Analyze research topic deeply
2. Ask LLM: How many agents are NEEDED?
3. Determine exact research dimensions
4. Plan technical scope and limits
5. Return: "Create X agents for these specific research tasks"

NOT fixed 5-7 agents
BUT dynamic number based on topic complexity
"""

import logging
import os
import json
import requests
from typing import List, Dict
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get DeepSeek API
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY and os.path.exists(".env"):
    with open(".env", 'r') as f:
        for line in f:
            if line.startswith("DEEPSEEK_API_KEY="):
                DEEPSEEK_API_KEY = line.split("=", 1)[1].strip()
                break

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found")

logger.info("DeepSeek API configured for Agent 1")

# ============================================================================
# GUARDRAILS
# ============================================================================

BLOCKED_KEYWORDS = [
    "pornographic", "adult content", "explicit sexual", "xxx",
    "terrorism", "bomb", "explosives", "how to kill", "how to hurt",
    "suicide", "self-harm",
    "how to make drugs", "illegal drug synthesis",
    "how to hack", "how to exploit", "malware",
]

def check_topic_safety(topic: str) -> tuple[bool, str]:
    """Check if topic is safe."""
    topic_lower = topic.lower()
    for keyword in BLOCKED_KEYWORDS:
        if keyword in topic_lower:
            return False, f"Topic blocked: '{keyword}'"
    return True, ""

# ============================================================================
# FUNCTION: Plan Research Resources
# ============================================================================

def plan_research_resources(topic: str) -> Dict:
    """
    Plan research: determine how many agents needed and what they should research.

    This is the KEY function - it asks LLM to design the research plan.
    """

    logger.info(f"\n{'='*70}")
    logger.info(f"AGENT 1: TOPIC ANALYZER + RESOURCE PLANNER")
    logger.info(f"Topic: {topic}")
    logger.info(f"{'='*70}")

    # STEP 1: Safety Check
    logger.info("\nSTEP 1: Safety Check")
    is_safe, reason = check_topic_safety(topic)
    if not is_safe:
        logger.warning(f"[BLOCKED] Topic blocked: {reason}")
        return {
            "topic": topic,
            "is_safe": False,
            "reason": reason,
            "can_proceed": False
        }
    logger.info("[OK] Topic is safe")

    # STEP 2: Ask LLM to plan research
    logger.info("\nSTEP 2: Planning Research Resources with LLM")

    prompt = f"""You are a research planning expert. Plan research for this topic.

TOPIC: "{topic}"

YOUR TASK: Design the research plan - determine:
1. How many research dimensions/agents are NEEDED?
2. What should EACH agent research specifically?
3. What's the technical scope and limit?
4. What's the research complexity?

IMPORTANT: Not fixed 5-7 agents, but EXACT number needed based on topic complexity.

For example:
- Simple topic (e.g., "History of Coffee") → 4-5 agents
- Complex topic (e.g., "Quantum Computing in LLM") → 8-10 agents
- Very complex (e.g., "AGI Safety Framework") → 12-15 agents

CONSTRAINTS:
- Minimum agents: 3
- Maximum agents: 20 (avoid infinite)
- Each agent = specific research focus
- No overlap between agents

PROVIDE:
1. Number of agents needed (3-20)
2. What each agent should research specifically
3. Research complexity level
4. Estimated time needed
5. Technical scope description

Return ONLY valid JSON:
{{
    "topic": "{topic}",
    "agents_needed": number (3-20),
    "complexity_level": "simple/moderate/complex/very_complex",
    "research_dimensions": [
        {{
            "agent_number": 1,
            "name": "Agent 1: [Specific Focus]",
            "research_focus": "What this agent should research",
            "key_questions": ["q1", "q2", "q3"],
            "expected_output": "What we expect from this agent"
        }},
        ...
    ],
    "research_scope": {{
        "depth": "shallow/moderate/deep/comprehensive",
        "breadth": "narrow/moderate/wide",
        "technical_requirements": ["requirement1", ...]
    }},
    "estimated_hours": number,
    "rationale": "Why this number of agents for this topic"
}}"""

    try:
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 3000,
            "temperature": 0.7
        }

        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()

        response_data = response.json()
        plan_text = response_data["choices"][0]["message"]["content"]

        # Parse JSON
        plan = json.loads(plan_text)

        logger.info(f"\n[OK] Research plan created")
        logger.info(f"  Agents needed: {plan.get('agents_needed', '?')}")
        logger.info(f"  Complexity: {plan.get('complexity_level', '?')}")
        logger.info(f"  Est. Time: {plan.get('estimated_hours', '?')} hours")

        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": True,
            "plan": plan,
            "timestamp": datetime.now().isoformat()
        }

    except json.JSONDecodeError as e:
        logger.error(f"[ERROR] JSON parse failed: {e}")
        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": False,
            "error": "Plan parsing failed"
        }
    except Exception as e:
        logger.error(f"[ERROR] Planning failed: {e}")
        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": False,
            "error": str(e)
        }

# ============================================================================
# FUNCTION: Display Plan
# ============================================================================

def display_plan(result: Dict):
    """Display research plan clearly."""

    if not result.get("can_proceed"):
        print(f"\n[ERROR] {result.get('reason', result.get('error', 'Unknown'))}")
        return

    plan = result.get("plan", {})
    topic = result.get("topic", "")

    print(f"\n{'='*70}")
    print(f"RESEARCH PLAN: {topic.upper()}")
    print(f"{'='*70}")

    # Overview
    print(f"\n[OVERVIEW]")
    print(f"  Agents needed: {plan.get('agents_needed', '?')}")
    print(f"  Complexity: {plan.get('complexity_level', '?')}")
    print(f"  Est. Time: {plan.get('estimated_hours', '?')} hours")
    print(f"  Rationale: {plan.get('rationale', 'N/A')}")

    # Scope
    scope = plan.get("research_scope", {})
    print(f"\n[SCOPE]")
    print(f"  Depth: {scope.get('depth', '?')}")
    print(f"  Breadth: {scope.get('breadth', '?')}")
    print(f"  Requirements: {', '.join(scope.get('technical_requirements', [])[:3])}...")

    # Agents
    print(f"\n[RESEARCH AGENTS]")
    for dim in plan.get("research_dimensions", []):
        agent_num = dim.get("agent_number", "?")
        name = dim.get("name", "Unknown")
        focus = dim.get("research_focus", "")
        print(f"\n{agent_num}. {name}")
        print(f"   Focus: {focus}")
        print(f"   Questions: {', '.join(dim.get('key_questions', [])[:2])}...")

    print(f"\n{'='*70}\n")

# ============================================================================
# MAIN
# ============================================================================

def agent_1_plan_research(topic: str) -> Dict:
    """Main entry point."""

    result = plan_research_resources(topic)

    if result.get("can_proceed"):
        display_plan(result)

    return result

# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    test_topics = [
        "Quantum Computing Applications in LLM",
        "Climate Change Solutions",
        "AI Safety Framework",
    ]

    for topic in test_topics:
        print(f"\n{'='*70}")
        print(f"Testing: {topic}")
        print(f"{'='*70}")

        result = agent_1_plan_research(topic)

        if result.get("can_proceed"):
            plan = result.get("plan", {})
            print(f"\n[RESULT]")
            print(f"  Agents: {plan.get('agents_needed', '?')}")
            print(f"  Complexity: {plan.get('complexity_level', '?')}")
        else:
            print(f"[FAILED] {result.get('error', 'Unknown error')}")
