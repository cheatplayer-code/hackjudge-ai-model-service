#!/usr/bin/env python3
"""Lightweight evaluation pipeline for hackjudge-ai-model-service.

This script runs heuristic demo/eval testing on the baseline scoring system.
It is NOT scientific ML evaluation - just practical validation of the API behavior.

Usage:
    python evals/run_evals.py

Output:
    - Console summary with pass/fail counts
    - Detailed results saved to evals/results/latest.json
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model.baseline import analyze_project


def load_eval_cases(path: str) -> List[Dict[str, Any]]:
    """Load eval cases from JSONL file."""
    cases = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def validate_schema(result: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate that the result matches expected schema.
    
    Returns:
        (is_valid, list_of_errors)
    """
    errors = []
    
    # Check required top-level fields
    if 'success' not in result:
        errors.append("Missing 'success' field")
    elif not isinstance(result['success'], bool):
        errors.append("'success' must be boolean")
    
    if 'result' not in result:
        errors.append("Missing 'result' field")
        return False, errors
    
    if 'model_info' not in result:
        errors.append("Missing 'model_info' field")
    
    res = result.get('result', {})
    
    # Check score fields (must be integers 0-100)
    score_fields = [
        'overall_score', 'idea_strength', 'technical_depth',
        'demo_clarity', 'feasibility', 'impact'
    ]
    
    for field in score_fields:
        if field not in res:
            errors.append(f"Missing score field: {field}")
        elif not isinstance(res[field], int):
            errors.append(f"{field} must be integer, got {type(res[field]).__name__}")
        elif not (0 <= res[field] <= 100):
            errors.append(f"{field}={res[field]} out of range [0, 100]")
    
    # Check string fields
    if 'brutal_feedback' not in res:
        errors.append("Missing 'brutal_feedback' field")
    elif not isinstance(res['brutal_feedback'], str):
        errors.append("'brutal_feedback' must be string")
    
    # Check array fields (must be lists of strings)
    array_fields = ['risks', 'mvp_plan', 'what_to_build_first', 
                    'judge_questions', 'limitations']
    
    for field in array_fields:
        if field not in res:
            errors.append(f"Missing array field: {field}")
        elif not isinstance(res[field], list):
            errors.append(f"{field} must be array")
        else:
            for i, item in enumerate(res[field]):
                if not isinstance(item, str):
                    errors.append(f"{field}[{i}] must be string, got {type(item).__name__}")
    
    # Check model_info
    if 'model_info' in result:
        mi = result['model_info']
        if 'model_type' not in mi:
            errors.append("Missing model_info.model_type")
        if 'version' not in mi:
            errors.append("Missing model_info.version")
    
    return len(errors) == 0, errors


def run_single_eval(case: Dict[str, Any]) -> Dict[str, Any]:
    """Run a single eval case and return detailed results."""
    case_id = case.get('id', 'unknown')
    case_name = case.get('name', 'unnamed')
    
    result = {
        'id': case_id,
        'name': case_name,
        'passed_schema': False,
        'schema_errors': [],
        'scores': {},
        'expected_min_score': case.get('expected_min_score'),
        'expected_max_score': case.get('expected_max_score'),
        'score_in_range': None,
        'should_fail': case.get('should_fail', False),
        'actually_failed': False,
        'error_message': None,
        'suspicious': [],
        'raw_result': None
    }
    
    try:
        # Call the baseline analysis function directly
        output = analyze_project(
            hackathon_theme=case.get('hackathon_theme', ''),
            judging_criteria=case.get('judging_criteria', ''),
            project_idea=case.get('project_idea', ''),
            team_skills=case.get('team_skills', ''),
            time_limit_hours=case.get('time_limit_hours', 24)
        )
        
        # Wrap in API response format
        api_response = {
            'success': True,
            'result': output,
            'model_info': {
                'model_type': 'baseline-rubric-v1',
                'version': 'hackathon-v1'
            }
        }
        
        result['raw_result'] = api_response
        result['scores'] = {k: v for k, v in output.items() 
                          if k.endswith('_score') or k in ['idea_strength', 'technical_depth', 'demo_clarity', 'feasibility', 'impact']}
        
        # Validate schema
        is_valid, errors = validate_schema(api_response)
        result['passed_schema'] = is_valid
        result['schema_errors'] = errors
        
        # Check if should have failed but didn't
        if case.get('should_fail'):
            result['actually_failed'] = False  # It succeeded when it should fail
            result['error_message'] = "Expected validation error but got success"
        else:
            result['actually_failed'] = False
            
            # Check score range expectations
            overall = output.get('overall_score', 0)
            exp_min = case.get('expected_min_score')
            exp_max = case.get('expected_max_score')
            
            if exp_min is not None and overall < exp_min:
                result['score_in_range'] = False
                result['suspicious'].append(
                    f"overall_score={overall} below expected minimum {exp_min}"
                )
            elif exp_max is not None and overall > exp_max:
                result['score_in_range'] = False
                result['suspicious'].append(
                    f"overall_score={overall} above expected maximum {exp_max}"
                )
            else:
                result['score_in_range'] = True if (exp_min or exp_max) else None
                
            # Check for obviously wrong scores
            if output.get('feasibility', 0) > 80 and case.get('time_limit_hours', 24) < 12:
                result['suspicious'].append(
                    "High feasibility score despite very short timeline"
                )
            
            if len(output.get('risks', [])) == 0:
                result['suspicious'].append("No risks identified - may be too optimistic")
                
    except Exception as e:
        result['actually_failed'] = True
        result['error_message'] = str(e)
        
        # If it should fail, this is actually correct
        if case.get('should_fail'):
            result['passed_schema'] = True  # Correctly rejected
    
    return result


def run_all_evals(cases_path: str, output_path: str) -> Dict[str, Any]:
    """Run all eval cases and save results."""
    cases = load_eval_cases(cases_path)
    results = []
    
    for case in cases:
        result = run_single_eval(case)
        results.append(result)
    
    # Calculate summary statistics
    total = len(results)
    passed_schema = sum(1 for r in results if r['passed_schema'])
    failed = total - passed_schema
    passed_with_expected_scores = sum(
        1 for r in results 
        if r['passed_schema'] and not r['should_fail'] and r['score_in_range'] != False
    )
    
    # Calculate average overall score (only for successful analyses)
    overall_scores = [
        r['scores'].get('overall_score', 0) 
        for r in results 
        if r['raw_result'] and not r['should_fail']
    ]
    avg_overall = sum(overall_scores) / len(overall_scores) if overall_scores else 0
    
    # Collect suspicious cases
    suspicious_cases = [
        {'name': r['name'], 'reasons': r['suspicious']}
        for r in results if r['suspicious']
    ]
    
    # Collect failed cases details
    failed_cases = [
        {'name': r['name'], 'error': r['error_message'], 'schema_errors': r['schema_errors']}
        for r in results if not r['passed_schema']
    ]
    
    summary = {
        'total_cases': total,
        'passed_schema_checks': passed_schema,
        'failed_schema_checks': failed,
        'passed_with_expected_scores': passed_with_expected_scores,
        'average_overall_score': round(avg_overall, 2),
        'suspicious_cases': suspicious_cases,
        'failed_cases': failed_cases,
        'known_limitations': [
            "Heuristic scoring, not ML/AI",
            "Keyword-based analysis can be gamed",
            "No semantic understanding",
            "Score expectations are rough estimates",
            "Cannot validate actual problem/solution viability"
        ]
    }
    
    # Build full output
    output = {
        'timestamp': datetime.now().isoformat(),
        'model_info': {
            'model_type': 'baseline-rubric-v1',
            'version': 'hackathon-v1'
        },
        'summary': summary,
        'detailed_results': results
    }
    
    # Save to file
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    return output


def print_summary(output: Dict[str, Any]) -> None:
    """Print a clear summary to console."""
    s = output['summary']
    
    print("\n" + "=" * 60)
    print("HACKJUDGE AI MODEL SERVICE - EVALUATION SUMMARY")
    print("=" * 60)
    print(f"\nTimestamp: {output['timestamp']}")
    print(f"Model: {output['model_info']['model_type']} ({output['model_info']['version']})")
    print("\n--- Results ---")
    print(f"Total cases:           {s['total_cases']}")
    print(f"Passed schema checks:  {s['passed_schema_checks']}")
    print(f"Failed schema checks:  {s['failed_schema_checks']}")
    print(f"With expected scores:  {s['passed_with_expected_scores']}")
    print(f"Average overall score: {s['average_overall_score']}")
    
    if s['suspicious_cases']:
        print("\n--- Suspicious Cases ---")
        for sc in s['suspicious_cases']:
            print(f"  • {sc['name']}:")
            for reason in sc['reasons']:
                print(f"      - {reason}")
    
    if s['failed_cases']:
        print("\n--- Failed Cases ---")
        for fc in s['failed_cases']:
            print(f"  • {fc['name']}:")
            if fc['error']:
                print(f"      Error: {fc['error']}")
            if fc['schema_errors']:
                for err in fc['schema_errors']:
                    print(f"      Schema: {err}")
    
    print("\n--- Known Limitations ---")
    for lim in s['known_limitations']:
        print(f"  • {lim}")
    
    print("\n" + "=" * 60)
    print("NOTE: This is heuristic demo/eval testing, NOT scientific ML evaluation.")
    print("=" * 60 + "\n")


def main():
    """Main entry point."""
    # Paths relative to project root
    project_root = Path(__file__).parent.parent
    cases_path = project_root / 'evals' / 'eval_cases.jsonl'
    output_path = project_root / 'evals' / 'results' / 'latest.json'
    
    if not cases_path.exists():
        print(f"ERROR: Eval cases not found at {cases_path}")
        sys.exit(1)
    
    print(f"Running evals from {cases_path}...")
    
    output = run_all_evals(str(cases_path), str(output_path))
    print_summary(output)
    
    print(f"Detailed results saved to: {output_path}")
    
    # Exit with error if any schema checks failed
    if output['summary']['failed_schema_checks'] > 0:
        sys.exit(1)
    
    sys.exit(0)


if __name__ == '__main__':
    main()
