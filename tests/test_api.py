"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test GET /health returns status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "hackjudge-ai-model-service"


def test_model_info_endpoint():
    """Test GET /model-info returns model information."""
    response = client.get("/model-info")
    assert response.status_code == 200
    data = response.json()
    assert data["model_name"] == "hackjudge-ai-model-service"
    assert data["model_type"] == "baseline-rubric-v1"
    assert data["version"] == "hackathon-v1"
    assert data["status"] == "prototype"
    assert isinstance(data["limitations"], list)


def test_analyze_idea_valid_request():
    """Test POST /analyze-idea with valid input returns 200 and structured JSON."""
    payload = {
        "hackathon_theme": "Sustainability",
        "judging_criteria": "Innovation, Impact, Technical Excellence",
        "project_idea": "A mobile app that helps users track their carbon footprint by scanning product barcodes and showing environmental impact scores.",
        "team_skills": "Python, React Native, Machine Learning, Data Science",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "result" in data
    assert "model_info" in data
    
    # Check result structure
    result = data["result"]
    assert "overall_score" in result
    assert "idea_strength" in result
    assert "technical_depth" in result
    assert "demo_clarity" in result
    assert "feasibility" in result
    assert "impact" in result
    assert "brutal_feedback" in result
    assert "risks" in result
    assert "mvp_plan" in result
    assert "what_to_build_first" in result
    assert "judge_questions" in result
    assert "limitations" in result
    
    # Check model_info structure
    model_info = data["model_info"]
    assert model_info["model_type"] == "baseline-rubric-v1"
    assert model_info["version"] == "hackathon-v1"


def test_analyze_idea_scores_in_range():
    """Test that all scores are integers between 0 and 100."""
    payload = {
        "hackathon_theme": "Health Tech",
        "judging_criteria": "Innovation and feasibility",
        "project_idea": "Telemedicine platform for rural areas",
        "team_skills": "Full stack development",
        "time_limit_hours": 48
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    result = data["result"]
    
    score_fields = ["overall_score", "idea_strength", "technical_depth", 
                    "demo_clarity", "feasibility", "impact"]
    
    for field in score_fields:
        assert field in result
        score = result[field]
        assert isinstance(score, int), f"{field} should be an integer"
        assert 0 <= score <= 100, f"{field} should be between 0 and 100, got {score}"


def test_analyze_idea_empty_project_idea():
    """Test that empty project_idea returns validation error."""
    payload = {
        "hackathon_theme": "AI",
        "judging_criteria": "Innovation",
        "project_idea": "",
        "team_skills": "Python",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 422  # Validation error


def test_analyze_idea_missing_fields():
    """Test that missing required fields returns validation error."""
    payload = {
        "hackathon_theme": "AI"
        # Missing other required fields
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 422  # Validation error


def test_analyze_idea_whitespace_only():
    """Test that whitespace-only fields return validation error."""
    payload = {
        "hackathon_theme": "   ",
        "judging_criteria": "Innovation",
        "project_idea": "Some idea",
        "team_skills": "Python",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 422  # Validation error


def test_analyze_idea_array_fields_are_lists():
    """Test that array fields in response are actually lists of strings."""
    payload = {
        "hackathon_theme": "Education",
        "judging_criteria": "Impact and innovation",
        "project_idea": "Online learning platform for underprivileged students",
        "team_skills": "Web development, UI/UX design",
        "time_limit_hours": 36
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    result = data["result"]
    
    array_fields = ["risks", "mvp_plan", "what_to_build_first", 
                    "judge_questions", "limitations"]
    
    for field in array_fields:
        assert field in result
        assert isinstance(result[field], list), f"{field} should be a list"
        if len(result[field]) > 0:
            assert isinstance(result[field][0], str), f"{field} should contain strings"


def test_root_endpoint():
    """Test GET / returns service info."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "hackjudge-ai-model-service"
    assert "version" in data
