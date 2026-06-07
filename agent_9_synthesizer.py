"""
AGENT 9: REPORT SYNTHESIZER

Takes all research from Agents 3-X and creates:
1. Final research paper
2. Original synthesis
3. Well-structured report
"""

import logging
import os
import json
import requests
from typing import List, Dict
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

def synthesize_final_report(topic, research_results):
    """
    Synthesize all research into final report.
    """

    logger.info(f"\n{'='*70}")
    logger.info(f"AGENT 9: REPORT SYNTHESIZER")
    logger.info(f"Topic: {topic}")
    logger.info(f"Researchers: {len(research_results)}")
    logger.info(f"{'='*70}")

    # Prepare research summary
    research_summary = "\n\n".join([
        f"RESEARCH {i+1}: {r.get('name', 'Unknown')}\n{r.get('research_content', 'N/A')[:500]}..."
        for i, r in enumerate(research_results[:5])  # Use first 5 for context
    ])

    prompt = f"""You are a research synthesis expert.

TOPIC: "{topic}"

RESEARCH SUMMARY (from {len(research_results)} research agents):
{research_summary}

Your task: Create a FINAL RESEARCH PAPER that:

1. ABSTRACT (100-150 words)
   - Summary of key findings
   - Research scope
   - Main contributions

2. INTRODUCTION (200-300 words)
   - Problem statement
   - Why this matters
   - Research questions

3. KEY FINDINGS (400-500 words)
   - Major discoveries from all agents
   - Interconnections between dimensions
   - Original insights

4. IMPLICATIONS (300-400 words)
   - What this means
   - Applications
   - Future directions

5. CONCLUSION (150-200 words)
   - Summary
   - Takeaways
   - Next steps

Write a COHESIVE, ORIGINAL research paper combining all dimensions.
Make it 1500+ words, well-structured, professional."""

    try:
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 3000,
            "temperature": 0.8
        }

        logger.info("[SYNTHESIZING] Creating final report...")

        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()

        response_data = response.json()
        final_report = response_data["choices"][0]["message"]["content"]

        logger.info(f"[OK] Final report synthesized")
        logger.info(f"  Length: {len(final_report.split())} words")

        return {
            "topic": topic,
            "title": f"Research Report: {topic}",
            "final_report": final_report,
            "research_agents_used": len(research_results),
            "word_count": len(final_report.split()),
            "generated": datetime.now().isoformat(),
            "status": "complete"
        }

    except Exception as e:
        logger.error(f"[ERROR] Synthesis failed: {e}")
        return {
            "topic": topic,
            "status": "failed",
            "error": str(e)
        }

if __name__ == "__main__":
    print("[TEST] Agent 9 Synthesizer")
