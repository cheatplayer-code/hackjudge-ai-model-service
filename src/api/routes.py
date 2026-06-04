"""API routes for the HackJudge service."""

from fastapi import APIRouter, HTTPException
from src.api.schemas import (
    AnalyzeIdeaRequest,
    AnalyzeIdeaResponse,
    AnalysisResult,
    ModelInfo,
    HealthResponse,
    ModelInfoResponse
)
from src.model.baseline import analyze_project

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        service="hackjudge-ai-model-service"
    )


@router.post("/analyze-idea", response_model=AnalyzeIdeaResponse)
async def analyze_idea(request: AnalyzeIdeaRequest):
    """Analyze a hackathon project idea and return structured scoring.
    
    This endpoint uses deterministic baseline scoring (not LLM).
    Scores are heuristic hackathon-readiness estimates (0-100).
    """
    try:
        result_dict = analyze_project(
            hackathon_theme=request.hackathon_theme,
            judging_criteria=request.judging_criteria,
            project_idea=request.project_idea,
            team_skills=request.team_skills,
            time_limit_hours=request.time_limit_hours
        )
        
        result = AnalysisResult(**result_dict)
        model_info = ModelInfo(
            model_type="baseline-rubric-v1",
            version="hackathon-v1"
        )
        
        return AnalyzeIdeaResponse(
            success=True,
            result=result,
            model_info=model_info
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/model-info", response_model=ModelInfoResponse)
async def get_model_info():
    """Return information about the model/service."""
    return ModelInfoResponse(
        model_name="hackjudge-ai-model-service",
        model_type="baseline-rubric-v1",
        version="hackathon-v1",
        status="prototype",
        limitations=[
            "Uses heuristic scoring, not machine learning",
            "Scores are estimates, not validated metrics",
            "Does not account for team dynamics",
            "May miss domain-specific nuances",
            "No LLM integration yet"
        ]
    )
