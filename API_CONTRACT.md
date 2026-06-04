# API Contract

## HackJudge AI Model Service - API Contract v1

This document defines the stable API contract for the hackjudge-ai-model-service.

**Version**: `hackathon-v1`  
**Status**: Stable (for baseline implementation)

---

## Endpoints

### 1. GET /health

Health check endpoint.

**Request**: None

**Response** (200 OK):
```json
{
  "status": "ok",
  "service": "hackjudge-ai-model-service"
}
```

---

### 2. POST /analyze-idea

Analyze a hackathon project idea and return structured scoring.

**Request Body**:
```json
{
  "hackathon_theme": "string (required, min 1 char)",
  "judging_criteria": "string (required, min 1 char)",
  "project_idea": "string (required, min 1 char)",
  "team_skills": "string (required, min 1 char)",
  "time_limit_hours": "integer (optional, default 24, range 1-720)"
}
```

**Validation Rules**:
- `hackathon_theme`: Cannot be empty or whitespace-only
- `judging_criteria`: Cannot be empty or whitespace-only
- `project_idea`: Cannot be empty or whitespace-only
- `team_skills`: Cannot be empty or whitespace-only
- `time_limit_hours`: Must be between 1 and 720

**Success Response** (200 OK):
```json
{
  "success": true,
  "result": {
    "overall_score": 0,
    "idea_strength": 0,
    "technical_depth": 0,
    "demo_clarity": 0,
    "feasibility": 0,
    "impact": 0,
    "brutal_feedback": "string",
    "risks": ["string"],
    "mvp_plan": ["string"],
    "what_to_build_first": ["string"],
    "judge_questions": ["string"],
    "limitations": ["string"]
  },
  "model_info": {
    "model_type": "baseline-rubric-v1",
    "version": "hackathon-v1"
  }
}
```

**Error Responses**:

422 Unprocessable Entity (Validation Error):
```json
{
  "detail": [
    {
      "loc": ["body", "project_idea"],
      "msg": "Field cannot be empty or whitespace-only",
      "type": "value_error"
    }
  ]
}
```

500 Internal Server Error:
```json
{
  "detail": "Analysis failed: <error message>"
}
```

---

### 3. GET /model-info

Return information about the model/service.

**Request**: None

**Response** (200 OK):
```json
{
  "model_name": "hackjudge-ai-model-service",
  "model_type": "baseline-rubric-v1",
  "version": "hackathon-v1",
  "status": "prototype",
  "limitations": [
    "Uses heuristic scoring, not machine learning",
    "Scores are estimates, not validated metrics",
    "Does not account for team dynamics",
    "May miss domain-specific nuances",
    "No LLM integration yet"
  ]
}
```

---

## Response Schema Details

### Score Fields

All score fields are **integers from 0 to 100**:

| Field | Description |
|-------|-------------|
| `overall_score` | Weighted average of all scores |
| `idea_strength` | How specific and well-defined the idea is |
| `technical_depth` | Technical sophistication level |
| `demo_clarity` | How clear/demo-able the project is |
| `feasibility` | Realistic given time and skills |
| `impact` | Potential positive impact |

**Note**: These are heuristic hackathon-readiness estimates, NOT scientific metrics.

### Array Fields

All array fields contain lists of strings:

| Field | Description |
|-------|-------------|
| `risks` | Identified risks and concerns |
| `mvp_plan` | Step-by-step MVP development plan |
| `what_to_build_first` | Prioritized first steps |
| `judge_questions` | Likely judge questions |
| `limitations` | Limitations of this analysis |

---

## API Stability Guarantee

The following are **stable** and will not change without explicit notice:

- Endpoint paths (`/health`, `/analyze-idea`, `/model-info`)
- Request/response JSON structure
- Required vs optional fields
- Score ranges (0-100 integers)
- `model_type` and `version` values

The following **may change** with improvements:

- Scoring algorithm internals
- Feedback text generation
- Risk identification patterns
- MVP plan content
- Judge questions content

---

## Usage Examples

### cURL Example

```bash
curl -X POST http://localhost:8000/analyze-idea \
  -H "Content-Type: application/json" \
  -d '{
    "hackathon_theme": "Sustainability",
    "judging_criteria": "Innovation, Impact, Technical Excellence",
    "project_idea": "A mobile app that tracks carbon footprint by scanning barcodes",
    "team_skills": "Python, React Native, Machine Learning",
    "time_limit_hours": 24
  }'
```

### Python Example

```python
import requests

response = requests.post(
    "http://localhost:8000/analyze-idea",
    json={
        "hackathon_theme": "Sustainability",
        "judging_criteria": "Innovation, Impact, Technical Excellence",
        "project_idea": "A mobile app that tracks carbon footprint by scanning barcodes",
        "team_skills": "Python, React Native, Machine Learning",
        "time_limit_hours": 24
    }
)

result = response.json()
print(f"Overall Score: {result['result']['overall_score']}")
print(f"Feedback: {result['result']['brutal_feedback']}")
```

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| hackathon-v1 | Initial | Baseline implementation with deterministic scoring |

---

## Notes for Frontend Developers

1. Always check `success` field before using `result`
2. Scores are integers 0-100 - suitable for progress bars
3. All array fields may be empty but will always be arrays
4. `limitations` in result explains analysis limitations
5. `model_info` helps identify which model version generated results
6. Use `/health` for service availability checks
7. Use `/model-info` to display model capabilities/limitations
