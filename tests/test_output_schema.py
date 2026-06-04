"""Tests for output schema compliance."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


# Expected response schema structure
EXPECTED_RESULT_FIELDS = [
    "overall_score",
    "idea_strength", 
    "technical_depth",
    "demo_clarity",
    "feasibility",
    "impact",
    "brutal_feedback",
    "risks",
    "mvp_plan",
    "what_to_build_first",
    "judge_questions",
    "limitations"
]

EXPECTED_MODEL_INFO_FIELDS = [
    "model_type",
    "version"
]

SCORE_FIELDS = [
    "overall_score",
    "idea_strength",
    "technical_depth", 
    "demo_clarity",
    "feasibility",
    "impact"
]

ARRAY_FIELDS = [
    "risks",
    "mvp_plan",
    "what_to_build_first",
    "judge_questions",
    "limitations"
]


def test_response_has_required_top_level_fields():
    """Test that response has success, result, and model_info fields."""
    payload = {
        "hackathon_theme": "Test Theme",
        "judging_criteria": "Test Criteria",
        "project_idea": "Test project idea description",
        "team_skills": "Test skills",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    
    # Check top-level fields
    assert "success" in data, "Response missing 'success' field"
    assert "result" in data, "Response missing 'result' field"
    assert "model_info" in data, "Response missing 'model_info' field"
    
    assert isinstance(data["success"], bool), "'success' should be boolean"


def test_result_has_all_required_fields():
    """Test that result object contains all required fields."""
    payload = {
        "hackathon_theme": "Innovation",
        "judging_criteria": "Technical merit",
        "project_idea": "A comprehensive solution for modern problems",
        "team_skills": "Programming and design",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    result = response.json()["result"]
    
    for field in EXPECTED_RESULT_FIELDS:
        assert field in result, f"Result missing required field: {field}"


def test_model_info_has_required_fields():
    """Test that model_info contains required fields."""
    payload = {
        "hackathon_theme": "Tech",
        "judging_criteria": "Good ideas",
        "project_idea": "Something cool",
        "team_skills": "Coding",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    model_info = response.json()["model_info"]
    
    for field in EXPECTED_MODEL_INFO_FIELDS:
        assert field in model_info, f"Model info missing required field: {field}"
    
    # Verify expected values
    assert model_info["model_type"] == "baseline-rubric-v1"
    assert model_info["version"] == "hackathon-v1"


def test_scores_are_integers_0_to_100():
    """Test that all score fields are integers between 0 and 100."""
    payload = {
        "hackathon_theme": "Any theme",
        "judging_criteria": "Any criteria",
        "project_idea": "A detailed project idea with multiple sentences. This should have enough content.",
        "team_skills": "Multiple skills listed here",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    result = response.json()["result"]
    
    for field in SCORE_FIELDS:
        value = result[field]
        assert isinstance(value, int), f"{field} should be integer, got {type(value)}"
        assert 0 <= value <= 100, f"{field} should be 0-100, got {value}"


def test_array_fields_contain_strings():
    """Test that array fields contain lists of strings."""
    payload = {
        "hackathon_theme": "Theme",
        "judging_criteria": "Criteria",
        "project_idea": "Project idea",
        "team_skills": "Skills",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    result = response.json()["result"]
    
    for field in ARRAY_FIELDS:
        value = result[field]
        assert isinstance(value, list), f"{field} should be a list, got {type(value)}"
        for item in value:
            assert isinstance(item, str), f"{field} items should be strings"


def test_brutal_feedback_is_string():
    """Test that brutal_feedback is a non-empty string."""
    payload = {
        "hackathon_theme": "Theme",
        "judging_criteria": "Criteria", 
        "project_idea": "Project idea",
        "team_skills": "Skills",
        "time_limit_hours": 24
    }
    
    response = client.post("/analyze-idea", json=payload)
    assert response.status_code == 200
    
    result = response.json()["result"]
    feedback = result["brutal_feedback"]
    
    assert isinstance(feedback, str), "brutal_feedback should be a string"
    assert len(feedback) > 0, "brutal_feedback should not be empty"


def test_schema_stability_multiple_requests():
    """Test that schema is stable across multiple requests."""
    payloads = [
        {
            "hackathon_theme": "Theme 1",
            "judging_criteria": "Criteria 1",
            "project_idea": "Idea 1",
            "team_skills": "Skills 1",
            "time_limit_hours": 12
        },
        {
            "hackathon_theme": "Theme 2", 
            "judging_criteria": "Criteria 2",
            "project_idea": "Idea 2 with more detail and specificity",
            "team_skills": "Skills 2 extended",
            "time_limit_hours": 48
        },
        {
            "hackathon_theme": "Theme 3",
            "judging_criteria": "Criteria 3",
            "project_idea": "Idea 3 very detailed description with numbers like 100 users and 5 features",
            "team_skills": "Python JavaScript React Node",
            "time_limit_hours": 72
        }
    ]
    
    for payload in payloads:
        response = client.post("/analyze-idea", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify structure is consistent
        assert set(data.keys()) == {"success", "result", "model_info"}
        assert set(data["result"].keys()) == set(EXPECTED_RESULT_FIELDS)
        assert set(data["model_info"].keys()) == set(EXPECTED_MODEL_INFO_FIELDS)
