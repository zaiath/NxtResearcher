"""
AGENT 2: RESEARCH STRATEGIST (REBUILT)

What this agent does:
1. Takes Agent 1 analysis
2. Designs RESEARCH STRATEGY for each dimension
3. Decides: Web search? LLM? Verification? Mix?
4. Creates RESEARCH ROADMAP
5. Defines SUCCESS CRITERIA
6. Plans execution timeline

This agent PLANS the research approach.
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

logger.info("DeepSeek API configured for Agent 2")

# ============================================================================
# FUNCTION: Create Research Strategy
# ============================================================================

def create_research_strategy(topic: str, agent1_analysis: Dict) -> Dict:
    """
    Design research strategy for each dimension.

    For each dimension, decide:
    - What to search for
    - Which sources (web, LLM, both)
    - How deep (5 sources, 10, 20?)
    - What verification needed
    - Success criteria
    """

    logger.info(f"\n{'='*70}")
    logger.info(f"AGENT 2: RESEARCH STRATEGY PLANNER")
    logger.info(f"Topic: {topic}")
    logger.info(f"{'='*70}")

    if not agent1_analysis.get("can_proceed"):
        logger.error("Agent 1 analysis failed, cannot proceed")
        return {"error": "Agent 1 analysis failed"}

    analysis = agent1_analysis.get("analysis", {})
    dimensions = analysis.get("dimensions", [])
    key_questions = analysis.get("key_questions", [])
    research_strategy = analysis.get("research_strategy", {})

    logger.info(f"\nSTEP 1: Parse Agent 1 Output")
    logger.info(f"  Dimensions to research: {len(dimensions)}")
    logger.info(f"  Key questions: {len(key_questions)}")

    # STEP 2: Create strategy for EACH dimension
    logger.info(f"\nSTEP 2: Design Strategy for Each Dimension")

    prompt = f"""You are a research methodology expert. Design a detailed research strategy.

TOPIC: "{topic}"

DIMENSIONS TO RESEARCH: {json.dumps(dimensions[:7])}

KEY QUESTIONS: {json.dumps(key_questions[:7])}

For EACH dimension, create a research plan with:

1. RESEARCH APPROACH
   - What to search for (specific queries)
   - Which sources (web search, LLM knowledge, academic)
   - How many sources needed (5/10/20/etc)
   - Verification depth (basic/moderate/thorough)

2. SEARCH QUERIES
   - 3-5 specific search queries for this dimension
   - Query terms optimized for finding relevant sources

3. SUCCESS CRITERIA
   - What makes this dimension successfully researched
   - Key facts to find
   - Confidence threshold

4. TIME ESTIMATE
   - How long to research this dimension (minutes)

5. CHALLENGES
   - Potential obstacles
   - How to overcome them

IMPORTANT: Return ONLY valid JSON, no markdown

{{
    "dimension_strategies": [
        {{
            "dimension": "dimension name",
            "research_approach": {{
                "strategy": "web search / llm analysis / hybrid",
                "num_sources": number,
                "verification_depth": "basic/moderate/thorough"
            }},
            "search_queries": ["query1", "query2", ...],
            "success_criteria": ["criteria1", ...],
            "time_estimate_minutes": number,
            "challenges": ["challenge1", ...]
        }},
        ...
    ],
    "overall_strategy": {{
        "total_time_hours": number,
        "verification_plan": "how to verify facts",
        "quality_assurance": "how to ensure quality",
        "risk_mitigation": "potential problems and solutions"
    }}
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
        strategy_text = response_data["choices"][0]["message"]["content"]

        # Parse JSON
        strategy = json.loads(strategy_text)

        logger.info(f"[OK] Strategy created for {len(strategy.get('dimension_strategies', []))} dimensions")

        return {
            "topic": topic,
            "can_proceed": True,
            "strategy": strategy,
            "timestamp": datetime.now().isoformat()
        }

    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        return {"error": "Strategy parsing failed", "can_proceed": False}
    except Exception as e:
        logger.error(f"Strategy creation error: {e}")
        return {"error": str(e), "can_proceed": False}

# ============================================================================
# FUNCTION: Display Strategy
# ============================================================================

def display_strategy(result: Dict):
    """Display research strategy."""

    if not result.get("can_proceed"):
        print(f"\n[ERROR] {result.get('error', 'Unknown error')}")
        return

    strategy = result.get("strategy", {})
    topic = result.get("topic", "")

    print(f"\n{'='*70}")
    print(f"RESEARCH STRATEGY: {topic.upper()}")
    print(f"{'='*70}")

    # Dimension strategies
    print(f"\n[DIMENSIONS] Research Plan for Each Dimension:\n")

    for i, dim_strat in enumerate(strategy.get("dimension_strategies", []), 1):
        dim = dim_strat.get("dimension", "Unknown")
        approach = dim_strat.get("research_approach", {})
        queries = dim_strat.get("search_queries", [])
        time_est = dim_strat.get("time_estimate_minutes", 0)

        print(f"{i}. {dim}")
        print(f"   Strategy: {approach.get('strategy', 'unknown')}")
        print(f"   Sources: {approach.get('num_sources', '?')}")
        print(f"   Verification: {approach.get('verification_depth', 'unknown')}")
        print(f"   Time: {time_est} minutes")
        print(f"   Queries: {', '.join(queries[:2])}...")
        print()

    # Overall strategy
    print(f"\n[OVERALL] Overall Research Strategy:\n")
    overall = strategy.get("overall_strategy", {})
    print(f"Total Time: {overall.get('total_time_hours', '?')} hours")
    print(f"Verification: {overall.get('verification_plan', 'N/A')}")
    print(f"Quality: {overall.get('quality_assurance', 'N/A')}")
    print()

# ============================================================================
# MAIN
# ============================================================================

def agent_2_plan(topic: str, agent1_result: Dict) -> Dict:
    """Main entry for Agent 2."""

    result = create_research_strategy(topic, agent1_result)

    if result.get("can_proceed"):
        display_strategy(result)

    return result

# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    # For testing, create mock Agent 1 result
    mock_agent1_result = {
        "can_proceed": True,
        "analysis": {
            "dimensions": [
                "Technical Applications",
                "Business Impact",
                "Societal Implications",
                "Regulatory Framework",
                "Future Development"
            ],
            "key_questions": [
                "What are quantum computing applications?",
                "What is the market potential?",
                "How will it impact society?"
            ],
            "research_strategy": {
                "info_needed": ["Applications", "Market size", "Timelines"],
                "search_queries": ["quantum computing applications 2024"]
            }
        }
    }

    result = agent_2_plan("quantum computing", mock_agent1_result)
    print(f"\nAgent 2 Result: {'SUCCESS' if result.get('can_proceed') else 'FAILED'}")
