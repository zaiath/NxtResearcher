"""
AGENT 2: Research Planner

What this agent does:
1. Receives TopicAnalysis from Agent 1
2. Takes the dimensions and key concepts
3. Creates specific research tasks (one per dimension)
4. Generates search queries for each task
5. Assigns each task to research agents (3-7)
6. Returns complete ResearchPlan

This prepares everything for Agents 3-7 to execute in parallel.
"""

import logging
import os
import json
import requests
from typing import List

from models import TopicAnalysis, ResearchTask, ResearchPlan

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get DeepSeek API key
script_dir = os.path.dirname(os.path.abspath(__file__))
env_file = os.path.join(script_dir, ".env")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY and os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            if line.startswith("DEEPSEEK_API_KEY="):
                DEEPSEEK_API_KEY = line.split("=", 1)[1].strip()
                break

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found")

logger.info("DeepSeek API configured for Agent 2")

# ============================================================================
# FUNCTION: Call DeepSeek to generate search queries
# ============================================================================

def generate_search_queries(topic: str, dimension: str, key_concepts: List[str]) -> List[str]:
    """
    Use DeepSeek to generate specific search queries for a research dimension.

    Args:
        topic: The main research topic
        dimension: One specific dimension/aspect to research
        key_concepts: List of key concepts for the topic

    Returns:
        List of 3-5 specific search queries
    """

    logger.info(f"Generating search queries for dimension: {dimension}")

    # The prompt we send to DeepSeek
    prompt = f"""You are a research expert. Generate specific search queries for one aspect of a research topic.

Main Topic: "{topic}"
Dimension to research: "{dimension}"
Key Concepts: {', '.join(key_concepts)}

Generate 4-5 specific Google-friendly search queries that will find the BEST information about this dimension.
Make queries specific, current, and realistic.

Return as JSON array:
[
    "search query 1",
    "search query 2",
    "search query 3",
    "search query 4",
    "search query 5"
]

Only return the JSON array, nothing else."""

    try:
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 300,
            "temperature": 0.7
        }

        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()

        response_data = response.json()
        response_text = response_data["choices"][0]["message"]["content"]

        logger.debug(f"DeepSeek response: {response_text}")

        # Parse JSON from response
        try:
            # Find JSON array in response
            start = response_text.find("[")
            end = response_text.rfind("]") + 1
            json_str = response_text[start:end]
            queries = json.loads(json_str)
            logger.info(f"✓ Generated {len(queries)} queries")
            return queries
        except Exception as e:
            logger.warning(f"Error parsing queries: {e}")
            # Fallback: use dimension as query
            return [f"{topic} {dimension}"]

    except Exception as e:
        logger.error(f"Error calling DeepSeek: {e}")
        return [f"{topic} {dimension}"]


# ============================================================================
# MAIN FUNCTION: Plan Research (Agent 2)
# ============================================================================

def plan_research(topic_analysis: TopicAnalysis) -> ResearchPlan:
    """
    Agent 2: Main function that creates a research plan.

    Takes output from Agent 1 and creates specific research tasks.

    Args:
        topic_analysis: TopicAnalysis object from Agent 1

    Returns:
        ResearchPlan object with all tasks and queries
    """

    logger.info("=" * 70)
    logger.info("AGENT 2: RESEARCH PLANNER")
    logger.info(f"Input topic: {topic_analysis.topic}")
    logger.info(f"Dimensions to research: {len(topic_analysis.dimensions)}")
    logger.info("=" * 70)

    # STEP 1: Check if we can proceed
    if not topic_analysis.can_proceed or topic_analysis.is_blocked:
        logger.error("Cannot plan research for blocked topic")
        return ResearchPlan(topic=topic_analysis.topic, tasks=[])

    # STEP 2: Create research tasks (one per dimension)
    logger.info("\nSTEP 1: Creating research tasks...")
    tasks = []

    # We have agents 3-7 = 5 research agents
    max_agents = 5
    num_tasks = min(len(topic_analysis.dimensions), max_agents)

    for idx, dimension in enumerate(topic_analysis.dimensions[:num_tasks]):
        agent_id = 3 + idx  # Agents 3, 4, 5, 6, 7

        logger.info(f"\n  Task {idx + 1}/{num_tasks}: {dimension}")
        logger.info(f"    → Assigned to Agent {agent_id}")

        # STEP 3: Generate search queries for this dimension
        logger.info(f"    → Generating search queries...")
        queries = generate_search_queries(
            topic=topic_analysis.topic,
            dimension=dimension,
            key_concepts=topic_analysis.key_concepts
        )

        # STEP 4: Create ResearchTask object
        task = ResearchTask(
            agent_id=agent_id,
            task_name=dimension,
            search_queries=queries,
            context=f"Research the {dimension} aspect of {topic_analysis.topic}"
        )

        tasks.append(task)
        logger.info(f"    ✓ Task created with {len(queries)} queries")

    # STEP 5: Create and return ResearchPlan
    logger.info("\nSTEP 2: Creating research plan...")
    research_plan = ResearchPlan(
        topic=topic_analysis.topic,
        tasks=tasks,
        total_agents=num_tasks
    )

    logger.info(f"\n✓ Agent 2 complete!")
    logger.info(f"Research plan created:")
    logger.info(f"  - Topic: {research_plan.topic}")
    logger.info(f"  - Total tasks: {len(research_plan.tasks)}")
    logger.info(f"  - Research agents assigned: {num_tasks}")

    return research_plan


# ============================================================================
# HELPER: Print research plan nicely
# ============================================================================

def print_research_plan(plan: ResearchPlan):
    """
    Pretty-print a research plan for the user.
    """
    print("\n" + "=" * 70)
    print(f"RESEARCH PLAN: {plan.topic}")
    print("=" * 70)

    for task in plan.tasks:
        print(f"\nAgent {task.agent_id}: {task.task_name}")
        print(f"Context: {task.context}")
        print(f"Search Queries:")
        for i, query in enumerate(task.search_queries, 1):
            print(f"  {i}. {query}")


# ============================================================================
# TEST: Run Agent 2 standalone
# ============================================================================

if __name__ == "__main__":
    # First run Agent 1 to get topic analysis
    from agent_1_understander import understand_topic

    test_topics = [
        "AI in healthcare 2024",
        "blockchain and cryptocurrency",
    ]

    for topic in test_topics:
        print(f"\n{'='*70}")
        print(f"Testing Agent 2 with: {topic}")
        print("=" * 70)

        # Step 1: Agent 1 analyzes topic
        logger.info("\n--- Running Agent 1 ---")
        topic_analysis = understand_topic(topic)

        # Step 2: Agent 2 creates research plan
        logger.info("\n--- Running Agent 2 ---")
        research_plan = plan_research(topic_analysis)

        # Step 3: Display plan
        print_research_plan(research_plan)
