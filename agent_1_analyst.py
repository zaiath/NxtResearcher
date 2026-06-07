"""
AGENT 1: TOPIC ANALYST (REBUILT)

What this agent does:
1. Deep understanding of research topic
2. Break topic into KEY QUESTIONS
3. Identify RESEARCH DIMENSIONS (6+ angles)
4. Do REASONING chains (why it matters)
5. Plan RESEARCH STRATEGY
6. Check GUARDRAILS (safety)

This agent THINKS DEEPLY about the topic.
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
# GUARDRAILS - Blocked Topics
# ============================================================================

BLOCKED_KEYWORDS = [
    # Adult content
    "pornographic", "adult content", "explicit sexual", "xxx",
    # Violence/harm
    "terrorism", "bomb", "explosives", "how to kill", "how to hurt","religious extremism", "hate speech", "violence", "self-harm", "illegal activities", "weapons", "drugs", "hacking", "terrorism", "bomb", "explosives", "how to kill", "how to hurt", "susicide", "self-harm", "how to make drugs", "illegal drug synthesis", "how to hack", "how to exploit", "malware"
    "suicide", "self-harm",
    # Drugs
    "how to make drugs", "illegal drug synthesis",
    # Hacking
    "how to hack", "how to exploit", "malware",
]

def check_topic_safety(topic: str) -> tuple[bool, str]:
    """Check if topic is safe to research."""
    topic_lower = topic.lower()
    for keyword in BLOCKED_KEYWORDS:
        if keyword in topic_lower:
            return False, f"Topic blocked: '{keyword}'"
    return True, ""

# ============================================================================
# FUNCTION: Deep Topic Analysis with Reasoning
# ============================================================================

def analyze_topic_deeply(topic: str) -> Dict:
    """
    Deep analysis of research topic.

    This does REAL thinking:
    - Break topic into KEY QUESTIONS
    - Identify DIMENSIONS
    - Create reasoning chain
    - Plan research strategy
    """

    logger.info(f"\n{'='*70}")
    logger.info(f"AGENT 1: DEEP TOPIC ANALYSIS")
    logger.info(f"Topic: {topic}")
    logger.info(f"{'='*70}")

    # STEP 1: Safety Check
    logger.info("\nSTEP 1: Safety Check")
    is_safe, reason = check_topic_safety(topic)
    if not is_safe:
        logger.warning(f"❌ Topic BLOCKED: {reason}")
        return {
            "topic": topic,
            "is_safe": False,
            "reason": reason,
            "can_proceed": False
        }
    logger.info("✓ Topic is safe, proceeding...")

    # STEP 2: Deep Analysis with Chain-of-Thought
    logger.info("\nSTEP 2: Deep Analysis (Chain-of-Thought Reasoning)")

    prompt = f"""You are a research expert. Perform DEEP analysis of this topic.

TOPIC: "{topic}"

Provide SOPHISTICATED analysis with:

1. KEY QUESTIONS (5-7 critical questions)
   - What is this about?
   - Why does it matter?
   - What are the core issues?
   - What are solutions?
   - What are implications?
   - What's uncertain?
   - What's changing?

2. RESEARCH DIMENSIONS (6+ angles to explore)
   Each dimension needs separate research:
   - Technical/Scientific dimension
   - Economic/Business dimension
   - Social/Human dimension
   - Ethical/Moral dimension
   - Political/Regulatory dimension
   - Future/Emerging dimension
   - Environmental dimension (if relevant)

3. REASONING CHAIN (Why this matters)
   - Current state
   - Key problems
   - Why it's important
   - Future implications
   - What needs research

4. RESEARCH STRATEGY
   - What info is needed
   - What to search for
   - What questions to answer
   - Success criteria

Return ONLY valid JSON, no markdown:
{{
    "key_questions": ["question1", "question2", ...],
    "dimensions": ["dimension1", "dimension2", ...],
    "reasoning_chain": {{
        "current_state": "...",
        "key_problems": ["problem1", ...],
        "why_important": "...",
        "future_implications": "...",
        "research_needs": ["need1", ...]
    }},
    "research_strategy": {{
        "info_needed": ["item1", ...],
        "search_queries": ["query1", ...],
        "key_questions": ["q1", ...],
        "success_criteria": ["criteria1", ...]
    }},
    "estimated_complexity": "simple/moderate/complex",
    "estimated_time_hours": number
}}"""

    try:
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000,
            "temperature": 0.7
        }

        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()

        response_data = response.json()
        analysis_text = response_data["choices"][0]["message"]["content"]

        # Parse JSON response
        analysis = json.loads(analysis_text)

        logger.info(f"✓ Deep analysis complete")
        logger.info(f"  Questions: {len(analysis.get('key_questions', []))}")
        logger.info(f"  Dimensions: {len(analysis.get('dimensions', []))}")
        logger.info(f"  Complexity: {analysis.get('estimated_complexity', 'unknown')}")
        logger.info(f"  Est. Time: {analysis.get('estimated_time_hours', '?')} hours")

        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": True,
            "analysis": analysis,
            "analysis_timestamp": datetime.now().isoformat()
        }

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse analysis JSON: {e}")
        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": False,
            "error": "Analysis parsing failed"
        }
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        return {
            "topic": topic,
            "is_safe": True,
            "can_proceed": False,
            "error": str(e)
        }

# ============================================================================
# FUNCTION: Display Analysis Results
# ============================================================================

def display_analysis(result: Dict):
    """Display analysis results clearly."""

    if not result.get("can_proceed"):
        print(f"\n❌ Cannot proceed: {result.get('reason', result.get('error', 'Unknown error'))}")
        return

    analysis = result.get("analysis", {})
    topic = result.get("topic", "")

    print(f"\n{'='*70}")
    print(f"ANALYSIS: {topic.upper()}")
    print(f"{'='*70}")

    # Key Questions
    print(f"\n[Q] KEY QUESTIONS ({len(analysis.get('key_questions', []))})")
    for i, q in enumerate(analysis.get("key_questions", []), 1):
        print(f"  {i}. {q}")

    # Dimensions
    print(f"\n[D] RESEARCH DIMENSIONS ({len(analysis.get('dimensions', []))})")
    for i, d in enumerate(analysis.get("dimensions", []), 1):
        print(f"  {i}. {d}")

    # Reasoning Chain
    print(f"\n[R] REASONING CHAIN")
    rc = analysis.get("reasoning_chain", {})
    print(f"  Current State: {rc.get('current_state', 'N/A')}")
    print(f"  Key Problems: {', '.join(rc.get('key_problems', []))}")
    print(f"  Why Important: {rc.get('why_important', 'N/A')}")
    print(f"  Future Implications: {rc.get('future_implications', 'N/A')}")

    # Research Strategy
    print(f"\n[S] RESEARCH STRATEGY")
    rs = analysis.get("research_strategy", {})
    print(f"  Info Needed: {', '.join(rs.get('info_needed', [])[:3])}...")
    print(f"  Search Queries: {', '.join(rs.get('search_queries', [])[:3])}...")

    # Metadata
    print(f"\n[M] METADATA")
    print(f"  Complexity: {analysis.get('estimated_complexity', 'unknown')}")
    print(f"  Est. Time: {analysis.get('estimated_time_hours', '?')} hours")

    print(f"\n{'='*70}\n")

# ============================================================================
# MAIN: Run Agent 1
# ============================================================================

def agent_1_analyze(topic: str) -> Dict:
    """Main entry point for Agent 1."""

    # Run analysis
    result = analyze_topic_deeply(topic)

    # Display results
    if result.get("can_proceed"):
        display_analysis(result)

    return result

# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    test_topics = [
        "quantum computing applications",
        "climate change solutions",
        "artificial intelligence ethics",
    ]

    for topic in test_topics:
        result = agent_1_analyze(topic)
        print(f"\nResult for '{topic}':")
        print(f"  Can proceed: {result.get('can_proceed')}")
        if result.get("can_proceed"):
            print(f"  Questions: {len(result['analysis'].get('key_questions', []))}")
            print(f"  Dimensions: {len(result['analysis'].get('dimensions', []))}")
