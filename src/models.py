"""
Data models for JD-Resume matching analysis.
Pydantic models ensure type safety and document the expected output structure.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class DetailedScores(BaseModel):
    """Detailed dimension scores for the matching analysis."""
    technical_stack: int = Field(default=0, ge=0, le=100, description="Technical stack match score")
    project_experience: int = Field(default=0, ge=0, le=100, description="Project experience match score")
    soft_skills: int = Field(default=0, ge=0, le=100, description="Soft skills match score")


class MatchResult(BaseModel):
    """Structured analysis result from the LLM."""
    match_score: int = Field(ge=0, le=100, description="Overall match score (0-100)")
    detailed_scores: DetailedScores = Field(default_factory=DetailedScores)
    strengths: List[str] = Field(default_factory=list, description="List of candidate strengths")
    weaknesses: List[str] = Field(default_factory=list, description="List of candidate weaknesses")
    suggestions: List[str] = Field(default_factory=list, description="Actionable improvement suggestions")
    summary: str = Field(default="", description="Brief overall assessment (50 chars max)")

    class Config:
        json_schema_extra = {
            "example": {
                "match_score": 85,
                "detailed_scores": {
                    "technical_stack": 80,
                    "project_experience": 90,
                    "soft_skills": 75
                },
                "strengths": ["Python skills match", "Flask framework experience"],
                "weaknesses": ["No FastAPI experience", "Docker familiarity is basic"],
                "suggestions": ["Learn FastAPI fundamentals", "Deepen Docker knowledge"],
                "summary": "Strong overall match with minor gaps in preferred tech stack."
            }
        }


class AnalysisRequest(BaseModel):
    """Input data for an analysis request."""
    jd_text: str = Field(min_length=1, description="Job description text")
    resume_text: str = Field(min_length=1, description="Resume text")
    model: str = Field(default="gpt-4o-mini", description="LLM model name")

    class Config:
        json_schema_extra = {
            "example": {
                "jd_text": "Looking for a Python developer with FastAPI experience...",
                "resume_text": "Experienced Python developer with Flask and Django...",
                "model": "gpt-4o-mini"
            }
        }
