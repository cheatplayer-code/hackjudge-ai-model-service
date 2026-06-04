"""Tests for the evaluation pipeline."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.run_evals import validate_schema, load_eval_cases


def test_validate_schema_valid_response():
    """Test that a valid response passes schema validation."""
    result = {
        "success": True,
        "result": {
            "overall_score": 75,
            "idea_strength": 80,
            "technical_depth": 70,
            "demo_clarity": 65,
            "feasibility": 85,
            "impact": 75,
            "brutal_feedback": "Good idea",
            "risks": ["Risk 1"],
            "mvp_plan": ["Step 1"],
            "what_to_build_first": ["First step"],
            "judge_questions": ["Question?"],
            "limitations": ["Limitation"]
        },
        "model_info": {
            "model_type": "baseline-rubric-v1",
            "version": "hackathon-v1"
        }
    }
    
    is_valid, errors = validate_schema(result)
    assert is_valid, f"Valid response failed: {errors}"
    assert len(errors) == 0


def test_validate_schema_missing_fields():
    """Test that missing fields are caught."""
    result = {
        "success": True,
        "result": {
            "overall_score": 75
        }
    }
    
    is_valid, errors = validate_schema(result)
    assert not is_valid
    assert any("Missing" in err for err in errors)


def test_validate_schema_score_out_of_range():
    """Test that out-of-range scores are caught."""
    result = {
        "success": True,
        "result": {
            "overall_score": 150,
            "idea_strength": 80,
            "technical_depth": 70,
            "demo_clarity": 65,
            "feasibility": 85,
            "impact": 75,
            "brutal_feedback": "Good",
            "risks": [],
            "mvp_plan": [],
            "what_to_build_first": [],
            "judge_questions": [],
            "limitations": []
        },
        "model_info": {"model_type": "test", "version": "test"}
    }
    
    is_valid, errors = validate_schema(result)
    assert not is_valid
    assert any("out of range" in err for err in errors)


def test_validate_schema_non_integer_score():
    """Test that non-integer scores are caught."""
    result = {
        "success": True,
        "result": {
            "overall_score": 75.5,
            "idea_strength": 80,
            "technical_depth": 70,
            "demo_clarity": 65,
            "feasibility": 85,
            "impact": 75,
            "brutal_feedback": "Good",
            "risks": [],
            "mvp_plan": [],
            "what_to_build_first": [],
            "judge_questions": [],
            "limitations": []
        },
        "model_info": {"model_type": "test", "version": "test"}
    }
    
    is_valid, errors = validate_schema(result)
    assert not is_valid
    assert any("must be integer" in err for err in errors)


def test_validate_schema_array_field_not_list():
    """Test that non-list array fields are caught."""
    result = {
        "success": True,
        "result": {
            "overall_score": 75,
            "idea_strength": 80,
            "technical_depth": 70,
            "demo_clarity": 65,
            "feasibility": 85,
            "impact": 75,
            "brutal_feedback": "Good",
            "risks": "not a list",
            "mvp_plan": [],
            "what_to_build_first": [],
            "judge_questions": [],
            "limitations": []
        },
        "model_info": {"model_type": "test", "version": "test"}
    }
    
    is_valid, errors = validate_schema(result)
    assert not is_valid
    assert any("must be array" in err for err in errors)


def test_load_eval_cases():
    """Test loading eval cases from JSONL file."""
    cases_path = Path(__file__).parent.parent / 'evals' / 'eval_cases.jsonl'
    
    if cases_path.exists():
        cases = load_eval_cases(str(cases_path))
        assert len(cases) > 0
        assert all('id' in c for c in cases)
        assert all('name' in c for c in cases)


def test_eval_cases_have_required_fields():
    """Test that all eval cases have required input fields."""
    cases_path = Path(__file__).parent.parent / 'evals' / 'eval_cases.jsonl'
    
    if cases_path.exists():
        cases = load_eval_cases(str(cases_path))
        required_fields = ['hackathon_theme', 'judging_criteria', 
                          'project_idea', 'team_skills']
        
        for case in cases:
            for field in required_fields:
                assert field in case, f"Case {case.get('id')} missing {field}"
