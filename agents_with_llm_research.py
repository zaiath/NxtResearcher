"""
ENHANCED AGENTS - WITH REAL LLM RESEARCH

Each agent does:
1. Deep LLM analysis of its dimension
2. Creates ORIGINAL content
3. Extracts key findings
4. Returns research results
"""

import logging
import os
import json
import requests
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY and os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            if line.startswith("DEEPSEEK_API_KEY="):
                DEEPSEEK_API_KEY = line.split("=", 1)[1].strip()
                break

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

class ResearchAgent:
    def __init__(self, agent_num, name, focus, questions, topic):
        self.agent_num = agent_num
        self.name = name
        self.focus = focus
        self.questions = questions
        self.topic = topic
        self.logger = logging.getLogger(f"AGENT_{agent_num}")

    def research_with_llm(self):
        self.logger.info(f"[RESEARCH] Agent {self.agent_num}: {self.name}")

        questions_text = chr(10).join([f"- {q}" for q in self.questions[:5]])

        prompt = f"""You are a research expert for: {self.name}

TOPIC: "{self.topic}"

RESEARCH FOCUS: {self.focus}

KEY QUESTIONS TO ANSWER:
{questions_text}

Your task: Create ORIGINAL, DETAILED research content for this dimension.
NOT copy-paste, but ORIGINAL ANALYSIS.

Provide:
1. CURRENT STATE - What exists now
2. KEY FINDINGS - 5-7 original insights
3. TECHNICAL DETAILS - How it works/applies
4. CHALLENGES - What's difficult
5. OPPORTUNITIES - What's possible
6. FUTURE OUTLOOK - Where it's going

Write 800-1000 words of ORIGINAL research analysis."""

        try:
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000,
                "temperature": 0.85
            }

            response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
            response.raise_for_status()

            response_data = response.json()
            research_text = response_data["choices"][0]["message"]["content"]

            self.logger.info(f"[OK] Agent {self.agent_num} research complete")

            return {
                "agent_num": self.agent_num,
                "name": self.name,
                "focus": self.focus,
                "research_content": research_text,
                "word_count": len(research_text.split()),
                "status": "complete",
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"[ERROR] Agent {self.agent_num}: {e}")
            return {
                "agent_num": self.agent_num,
                "name": self.name,
                "error": str(e),
                "status": "failed"
            }

def run_research_agents(topic, agents_plan):
    """Run all research agents in parallel."""

    logger.info(f"\n{'='*70}")
    logger.info(f"RUNNING RESEARCH AGENTS - PARALLEL EXECUTION")
    logger.info(f"Topic: {topic}")
    logger.info(f"{'='*70}")

    # Create agent objects
    agents = []
    for dim in agents_plan.get("research_dimensions", []):
        agent = ResearchAgent(
            agent_num=dim.get("agent_number"),
            name=dim.get("name", "Unknown"),
            focus=dim.get("research_focus", ""),
            questions=dim.get("key_questions", []),
            topic=topic
        )
        agents.append(agent)

    logger.info(f"[START] Running {len(agents)} agents in parallel...")

    # Run in parallel
    results = []
    with ThreadPoolExecutor(max_workers=min(5, len(agents))) as executor:
        futures = [executor.submit(agent.research_with_llm) for agent in agents]

        for i, future in enumerate(futures, 1):
            try:
                result = future.result(timeout=120)
                results.append(result)
                logger.info(f"[{i}/{len(agents)}] Complete: {result.get('name', 'Unknown')}")
            except Exception as e:
                logger.error(f"[ERROR] Agent failed: {e}")

    logger.info(f"\n[COMPLETE] All {len(results)} agents finished research")

    return results

if __name__ == "__main__":
    print("[TEST] Enhanced agents with LLM research")
