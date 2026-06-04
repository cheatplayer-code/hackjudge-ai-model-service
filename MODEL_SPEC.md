# MODEL_SPEC.md

## Model Specification

### Overview

This service implements a **deterministic baseline scoring system** for hackathon project ideas. It uses heuristic text analysis to generate hackathon-readiness scores and structured feedback.

**Important**: These are NOT scientific metrics or AI-powered predictions. They are simple heuristic estimates designed to provide quick, consistent feedback for hackathon participants.

---

### Model Type

- **Type**: `baseline-rubric-v1`
- **Version**: `hackathon-v1`
- **Status**: Prototype
- **LLM Integration**: None (purely deterministic)

---

### Scoring Methodology

The model generates 6 scores (0-100 integers) using the following heuristics:

#### 1. Idea Strength (0-100)
Based on specificity of the project description:
- Word count (longer = more thought out, max 30 pts)
- Numbers/metrics mentioned (specificity bonus, max 20 pts)
- Sentence structure (multiple sentences = clearer thinking, max 20 pts)
- Concrete action words like "will", "can", "features" (max 30 pts)

#### 2. Technical Depth (0-100)
Based on technical keywords and team skills:
- Technical keyword matches (API, ML, blockchain, etc.) (max 60 pts)
- Team skills breadth (more skills listed = better prepared) (max 40 pts)

#### 3. Demo Clarity (0-100)
Based on demo-ability within time limit:
- Demo-related keywords (prototype, MVP, dashboard, UI) (max 40 pts)
- Time feasibility (more time = easier to demo) (max 60 pts)
- MVP mention bonus (+20 pts)

#### 4. Feasibility (0-100)
Based on realistic scope assessment:
- Base score: 50
- Time adjustment: +25 to -20 based on hours available
- Skills adjustment: +10 to +25 based on team size/skills
- Complexity penalty: -5 to -25 for buzzwords like "revolutionary"

#### 5. Impact (0-100)
Based on problem domain and alignment:
- Impact keywords (sustainability, health, education, etc.) (max 40 pts)
- Theme alignment (word overlap with hackathon theme) (max 30 pts)
- Criteria alignment (word overlap with judging criteria) (max 30 pts)

#### 6. Overall Score (0-100)
Weighted average of individual scores:
- Idea Strength: 20%
- Technical Depth: 20%
- Demo Clarity: 15%
- Feasibility: 25%
- Impact: 20%

---

### Qualitative Outputs

In addition to scores, the model generates:

#### Brutal Feedback
Honest assessment based on overall score:
- 80+: "Strong idea with good potential"
- 60-79: "Solid concept but needs refinement"
- 40-59: "Idea has merit but requires significant work"
- <40: "Idea needs substantial rethinking or pivoting"

Plus specific advice for low-scoring areas.

#### Risks
Identified from text patterns:
- Timeline concerns
- Technical complexity flags
- Learning curve indicators
- Scaling concerns
- Data/privacy considerations
- Hardware dependencies
- External API dependencies
- Real-time requirements
- App store delays
- Payment processing complexity

#### MVP Plan
Time-based development phases:
- ≤12 hours: Minimal feature set focus
- ≤24 hours: Core feature + simple interface
- ≤48 hours: Full 2-day sprint plan
- >48 hours: Extended phased approach

#### First Steps
Generic prioritized actions:
1. Validate problem with users
2. Research existing solutions
3. Define smallest viable version
4. Sketch user flow/architecture
5. Set up development environment

#### Judge Questions
Standard questions judges typically ask:
- Problem/user validation
- Differentiation from existing solutions
- Future development plans
- Validation methods
- Technical challenges

Plus criteria-specific questions if relevant keywords detected.

#### Limitations
Always includes disclaimer:
- Baseline heuristic scoring, not AI
- Scores are estimates, not validated
- Does not account for team dynamics
- May miss domain-specific nuances

---

### Known Limitations

1. **Not Machine Learning**: Pure rule-based heuristics
2. **No Context Understanding**: Cannot truly understand domain specifics
3. **Keyword-Based**: Susceptible to keyword stuffing
4. **No Team Assessment**: Cannot evaluate actual team capability
5. **No Market Validation**: Cannot verify if problem is real
6. **Simple Text Analysis**: No semantic understanding
7. **Hackathon-Focused**: Optimized for hackathon context, not startups

---

### Future Enhancements (Not Implemented)

- LLM integration for deeper analysis
- Historical data learning
- Domain-specific rubrics
- Team skill verification
- Competitor analysis
- Market size estimation

---

### Usage Notes

- Scores should be used as **guidance**, not absolute truth
- Low scores indicate areas needing more detail/thought
- High scores don't guarantee hackathon success
- Best used iteratively to refine ideas
- Always read the qualitative feedback, not just scores
