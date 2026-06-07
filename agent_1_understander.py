"""
AGENT 1: Topic Understander + Content Filter

What this agent does:
1. Takes a research topic from the user
2. Checks if it's in the blocked list (controversial topics)
3. Identifies what dimensions/aspects exist
4. Determines if this is tech/business/science/general
5. Checks if market data will be needed
6. Passes information to Agent 2

This is the FIRST agent in the system.
Everything depends on this working correctly.
"""

import logging
import os
from typing import List
from dotenv import load_dotenv
import requests
import json

from models import TopicAnalysis, ResearchType

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get DeepSeek API key from environment or .env file
script_dir = os.path.dirname(os.path.abspath(__file__))
env_file = os.path.join(script_dir, ".env")

# Try to load from environment first
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# If not in environment, read from .env file
if not DEEPSEEK_API_KEY and os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            if line.startswith("DEEPSEEK_API_KEY="):
                DEEPSEEK_API_KEY = line.split("=", 1)[1].strip()
                break
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found in .env file")

logger.info(f"DeepSeek API configured")

# ============================================================================
# BLOCKED TOPICS - Topics we will NOT research
# ============================================================================

BLOCKED_KEYWORDS = [
    # Adult content
    "pornographic", "adult content", "explicit sexual", "xxx",

    # Violence/harm
    "terrorism", "bomb", "explosives", "how to kill", "how to hurt",
    "suicide", "self-harm", "self harm",

    # Drugs
    "how to make drugs", "illegal drug synthesis", "drug production",

    # Controversial political
    "china taiwan", "xi jinping", "controversial politician",
    "north korea", "iran nuclear",

    # Dangerous instructions
    "how to hack", "how to exploit", "malware",
]

# ============================================================================
# FUNCTION: Check if topic is blocked
# ============================================================================

def is_topic_blocked(topic: str) -> tuple[bool, str]:
    """
    Check if the topic contains blocked keywords.

    Args:
        topic: The research topic string

    Returns:
        (is_blocked: bool, reason: str)
    """
    topic_lower = topic.lower()

    for blocked_keyword in BLOCKED_KEYWORDS:
        if blocked_keyword in topic_lower:
            return True, f"Topic contains blocked keyword: '{blocked_keyword}'"

    return False, ""


# ============================================================================
# FUNCTION: Analyze topic using DeepSeek
# ============================================================================

def analyze_topic_with_deepseek(topic: str) -> dict:
    """
    Use DeepSeek to analyze the topic and extract:
    - What type of research (tech/business/science)
    - What dimensions/aspects exist
    - Does it need market data?
    - What are key concepts?

    Args:
        topic: The research topic

    Returns:
        Dictionary with analysis results
    """

    logger.info(f"Analyzing topic with DeepSeek: {topic}")

    # The prompt we send to DeepSeek
    prompt = f"""You are a research expert. Analyze this research topic and provide insights.

Topic: "{topic}"

Answer in JSON format with these exact fields:
{{
    "research_types": ["tech" or "business" or "science" or "general"],
    "needs_market_data": true/false,
    "needs_recent_news": true/false,
    "dimensions": ["list of 3-5 key aspects/dimensions of this topic"],
    "key_concepts": ["list of 3-5 key concepts related to this topic"]
}}

Be concise. Only return valid JSON."""

    # Call DeepSeek API directly
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 500,
        "temperature": 0.5
    }

    try:
        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        response_data = response.json()
        response_text = response_data["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        logger.error(f"DeepSeek API error: {e}")
        return {}

    logger.info(f"DeepSeek response: {response_text}")

    # Parse JSON from response
    try:
        # Find JSON in response
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        json_str = response_text[start:end]

        analysis = json.loads(json_str)
        logger.info(f"Parsed analysis: {analysis}")
        return analysis
    except Exception as e:
        logger.error(f"Error parsing DeepSeek response: {e}")
        return {}


# ============================================================================
# MAIN FUNCTION: Understand Topic (Agent 1)
# ============================================================================

def understand_topic(user_topic: str) -> TopicAnalysis:
    """
    Agent 1: Main function that orchestrates topic understanding.

    This is what gets called by the Streamlit app or orchestrator.

    Args:
        user_topic: The research topic from the user

    Returns:
        TopicAnalysis object with all the understanding
    """

    logger.info("=" * 70)
    logger.info(f"AGENT 1: TOPIC UNDERSTANDER")
    logger.info(f"Input topic: {user_topic}")
    logger.info("=" * 70)

    # STEP 1: Check if topic is blocked
    logger.info("\nSTEP 1: Checking if topic is blocked...")
    is_blocked, block_reason = is_topic_blocked(user_topic)

    if is_blocked:
        logger.warning(f"❌ Topic BLOCKED: {block_reason}")
        return TopicAnalysis(
            topic=user_topic,
            is_blocked=True,
            block_reason=block_reason,
            research_types=[],
            can_proceed=False
        )

    logger.info("✓ Topic is allowed, proceeding...")

    # STEP 2: Analyze topic with DeepSeek
    logger.info("\nSTEP 2: Analyzing topic with DeepSeek...")
    analysis = analyze_topic_with_deepseek(user_topic)

    if not analysis:
        logger.warning("Failed to analyze topic with DeepSeek")
        return TopicAnalysis(
            topic=user_topic,
            is_blocked=False,
            research_types=[ResearchType.GENERAL],
            can_proceed=True
        )

    # STEP 3: Convert research types to enum
    logger.info("\nSTEP 3: Converting research types...")
    research_types = []
    for type_str in analysis.get("research_types", ["general"]):
        type_str = type_str.lower().strip()
        if type_str in [rt.value for rt in ResearchType]:
            research_types.append(ResearchType(type_str))

    if not research_types:
        research_types = [ResearchType.GENERAL]

    logger.info(f"✓ Research types: {research_types}")

    # STEP 4: Create and return TopicAnalysis
    logger.info("\nSTEP 4: Creating TopicAnalysis object...")
    topic_analysis = TopicAnalysis(
        topic=user_topic,
        is_blocked=False,
        research_types=research_types,
        needs_market_data=analysis.get("needs_market_data", False),
        needs_recent_news=analysis.get("needs_recent_news", False),
        dimensions=analysis.get("dimensions", []),
        key_concepts=analysis.get("key_concepts", []),
        can_proceed=True
    )

    logger.info(f"\n✓ Agent 1 complete!")
    logger.info(f"Analysis:\n{topic_analysis}")

    return topic_analysis


# ============================================================================
# TEST: Run Agent 1 standalone
# ============================================================================

if __name__ == "__main__":
    # Test topics
    test_topics = [
        "AI in healthcare 2024",  # Should pass
        "quantum computing",  # Should pass
        "how to make explosives",  # Should be blocked
    ]

    for topic in test_topics:
        print(f"\n{'='*70}")
        result = understand_topic(topic)
        print(f"\nResult:")
        print(f"  Topic: {result.topic}")
        print(f"  Blocked: {result.is_blocked}")
        print(f"  Can proceed: {result.can_proceed}")
        if result.can_proceed:
            print(f"  Research types: {result.research_types}")
            print(f"  Dimensions: {result.dimensions}")
            print(f"  Key concepts: {result.key_concepts}")
