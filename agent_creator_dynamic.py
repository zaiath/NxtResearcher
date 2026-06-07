"""
DYNAMIC AGENT CREATOR

Takes Agent 1 plan and creates N agents automatically.
Each agent researches its specific dimension.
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

# Dynamic Researcher Base Class
class DynamicResearcher:
    def __init__(self, agent_num, name, focus, questions):
        self.agent_num = agent_num
        self.name = name
        self.focus = focus
        self.questions = questions
        self.logger = logging.getLogger(f"AGENT {agent_num}")

    def research(self, topic):
        self.logger.info(f"[AGENT {self.agent_num}] {self.name}")
        self.logger.info(f"  Focus: {self.focus}")
        self.logger.info(f"  Questions: {len(self.questions)}")
        
        # Deep LLM analysis
        prompt = f"""Research expert for: {self.name}

TOPIC: "{topic}"

RESEARCH FOCUS: {self.focus}

KEY QUESTIONS:
{chr(10).join(['- ' + q for q in self.questions[:5]])}

Provide ORIGINAL analysis and insights (CREATE new content, not copy).
Return JSON with your research findings."""

        try:
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1500,
                "temperature": 0.8
            }

            response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
            response.raise_for_status()

            response_data = response.json()
            analysis = response_data["choices"][0]["message"]["content"]

            self.logger.info(f"  [OK] Research complete")

            return {
                "agent_num": self.agent_num,
                "name": self.name,
                "focus": self.focus,
                "analysis": analysis,
                "status": "complete"
            }

        except Exception as e:
            self.logger.error(f"  [ERROR] {e}")
            return {
                "agent_num": self.agent_num,
                "name": self.name,
                "error": str(e),
                "status": "failed"
            }

# Create agents from plan
def create_agents_from_plan(plan):
    agents = []
    for dim in plan.get("research_dimensions", []):
        agent = DynamicResearcher(
            agent_num=dim.get("agent_number"),
            name=dim.get("name", "Unknown"),
            focus=dim.get("research_focus", ""),
            questions=dim.get("key_questions", [])
        )
        agents.append(agent)
    return agents

# Run all agents in parallel
def run_agents_parallel(agents, topic):
    logger.info(f"\n{'='*70}")
    logger.info(f"RUNNING {len(agents)} DYNAMIC AGENTS IN PARALLEL")
    logger.info(f"{'='*70}")

    results = []
    with ThreadPoolExecutor(max_workers=min(5, len(agents))) as executor:
        futures = [agent.research(topic) for agent in agents]
        
        for future in futures:
            try:
                result = future
                results.append(result)
                logger.info(f"[COMPLETE] Agent {result.get('agent_num')} done")
            except Exception as e:
                logger.error(f"[ERROR] {e}")

    return results

if __name__ == "__main__":
    # Mock plan
    mock_plan = {
        "research_dimensions": [
            {
                "agent_number": 3,
                "name": "Agent 3: Technical Analysis",
                "research_focus": "How quantum computing works with LLM",
                "key_questions": ["Q1", "Q2", "Q3"]
            },
            {
                "agent_number": 4,
                "name": "Agent 4: Performance",
                "research_focus": "Speed and efficiency gains",
                "key_questions": ["Q1", "Q2", "Q3"]
            }
        ]
    }

    agents = create_agents_from_plan(mock_plan)
    results = run_agents_parallel(agents, "Quantum Computing in LLM")

    print(f"\n[SUMMARY] {len(results)} agents completed")
