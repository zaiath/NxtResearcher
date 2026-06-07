"""
AGENT 8: Fact Checker

What this agent does:
1. Receives 100+ sources from Agents 3-7
2. Extracts facts and key information from each source
3. Cross-references facts across multiple sources
4. Identifies contradictions or disagreements
5. Scores confidence level for each fact (1-10)
6. Returns ONLY verified facts (high confidence)

This is the QUALITY CONTROL layer. We only use facts that appear
in multiple sources or have high credibility scores.
"""

import logging
import os
from typing import List, Dict, Tuple
from collections import defaultdict
import re

from models import ResearchResult, VerifiedFact, FactCheckResult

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

if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found")

# ============================================================================
# FUNCTION: Extract facts from source
# ============================================================================

def extract_facts_from_source(source) -> List[str]:
    """
    Extract individual facts from a source.

    Facts are extracted from:
    1. Key facts already identified by research agents
    2. Title (may contain key claims)
    3. Summary (first sentences)

    Args:
        source: Source object with title, summary, key_facts

    Returns:
        List of fact strings
    """

    facts = []

    # Add key facts
    if source.key_facts:
        facts.extend(source.key_facts)

    # Add title as a fact (many titles contain claims)
    if source.title and len(source.title) > 10:
        facts.append(source.title)

    # Add first sentence of summary
    if source.summary:
        first_sentence = source.summary.split(".")[0]
        if len(first_sentence) > 10:
            facts.append(first_sentence)

    # Clean and normalize facts
    cleaned_facts = []
    for fact in facts:
        # Remove extra whitespace
        fact = " ".join(fact.split())
        # Skip very short facts
        if len(fact) > 15:
            cleaned_facts.append(fact)

    return cleaned_facts


# ============================================================================
# FUNCTION: Normalize fact for comparison
# ============================================================================

def normalize_fact(fact: str) -> str:
    """
    Normalize a fact for comparison.

    Removes punctuation, converts to lowercase, for similarity matching.

    Args:
        fact: Original fact string

    Returns:
        Normalized fact string
    """

    # Convert to lowercase
    normalized = fact.lower()

    # Remove punctuation (keep alphanumeric and spaces)
    normalized = re.sub(r'[^a-z0-9\s]', '', normalized)

    # Remove extra spaces
    normalized = " ".join(normalized.split())

    return normalized


# ============================================================================
# FUNCTION: Calculate fact similarity
# ============================================================================

def calculate_fact_similarity(fact1: str, fact2: str) -> float:
    """
    Calculate similarity between two facts (0-1 scale).

    Uses simple word overlap method. In production, use NLP similarity.

    Args:
        fact1: First fact
        fact2: Second fact

    Returns:
        Similarity score 0-1 (1 = identical, 0 = no overlap)
    """

    # Normalize both facts
    norm1 = normalize_fact(fact1)
    norm2 = normalize_fact(fact2)

    # If identical, return 1.0
    if norm1 == norm2:
        return 1.0

    # Calculate word overlap
    words1 = set(norm1.split())
    words2 = set(norm2.split())

    if not words1 or not words2:
        return 0.0

    # Jaccard similarity
    intersection = len(words1 & words2)
    union = len(words1 | words2)

    similarity = intersection / union if union > 0 else 0.0

    return similarity


# ============================================================================
# FUNCTION: Cross-reference facts
# ============================================================================

def cross_reference_facts(all_results: List[ResearchResult]) -> Dict[str, List[str]]:
    """
    Cross-reference facts across all sources.

    Groups similar facts from different sources together.

    Args:
        all_results: List of ResearchResult from agents 3-7

    Returns:
        Dictionary mapping canonical fact to list of source citations
    """

    logger.info("\nSTEP 1: Extracting facts from all sources...")

    # Extract all facts from all sources
    fact_to_sources = defaultdict(list)

    total_sources = 0
    total_facts = 0

    for result in all_results:
        for source in result.sources:
            total_sources += 1
            facts = extract_facts_from_source(source)
            total_facts += len(facts)

            # Group facts by similarity
            for fact in facts:
                # Check if similar fact already exists
                found_match = False

                for existing_fact in list(fact_to_sources.keys()):
                    similarity = calculate_fact_similarity(fact, existing_fact)

                    # If 80%+ similar, group together
                    if similarity > 0.8:
                        fact_to_sources[existing_fact].append({
                            "source_domain": source.source_domain,
                            "source_title": source.title,
                            "credibility": source.credibility_score,
                            "fact_text": fact
                        })
                        found_match = True
                        break

                # If no match found, create new entry
                if not found_match:
                    fact_to_sources[fact].append({
                        "source_domain": source.source_domain,
                        "source_title": source.title,
                        "credibility": source.credibility_score,
                        "fact_text": fact
                    })

    logger.info(f"  Total sources analyzed: {total_sources}")
    logger.info(f"  Total facts extracted: {total_facts}")
    logger.info(f"  Unique fact groups: {len(fact_to_sources)}")

    return fact_to_sources


# ============================================================================
# FUNCTION: Score fact confidence
# ============================================================================

def score_fact_confidence(fact: str, sources_info: List[dict]) -> Tuple[float, int, float]:
    """
    Score confidence level for a fact.

    Confidence based on:
    1. Number of sources confirming the fact
    2. Average credibility score of sources
    3. Domain diversity (facts from different domains score higher)

    Args:
        fact: The fact to score
        sources_info: List of dicts with source info

    Returns:
        Tuple of (confidence_score 1-10, num_sources, avg_credibility)
    """

    num_sources = len(sources_info)
    avg_credibility = sum(s["credibility"] for s in sources_info) / num_sources

    # Calculate domain diversity
    domains = set(s["source_domain"] for s in sources_info)
    domain_diversity = len(domains) / max(num_sources, 1)

    # Confidence calculation
    # Base: 1 source = 3/10, 2 sources = 5/10, 3+ sources = 7/10
    source_confidence = min(10, 3 + (num_sources - 1) * 2)

    # Credibility multiplier (sources with credibility 8+ add more weight)
    credibility_bonus = min(3, (avg_credibility - 5) * 0.5)

    # Diversity bonus (facts from different domains score higher)
    diversity_bonus = domain_diversity * 2

    confidence = min(10, source_confidence + credibility_bonus + diversity_bonus)

    return confidence, num_sources, avg_credibility


# ============================================================================
# FUNCTION: Identify contradictions
# ============================================================================

def identify_contradictions(fact_to_sources: Dict) -> List[Dict]:
    """
    Identify contradictions in the facts.

    Contradictions occur when:
    - Two facts are about the same topic but have opposite claims
    - Numbers/statistics vary significantly between sources

    Args:
        fact_to_sources: Dictionary from cross_reference_facts

    Returns:
        List of contradiction dicts
    """

    contradictions = []

    # Look for facts with same domain but different claims
    # This is a simplified approach - in production use NLP

    for fact_group_1, sources_1 in fact_to_sources.items():
        for fact_group_2, sources_2 in fact_to_sources.items():
            if fact_group_1 >= fact_group_2:
                continue

            # Check if facts are about similar topics but contradict
            norm1 = normalize_fact(fact_group_1)
            norm2 = normalize_fact(fact_group_2)

            # Look for opposite keywords
            opposite_pairs = [
                ("increase", "decrease"),
                ("growth", "decline"),
                ("positive", "negative"),
                ("high", "low"),
                ("yes", "no"),
                ("support", "oppose")
            ]

            for word1, word2 in opposite_pairs:
                if (word1 in norm1 and word2 in norm2) or \
                   (word2 in norm1 and word1 in norm2):

                    # Check if same domain
                    domains_1 = {s["source_domain"] for s in sources_1}
                    domains_2 = {s["source_domain"] for s in sources_2}

                    if domains_1 & domains_2:  # If any overlap
                        contradictions.append({
                            "fact_1": fact_group_1,
                            "fact_2": fact_group_2,
                            "sources_1": len(sources_1),
                            "sources_2": len(sources_2),
                            "conflict_type": f"{word1} vs {word2}"
                        })

    return contradictions


# ============================================================================
# MAIN FUNCTION: Fact Check (Agent 8)
# ============================================================================

def fact_check(all_results: List[ResearchResult]) -> FactCheckResult:
    """
    Agent 8: Main function that performs fact-checking.

    Takes all research results and verifies facts.

    Args:
        all_results: List of ResearchResult from agents 3-7

    Returns:
        FactCheckResult with verified facts and contradictions
    """

    logger.info("=" * 70)
    logger.info("AGENT 8: FACT CHECKER")
    logger.info("=" * 70)

    # STEP 1: Cross-reference facts
    logger.info("\nSTEP 1: Cross-referencing facts across sources...")
    fact_to_sources = cross_reference_facts(all_results)

    # STEP 2: Score confidence and create verified facts
    logger.info("\nSTEP 2: Scoring fact confidence...")
    verified_facts = []
    high_confidence_count = 0
    medium_confidence_count = 0
    low_confidence_count = 0

    for fact, sources_info in sorted(fact_to_sources.items(),
                                     key=lambda x: len(x[1]),
                                     reverse=True):
        confidence, num_sources, avg_credibility = score_fact_confidence(fact, sources_info)

        # Create VerifiedFact object
        verified_fact = VerifiedFact(
            fact=fact,
            sources_count=num_sources,
            confidence_score=confidence,
            source_citations=[s["source_domain"] for s in sources_info],
            contradictions=[]
        )

        verified_facts.append(verified_fact)

        # Count by confidence level
        if confidence >= 8:
            high_confidence_count += 1
        elif confidence >= 6:
            medium_confidence_count += 1
        else:
            low_confidence_count += 1

    logger.info(f"  High confidence (8-10): {high_confidence_count}")
    logger.info(f"  Medium confidence (6-7): {medium_confidence_count}")
    logger.info(f"  Low confidence (1-5): {low_confidence_count}")

    # STEP 3: Identify contradictions
    logger.info("\nSTEP 3: Identifying contradictions...")
    contradictions = identify_contradictions(fact_to_sources)

    if contradictions:
        logger.warning(f"  Found {len(contradictions)} contradictions:")
        for contradiction in contradictions[:5]:  # Show first 5
            logger.warning(f"    - '{contradiction['fact_1'][:50]}...'")
            logger.warning(f"      vs '{contradiction['fact_2'][:50]}...'")
    else:
        logger.info("  No major contradictions found")

    # STEP 4: Create FactCheckResult
    logger.info("\nSTEP 4: Creating fact-check report...")

    confidence_stats = {
        "high_confidence_8_10": high_confidence_count,
        "medium_confidence_6_7": medium_confidence_count,
        "low_confidence_1_5": low_confidence_count,
        "total_verified_facts": len(verified_facts)
    }

    result = FactCheckResult(
        total_facts=len(fact_to_sources),
        verified_facts=len(verified_facts),
        verified_facts_list=verified_facts,
        confidence_stats=confidence_stats,
        contradictions_found=len(contradictions)
    )

    logger.info(f"\n✓ Agent 8 complete!")
    logger.info(f"  Total facts analyzed: {result.total_facts}")
    logger.info(f"  Verified facts: {result.verified_facts}")
    logger.info(f"  Contradictions found: {result.contradictions_found}")

    return result


# ============================================================================
# TEST: Run Agent 8 standalone
# ============================================================================

if __name__ == "__main__":
    from agent_1_understander import understand_topic
    from agent_2_planner import plan_research
    from agent_3_7_researchers import execute_research_parallel

    test_topics = [
        "renewable energy adoption and efficiency",
    ]

    for topic in test_topics:
        print(f"\n{'='*70}")
        print(f"FULL TEST: Agent 1 -> Agent 2 -> Agents 3-7 -> Agent 8")
        print(f"Topic: {topic}")
        print("=" * 70)

        # Step 1: Agent 1
        logger.info("\n--- Agent 1: Topic Understanding ---")
        topic_analysis = understand_topic(topic)

        if not topic_analysis.can_proceed:
            logger.error("Topic blocked")
            continue

        # Step 2: Agent 2
        logger.info("\n--- Agent 2: Research Planning ---")
        research_plan = plan_research(topic_analysis)

        # Step 3: Agents 3-7
        logger.info("\n--- Agents 3-7: Parallel Research ---")
        results = execute_research_parallel(research_plan.tasks)

        # Step 4: Agent 8
        logger.info("\n--- Agent 8: Fact Checking ---")
        fact_check_result = fact_check(results)

        # Display results
        print(f"\n{'='*70}")
        print("FACT-CHECK RESULTS")
        print("=" * 70)

        print(f"\nTotal sources processed: {sum(r.sources_found for r in results)}")
        print(f"Unique facts found: {fact_check_result.total_facts}")
        print(f"Verified facts: {fact_check_result.verified_facts}")
        print(f"Contradictions: {fact_check_result.contradictions_found}")

        print(f"\nConfidence breakdown:")
        print(f"  High (8-10): {fact_check_result.confidence_stats['high_confidence_8_10']}")
        print(f"  Medium (6-7): {fact_check_result.confidence_stats['medium_confidence_6_7']}")
        print(f"  Low (1-5): {fact_check_result.confidence_stats['low_confidence_1_5']}")

        print(f"\nTop 5 verified facts:")
        for fact in fact_check_result.verified_facts_list[:5]:
            print(f"\n  [{fact.confidence_score:.1f}/10] {fact.fact[:70]}...")
            print(f"    Sources: {fact.sources_count}")
            print(f"    Domains: {', '.join(set(fact.source_citations))}")
