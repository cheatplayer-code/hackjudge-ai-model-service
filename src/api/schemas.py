"""Pydantic schemas for API request/response validation."""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional


class AnalyzeIdeaRequest(BaseModel):
    """Request schema for POST /analyze-idea endpoint."""
    
    hackathon_theme: str = Field(..., min_length=1, description="Theme of the hackathon")
    judging_criteria: str = Field(..., min_length=1, description="Judging criteria for the hackathon")
    project_idea: str = Field(..., min_length=1, description="Description of the project idea")
    team_skills: str = Field(..., min_length=1, description="Skills available in the team")
    time_limit_hours: int = Field(default=24, ge=1, le=720, description="Time limit in hours (1-720)")

    @field_validator('hackathon_theme', 'judging_criteria', 'project_idea', 'team_skills')
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Validate that string fields are not empty or whitespace-only."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace-only")
        return v.strip()


class AnalysisResult(BaseModel):
    """Schema for analysis result returned by the model."""
    
    overall_score: int = Field(..., ge=0, le=100, description="Overall score 0-100")
    idea_strength: int = Field(..., ge=0, le=100, description="Idea strength score 0-100")
    technical_depth: int = Field(..., ge=0, le=100, description="Technical depth score 0-100")
    demo_clarity: int = Field(..., ge=0, le=100, description="Demo clarity score 0-100")
    feasibility: int = Field(..., ge=0, le=100, description="Feasibility score 0-100")
    impact: int = Field(..., ge=0, le=100, description="Impact score 0-100")
    brutal_feedback: str = Field(..., description="Honest feedback about the idea")
    risks: List[str] = Field(..., description="List of identified risks")
    mvp_plan: List[str] = Field(..., description="MVP development plan")
    what_to_build_first: List[str] = Field(..., description="Prioritized first steps")
    judge_questions: List[str] = Field(..., description="Likely judge questions")
    limitations: List[str] = Field(..., description="Known limitations of this analysis")


class ModelInfo(BaseModel):
    """Schema for model information."""
    
    model_type: str = Field(..., description="Type of model used")
    version: str = Field(..., description="Version identifier")


class AnalyzeIdeaResponse(BaseModel):
    """Response schema for POST /analyze-idea endpoint."""
    
    success: bool = Field(..., description="Whether the analysis succeeded")
    result: AnalysisResult = Field(..., description="Analysis results")
    model_info: ModelInfo = Field(..., description="Information about the model used")


class HealthResponse(BaseModel):
    """Response schema for GET /health endpoint."""
    
    status: str = Field(..., description="Health status")
    service: str = Field(..., description="Service name")


class ModelInfoResponse(BaseModel):
    """Response schema for GET /model-info endpoint."""
    
    model_name: str = Field(..., description="Name of the model")
    model_type: str = Field(..., description="Type of model")
    version: str = Field(..., description="Version identifier")
    status: str = Field(..., description="Current status")
    limitations: List[str] = Field(..., description="Known limitations")
