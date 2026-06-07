"""Data models for multi-agent research system"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ResearchType(str, Enum):
    """What type of research is this?"""
    TECH = "tech"
    BUSINESS = "business"
    SCIENCE = "science"
    GENERAL = "general"


class TopicAnalysis(BaseModel):
    """Agent 1 output: Understanding of the topic"""
    topic: str
    is_blocked: bool = False
    block_reason: Optional[str] = None

    research_types: List[ResearchType]
    needs_market_data: bool = False
    needs_recent_news: bool = False

    dimensions: List[str] = []  # Key aspects of the topic
    key_concepts: List[str] = []

    can_proceed: bool = True


class ResearchTask(BaseModel):
    """Agent 2 output: One search task for research agents"""
    agent_id: int  # Which agent (3-7) does this
    task_name: str  # What to research
    search_queries: List[str]  # Specific queries to search for
    context: str = ""  # Why we're researching this


class ResearchPlan(BaseModel):
    """Agent 2 output: Complete research plan"""
    topic: str
    tasks: List[ResearchTask]
    total_agents: int = 5  # Agents 3-7


class Source(BaseModel):
    """One source found during research"""
    rank: int
    title: str
    url: str
    source_domain: str
    date: Optional[str] = None
    credibility_score: float = Field(ge=0, le=10)
    summary: str
    key_facts: List[str] = []


class ResearchResult(BaseModel):
    """Agents 3-7 output: Results from one research agent"""
    agent_id: int
    task_name: str
    sources_found: int
    sources: List[Source]


class VerifiedFact(BaseModel):
    """Agent 8 output: One fact that's been verified"""
    fact: str
    sources_count: int
    confidence_score: float = Field(ge=0, le=10)
    source_citations: List[str] = []
    contradictions: List[str] = []


class FactCheckResult(BaseModel):
    """Agent 8 output: Complete fact-checking results"""
    total_facts: int
    verified_facts: int
    verified_facts_list: List[VerifiedFact]
    confidence_stats: dict
    contradictions_found: int


class ReportSection(BaseModel):
    """One section of the final report"""
    title: str
    content: str
    facts_used: int
    sources_cited: List[str]


class FinalReport(BaseModel):
    """Agent 9 output: Complete research report"""
    topic: str
    title: str
    sections: List[ReportSection]
    abstract: str
    total_words: int
    sources_used: int
    total_citations: int
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class GeneratedOutput(BaseModel):
    """Agent 9: Files generated"""
    report_markdown: str
    pdf_path: Optional[str] = None
    ebook_path: Optional[str] = None
    citations_txt: Optional[str] = None
