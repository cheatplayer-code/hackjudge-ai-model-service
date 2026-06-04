# AGENTS.md

## 1. Project Overview

This repository is a hackathon AI model-service project.

Project name:
`hackjudge-ai-model-service`

Goal:
Build a backend/model API that analyzes hackathon project ideas and returns structured scoring, feedback, risks, MVP plan, judge questions, and improvement suggestions.

This project is for practicing disciplined AI-assisted development for hackathons.

The user is responsible only for:

* AI/model logic;
* backend API;
* evaluation;
* tests;
* structured output;
* documentation for model/API usage.

The user is NOT responsible for:

* frontend UI;
* landing page;
* animations;
* authentication;
* database-heavy features;
* production-scale deployment.

---

## 2. Core Product Idea

The service receives:

```json
{
  "hackathon_theme": "string",
  "judging_criteria": "string",
  "project_idea": "string",
  "team_skills": "string",
  "time_limit_hours": 24
}
```

The service returns:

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

The output must always be structured JSON, not free-form text.

---

## 3. Development Priorities

Prioritize in this order:

1. Working API demo.
2. Stable JSON schema.
3. Simple baseline first.
4. Clear model logic.
5. Honest evaluation.
6. Input validation.
7. Fallback behavior.
8. Tests or manual verification.
9. Clear README and API contract.
10. Small, safe improvements.

Do NOT prioritize:

* complex frontend;
* complex database;
* perfect production architecture;
* unnecessary abstractions;
* large models;
* multi-agent systems;
* fake advanced AI;
* overengineering.

---

## 4. Tech Stack

Use:

* Python;
* FastAPI;
* Pydantic;
* pytest;
* standard library where possible.

Optional later:

* OpenAI / Qwen / Gemini API for LLM critique;
* scikit-learn only if needed for baseline scoring;
* python-dotenv for environment variables.

Do not add heavy dependencies unless there is a strong reason.

---

## 5. Expected Repository Structure

Use this structure:

```text
hackjudge-ai-model-service/
│
├── README.md
├── AGENTS.md
├── QWEN.md
├── MODEL_SPEC.md
├── API_CONTRACT.md
├── requirements.txt
├── .env.example
│
├── src/
│   ├── main.py
│   │
│   ├── api/
│   │   ├── routes.py
│   │   └── schemas.py
│   │
│   ├── model/
│   │   ├── baseline.py
│   │   └── predict.py
│   │
│   ├── llm/
│   │   ├── prompts.py
│   │   ├── client.py
│   │   └── parser.py
│   │
│   └── utils/
│       └── errors.py
│
├── tests/
│   ├── test_api.py
│   └── test_output_schema.py
│
├── evals/
│   ├── eval_cases.jsonl
│   ├── run_evals.py
│   └── results/
│
└── demo/
    └── demo_cases.json
```

If some folders are not needed yet, do not create complex empty structures. Keep the repo minimal.

---

## 6. API Requirements

Required endpoints:

```text
GET /health
POST /analyze-idea
GET /model-info
```

### GET /health

Must return:

```json
{
  "status": "ok",
  "service": "hackjudge-ai-model-service"
}
```

### POST /analyze-idea

Must:

* validate request fields;
* reject empty project idea;
* use baseline logic first;
* return stable JSON schema;
* include scores;
* include risks;
* include MVP plan;
* include judge questions;
* include limitations.

### GET /model-info

Must return:

```json
{
  "model_name": "hackjudge-ai-model-service",
  "model_type": "baseline-rubric-v1",
  "version": "hackathon-v1",
  "status": "prototype",
  "limitations": []
}
```

---

## 7. API Contract Rules

Do not change the public API response schema unless explicitly asked.

If the API schema must change:

1. explain why;
2. update `API_CONTRACT.md`;
3. update tests;
4. mention the change clearly in the final response.

Frontend or external clients should always be able to rely on the documented JSON format.

---

## 8. Model Logic Rules

Start with a deterministic baseline.

Baseline can use:

* keyword/rubric scoring;
* time feasibility scoring;
* judging criteria matching;
* technical depth heuristic;
* demo clarity heuristic;
* impact heuristic.

Do not call external LLM APIs in the first setup task.

Later, if LLM is added:

* keep prompt in `src/llm/prompts.py`;
* keep API client in `src/llm/client.py`;
* keep parsing in `src/llm/parser.py`;
* never return raw unstructured LLM text;
* validate LLM output;
* provide fallback to baseline if LLM fails.

---

## 9. Scoring Rules

Scores should be integers from 0 to 100.

Expected score fields:

* `overall_score`;
* `idea_strength`;
* `technical_depth`;
* `demo_clarity`;
* `feasibility`;
* `impact`.

Do not pretend these are scientifically validated metrics.

For now, label them as:

```text
heuristic hackathon-readiness scores
```

The score explanation must be honest.

Do not invent claims like:

* “95% accuracy”;
* “validated on 10,000 projects”;
* “production-ready”;
* “used by real hackathon judges”.

---

## 10. Evaluation Rules

Add lightweight evals only after baseline API works.

Evaluation should check:

* output schema validity;
* invalid input handling;
* score ranges;
* presence of required fields;
* latency if easy;
* reasonable output for demo cases.

Use 10–20 eval cases, not huge datasets.

If eval cases are manually created, clearly label them as demo/eval cases, not real-world benchmark data.

---

## 11. Testing Rules

Use pytest.

Minimum tests:

* `GET /health` returns 200;
* `POST /analyze-idea` returns 200 for valid input;
* invalid input returns a clear error;
* response includes all required fields;
* score values are between 0 and 100.

Do not skip tests silently.

If tests cannot be run, explain why and provide manual verification steps.

---

## 12. Error Handling Rules

The API must not crash on:

* empty strings;
* missing fields;
* very short project ideas;
* very long project ideas;
* unclear judging criteria;
* missing team skills.

Return clear errors for invalid input.

For weak but valid input, return low confidence or limitations instead of crashing.

---

## 13. Security Rules

Never hardcode API keys.

Never commit `.env`.

Use `.env.example` for required environment variables.

Do not expose secrets in logs, README, examples, or tests.

Do not add paid API dependencies without asking.

---

## 14. Documentation Rules

Keep documentation practical.

Required docs:

* `README.md`: how to install, run, test;
* `MODEL_SPEC.md`: what the model does;
* `API_CONTRACT.md`: endpoint request/response formats;
* `AGENTS.md`: agent instructions.

Documentation must not exaggerate results.

Do not claim production readiness unless the project is actually production-ready.

---

## 15. Coding Style

Use:

* clear function names;
* small functions;
* type hints where useful;
* Pydantic schemas for API models;
* readable logic over clever logic.

Avoid:

* giant files;
* hidden magic;
* unnecessary classes;
* premature abstractions;
* global mutable state;
* mixing API logic and model logic.

Keep:

* API schemas in `src/api/schemas.py`;
* routes in `src/api/routes.py`;
* baseline/model logic in `src/model/`;
* LLM prompts/client/parser in `src/llm/`.

---

## 16. Commands

Install dependencies:

```bash
pip install -r requirements.txt
```

Run API:

```bash
uvicorn src.main:app --reload
```

Open API docs:

```text
http://127.0.0.1:8000/docs
```

Run tests:

```bash
pytest
```

Run evals later:

```bash
python evals/run_evals.py
```

---

## 17. Definition of Done

A task is done only when:

* code runs;
* endpoint works;
* output follows schema;
* invalid input is handled;
* no secrets are hardcoded;
* tests or manual checks are provided;
* docs are updated if needed;
* remaining risks are listed.

For model changes, also include:

* what logic changed;
* how scores are calculated;
* what limitations remain;
* whether eval results changed.

---

## 18. Before Coding

Before implementing any task, always:

1. inspect relevant files;
2. summarize current repo structure;
3. identify the smallest safe change;
4. list files to create or modify;
5. explain the implementation plan.

Do not start coding without a plan.

---

## 19. After Coding

After implementing any task, always report:

1. files changed;
2. what changed;
3. how to run;
4. how to test;
5. whether API contract changed;
6. remaining risks.

---

## 20. Strict Do-Not Rules

Do not:

* rewrite the whole project;
* build frontend;
* add authentication;
* add database;
* add Docker unless explicitly asked;
* call external LLM APIs in the baseline setup;
* fake metrics;
* invent datasets;
* invent citations;
* change API schema silently;
* remove tests;
* ignore failing tests;
* commit secrets;
* overengineer.

---

## 21. If You Are Unsure

If uncertain:

* state the uncertainty;
* ask for clarification;
* propose a minimal safe option;
* do not invent facts;
* do not make hidden assumptions.

Prefer a working simple solution over a complex broken one.

---

## 22. Hackathon Mindset

This is a hackathon prototype.

The goal is not perfect engineering.

The goal is:

```text
working API + stable JSON + baseline model + honest eval + demo-ready behavior
```

Every change should help the demo or judging.

If a change does not help the demo, API reliability, model clarity, or evaluation, do not do it yet.
