# HackJudge AI Model Service

A backend/model API service for analyzing hackathon project ideas using deterministic baseline scoring.

## Overview

This service receives hackathon project ideas and returns structured JSON with:
- Heuristic scores (0-100) for idea strength, technical depth, demo clarity, feasibility, and impact
- Brutal honest feedback
- Identified risks
- MVP development plan
- Prioritized first steps
- Likely judge questions
- Analysis limitations

**Important**: This is a **hackathon prototype**, not a production AI service. Scores are heuristic estimates based on text analysis, not scientific metrics or ML predictions.

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the API

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

### 3. Open API Docs

Visit `http://127.0.0.1:8000/docs` for interactive API documentation.

### 4. Run Tests

```bash
pytest
```

---

## Endpoints

### GET /health

Health check endpoint.

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "ok",
  "service": "hackjudge-ai-model-service"
}
```

### POST /analyze-idea

Analyze a hackathon project idea.

```bash
curl -X POST http://localhost:8000/analyze-idea \
  -H "Content-Type: application/json" \
  -d '{
    "hackathon_theme": "Sustainability",
    "judging_criteria": "Innovation, Impact, Technical Excellence",
    "project_idea": "A mobile app that helps users track their carbon footprint by scanning product barcodes",
    "team_skills": "Python, React Native, Machine Learning",
    "time_limit_hours": 24
  }'
```

### GET /model-info

Get information about the model.

```bash
curl http://localhost:8000/model-info
```

---

## Request Schema

```json
{
  "hackathon_theme": "string (required)",
  "judging_criteria": "string (required)",
  "project_idea": "string (required)",
  "team_skills": "string (required)",
  "time_limit_hours": "integer (optional, default 24)"
}
```

**Validation**:
- All string fields must be non-empty
- `time_limit_hours` must be between 1 and 720

---

## Response Schema

```json
{
  "success": true,
  "result": {
    "overall_score": 75,
    "idea_strength": 80,
    "technical_depth": 70,
    "demo_clarity": 65,
    "feasibility": 85,
    "impact": 75,
    "brutal_feedback": "Solid concept but needs refinement.",
    "risks": ["External API dependencies are risky"],
    "mvp_plan": ["Set up project structure...", ...],
    "what_to_build_first": ["Validate the core problem...", ...],
    "judge_questions": ["What problem are you solving?", ...],
    "limitations": ["Baseline heuristic scoring...", ...]
  },
  "model_info": {
    "model_type": "baseline-rubric-v1",
    "version": "hackathon-v1"
  }
}
```

---

## Scoring Methodology

Scores are **heuristic hackathon-readiness estimates** (0-100 integers):

| Score | Based On |
|-------|----------|
| `idea_strength` | Text specificity, word count, numbers mentioned |
| `technical_depth` | Technical keywords, team skills breadth |
| `demo_clarity` | Demo-related keywords, time feasibility |
| `feasibility` | Time limit, skills, complexity indicators |
| `impact` | Impact keywords, theme/criteria alignment |
| `overall_score` | Weighted average of above |

See [MODEL_SPEC.md](MODEL_SPEC.md) for detailed scoring logic.

---

## Project Structure

```
hackjudge-ai-model-service/
├── README.md
├── AGENTS.md
├── QWEN.md
├── MODEL_SPEC.md
├── API_CONTRACT.md
├── requirements.txt
├── .env.example
├── src/
│   ├── main.py              # FastAPI app entry point
│   ├── api/
│   │   ├── routes.py        # API endpoints
│   │   └── schemas.py       # Pydantic models
│   └── model/
│       └── baseline.py      # Deterministic scoring logic
├── tests/
│   ├── test_api.py          # API endpoint tests
│   └── test_output_schema.py # Schema validation tests
├── evals/
│   ├── eval_cases.jsonl     # 15 evaluation test cases
│   ├── run_evals.py         # Evaluation pipeline script
│   └── results/             # Evaluation output directory
│       └── latest.json      # Latest eval results
└── demo/
    └── demo_cases.json      # Example test cases
```

---

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_api.py

# Run with coverage (if pytest-cov installed)
pytest --cov=src
```

### Running Evaluations

```bash
# Run the lightweight evaluation pipeline
python evals/run_evals.py

# View latest results
cat evals/results/latest.json
```

Evaluations check:
- Output schema validity
- Score ranges (0-100 integers)
- Required field presence
- Expected score ranges for demo cases
- Suspicious outputs (flagged for review)

**Note**: Eval score expectations are rough estimates, not scientific benchmarks.

### Adding New Test Cases

Edit `demo/demo_cases.json` with new test scenarios.

### Environment Variables

Copy `.env.example` to `.env` if you need to customize:

```bash
cp .env.example .env
```

Available variables:
- `LOG_LEVEL`: Logging level (default: INFO)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)

---

## Documentation

- [AGENTS.md](AGENTS.md) - Development guidelines and agent instructions
- [MODEL_SPEC.md](MODEL_SPEC.md) - Detailed model specification and scoring logic
- [API_CONTRACT.md](API_CONTRACT.md) - Stable API contract documentation

---

## Limitations

This is a **baseline prototype** with the following limitations:

1. **Not ML/AI**: Uses rule-based heuristics, not machine learning
2. **No semantic understanding**: Keyword-based analysis only
3. **No context awareness**: Cannot understand domain specifics
4. **Hackathon-focused**: Optimized for hackathon context, not startups
5. **No validation**: Cannot verify if problems are real or solutions viable

Scores should be used as **guidance for improvement**, not absolute truth.

---

## Tech Stack

- **Python** 3.x
- **FastAPI** - Web framework
- **Pydantic** - Data validation
- **pytest** - Testing
- **uvicorn** - ASGI server

---

## License

MIT

---

## Contributing

This is a hackathon prototype. Focus on:
1. Working API demo
2. Stable JSON schema
3. Clear model logic
4. Honest evaluation
5. Good tests

Do NOT add frontend, authentication, database, or unnecessary complexity.
