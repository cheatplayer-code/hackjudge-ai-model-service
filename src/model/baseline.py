"""Deterministic baseline scoring for hackathon project ideas.

This module implements heuristic scoring based on simple text analysis.
These are NOT scientific metrics - they are hackathon-readiness estimates.

Scoring approach:
- Keyword matching for technical depth
- Specificity scoring based on text length and structure
- Feasibility based on time limit vs implied complexity
- Impact based on problem domain keywords
- Demo clarity based on concrete deliverables mentioned
"""

import re
from typing import Dict, Any, List


# Keywords that suggest technical depth
TECHNICAL_KEYWORDS = [
    'api', 'database', 'machine learning', 'ml', 'ai', 'artificial intelligence',
    'blockchain', 'cloud', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
    'microservices', 'serverless', 'react', 'vue', 'angular', 'flutter',
    'mobile', 'ios', 'android', 'tensorflow', 'pytorch', 'neural',
    'algorithm', 'optimization', 'scalable', 'distributed', 'real-time',
    'websocket', 'graphql', 'rest', 'authentication', 'encryption',
    'computer vision', 'nlp', 'natural language', 'recommendation',
    'automation', 'pipeline', 'etl', 'data processing', 'analytics'
]

# Keywords suggesting user/problem focus
USER_PROBLEM_KEYWORDS = [
    'user', 'customer', 'patient', 'student', 'teacher', 'business',
    'problem', 'pain point', 'challenge', 'need', 'help', 'solve',
    'improve', 'reduce', 'increase', 'save', 'faster', 'easier',
    'accessible', 'affordable', 'efficient', 'productivity'
]

# Keywords suggesting demo-ability
DEMO_KEYWORDS = [
    'demo', 'prototype', 'mvp', 'dashboard', 'interface', 'ui', 'ux',
    'visualization', 'chart', 'graph', 'app', 'website', 'web app',
    'chatbot', 'voice', 'image', 'video', 'upload', 'download',
    'search', 'filter', 'sort', 'map', 'location', 'notification'
]

# Keywords suggesting impact
IMPACT_KEYWORDS = [
    'sustainability', 'environment', 'climate', 'health', 'education',
    'financial', 'inclusion', 'accessibility', 'community', 'social',
    'nonprofit', 'charity', 'volunteer', 'donate', 'awareness',
    'safety', 'security', 'emergency', 'disaster', 'crisis'
]

# Common risk patterns
RISK_PATTERNS = [
    (r'time\s*limit|deadline|urgent|hurry', 'Very tight timeline may limit scope'),
    (r'complex|complicated|difficult|hard', 'Technical complexity may be challenging'),
    (r'first\s*time|beginner|learning|new', 'Team may face learning curve'),
    (r'scal(e|ability)|million|billion|mass', 'Scaling concerns may arise'),
    (r'data|privacy|gdpr|hipaa|secure', 'Data privacy/security considerations needed'),
    (r'hardware|device|iot|sensor', 'Hardware dependencies add complexity'),
    (r'integration|third.?party|external\s*api', 'External API dependencies are risky'),
    (r'real.?time|live|streaming', 'Real-time requirements increase complexity'),
    (r'mobile|ios|android|app\s*store', 'App store approval may delay demo'),
    (r'payment|money|transaction|billing', 'Payment processing adds regulatory complexity')
]


def count_keyword_matches(text: str, keywords: List[str]) -> int:
    """Count how many keywords from the list appear in the text."""
    text_lower = text.lower()
    count = 0
    for keyword in keywords:
        if keyword in text_lower:
            count += 1
    return count


def calculate_specificity_score(text: str) -> int:
    """Calculate how specific the idea is based on text characteristics.
    
    Heuristics:
    - Longer, more detailed descriptions score higher
    - Presence of numbers/specifics scores higher
    - Multiple sentences indicate more thought
    """
    score = 0
    
    # Base score from length (max 30 points)
    word_count = len(text.split())
    if word_count >= 50:
        score += 30
    elif word_count >= 30:
        score += 20
    elif word_count >= 15:
        score += 10
    else:
        score += max(0, word_count)
    
    # Bonus for numbers (specific metrics, counts, etc.) - max 20 points
    numbers_found = len(re.findall(r'\d+', text))
    score += min(numbers_found * 5, 20)
    
    # Bonus for sentence structure - max 20 points
    sentences = len(re.findall(r'[.!?]+', text))
    if sentences >= 3:
        score += 20
    elif sentences >= 2:
        score += 10
    elif sentences >= 1:
        score += 5
    
    # Bonus for concrete nouns - max 30 points
    concrete_indicators = ['will', 'can', 'should', 'must', 'features', 'includes', 
                          'allows', 'enables', 'provides', 'offers']
    concrete_count = sum(1 for word in concrete_indicators if word in text.lower())
    score += min(concrete_count * 6, 30)
    
    return min(score, 100)


def calculate_technical_depth_score(project_idea: str, team_skills: str) -> int:
    """Calculate technical depth based on mentioned technologies and skills match."""
    combined_text = f"{project_idea} {team_skills}".lower()
    
    # Count technical keywords - max 60 points
    tech_count = count_keyword_matches(combined_text, TECHNICAL_KEYWORDS)
    tech_score = min(tech_count * 6, 60)
    
    # Skills alignment bonus - max 40 points
    skills_mentioned = len(team_skills.split())
    if skills_mentioned >= 5:
        tech_score += 40
    elif skills_mentioned >= 3:
        tech_score += 25
    elif skills_mentioned >= 1:
        tech_score += 10
    
    return min(tech_score, 100)


def calculate_demo_clarity_score(project_idea: str, time_limit_hours: int) -> int:
    """Calculate how demo-able the project is within the time limit."""
    score = 0
    
    # Demo keywords present - max 40 points
    demo_count = count_keyword_matches(project_idea, DEMO_KEYWORDS)
    score += min(demo_count * 8, 40)
    
    # Time feasibility - max 60 points
    # More time = easier to demo, but very long times suggest over-scoping
    if time_limit_hours >= 48:
        score += 50
    elif time_limit_hours >= 24:
        score += 40
    elif time_limit_hours >= 12:
        score += 25
    elif time_limit_hours >= 6:
        score += 10
    else:
        score += 5
    
    # Bonus for MVP mention
    if 'mvp' in project_idea.lower() or 'minimum viable' in project_idea.lower():
        score += 20
    
    return min(score, 100)


def calculate_feasibility_score(project_idea: str, team_skills: str, time_limit_hours: int) -> int:
    """Calculate feasibility based on time, skills, and complexity indicators."""
    score = 50  # Start at middle
    
    # Time bonus/penalty - adjust by up to 25 points
    if time_limit_hours >= 72:
        score += 25
    elif time_limit_hours >= 48:
        score += 15
    elif time_limit_hours >= 24:
        score += 5
    elif time_limit_hours < 12:
        score -= 20
    elif time_limit_hours < 24:
        score -= 10
    
    # Skills bonus - up to 25 points
    skills_word_count = len(team_skills.split())
    if skills_word_count >= 8:
        score += 25
    elif skills_word_count >= 5:
        score += 15
    elif skills_word_count >= 3:
        score += 10
    
    # Complexity penalty - up to -25 points
    complexity_keywords = ['complex', 'advanced', 'sophisticated', 'cutting-edge', 
                          'revolutionary', 'first-ever', 'unprecedented']
    complexity_count = sum(1 for kw in complexity_keywords if kw in project_idea.lower())
    score -= min(complexity_count * 5, 25)
    
    return max(0, min(score, 100))


def calculate_impact_score(project_idea: str, hackathon_theme: str, judging_criteria: str) -> int:
    """Calculate potential impact based on domain and alignment with theme/criteria."""
    score = 0
    
    # Impact keywords in idea - max 40 points
    impact_count = count_keyword_matches(project_idea, IMPACT_KEYWORDS)
    score += min(impact_count * 8, 40)
    
    # Theme alignment - max 30 points
    theme_words = set(hackathon_theme.lower().split())
    idea_words = set(project_idea.lower().split())
    overlap = len(theme_words & idea_words)
    score += min(overlap * 6, 30)
    
    # Criteria alignment - max 30 points
    criteria_words = set(judging_criteria.lower().split())
    criteria_overlap = len(criteria_words & idea_words)
    score += min(criteria_overlap * 6, 30)
    
    return min(score, 100)


def identify_risks(project_idea: str, time_limit_hours: int) -> List[str]:
    """Identify potential risks based on text patterns."""
    risks = []
    text_lower = project_idea.lower()
    
    # Check pattern-based risks
    for pattern, risk_msg in RISK_PATTERNS:
        if re.search(pattern, text_lower):
            risks.append(risk_msg)
    
    # Time-based risk
    if time_limit_hours < 24:
        risks.append(f"Very short timeframe ({time_limit_hours}h) limits what can be built")
    elif time_limit_hours > 168:
        risks.append("Long timeline may lead to scope creep")
    
    # Vague idea risk
    if len(project_idea.split()) < 20:
        risks.append("Idea description is vague - needs more specificity")
    
    # Limit to top 5 risks
    return risks[:5] if risks else ["No major risks identified"]


def generate_feedback(result: Dict[str, Any]) -> str:
    """Generate honest feedback based on scores."""
    overall = result['overall_score']
    
    feedback_parts = []
    
    if overall >= 80:
        feedback_parts.append("Strong idea with good potential.")
    elif overall >= 60:
        feedback_parts.append("Solid concept but needs refinement.")
    elif overall >= 40:
        feedback_parts.append("Idea has merit but requires significant work.")
    else:
        feedback_parts.append("Idea needs substantial rethinking or pivoting.")
    
    # Specific feedback based on low scores
    if result['feasibility'] < 50:
        feedback_parts.append("Consider reducing scope to fit the time limit.")
    
    if result['technical_depth'] < 40:
        feedback_parts.append("Add more technical substance to stand out.")
    
    if result['demo_clarity'] < 50:
        feedback_parts.append("Define a clearer demo or prototype goal.")
    
    if result['impact'] < 40:
        feedback_parts.append("Articulate the problem and beneficiaries more clearly.")
    
    return " ".join(feedback_parts)


def generate_mvp_plan(project_idea: str, time_limit_hours: int) -> List[str]:
    """Generate a simple MVP plan based on the idea."""
    plan = []
    
    # Generic MVP steps adapted to time
    if time_limit_hours <= 12:
        plan = [
            "Define absolute minimum feature set",
            "Create basic UI/mockup",
            "Implement core functionality only",
            "Prepare demo script"
        ]
    elif time_limit_hours <= 24:
        plan = [
            "Set up project structure and dependencies",
            "Build core feature (one thing that works)",
            "Create simple frontend/interface",
            "Test the main user flow",
            "Prepare demo and pitch"
        ]
    elif time_limit_hours <= 48:
        plan = [
            "Day 1: Plan architecture, set up repo, define MVP scope",
            "Day 1: Implement backend/core logic",
            "Day 2: Build frontend/interface",
            "Day 2: Integrate components, test end-to-end",
            "Day 2: Polish UI, prepare demo and documentation"
        ]
    else:
        plan = [
            "Phase 1: Requirements gathering and architecture design",
            "Phase 2: Core backend development",
            "Phase 3: Frontend/interface development",
            "Phase 4: Integration and testing",
            "Phase 5: Polish, documentation, and demo preparation"
        ]
    
    return plan


def generate_first_steps(project_idea: str) -> List[str]:
    """Generate prioritized first steps."""
    # Generic first steps that apply to most projects
    steps = [
        "Validate the core problem with potential users",
        "Research existing solutions and competitors",
        "Define the smallest viable version",
        "Sketch the user flow or architecture",
        "Set up development environment"
    ]
    return steps


def generate_judge_questions(project_idea: str, judging_criteria: str) -> List[str]:
    """Generate likely questions judges might ask."""
    questions = [
        "What problem are you solving and for whom?",
        "How is this different from existing solutions?",
        "What would you build next with more time?",
        "How did you validate this is a real problem?",
        "What was the biggest technical challenge?"
    ]
    
    # Add criteria-specific question if criteria mentions something specific
    criteria_lower = judging_criteria.lower()
    if 'innovation' in criteria_lower or 'creativity' in criteria_lower:
        questions.append("What makes your approach innovative?")
    if 'impact' in criteria_lower or 'social' in criteria_lower:
        questions.append("How do you measure the impact of your solution?")
    if 'technical' in criteria_lower:
        questions.append("Can you explain your technical architecture?")
    
    return questions[:5]


def analyze_project(
    hackathon_theme: str,
    judging_criteria: str,
    project_idea: str,
    team_skills: str,
    time_limit_hours: int
) -> Dict[str, Any]:
    """Main analysis function that computes all scores and generates feedback.
    
    This is a deterministic baseline implementation using heuristics.
    Scores are integers from 0-100 representing hackathon-readiness estimates.
    """
    # Calculate individual scores
    idea_strength = calculate_specificity_score(project_idea)
    technical_depth = calculate_technical_depth_score(project_idea, team_skills)
    demo_clarity = calculate_demo_clarity_score(project_idea, time_limit_hours)
    feasibility = calculate_feasibility_score(project_idea, team_skills, time_limit_hours)
    impact = calculate_impact_score(project_idea, hackathon_theme, judging_criteria)
    
    # Calculate overall score as weighted average
    overall_score = int(
        idea_strength * 0.2 +
        technical_depth * 0.2 +
        demo_clarity * 0.15 +
        feasibility * 0.25 +
        impact * 0.2
    )
    
    result = {
        'overall_score': overall_score,
        'idea_strength': idea_strength,
        'technical_depth': technical_depth,
        'demo_clarity': demo_clarity,
        'feasibility': feasibility,
        'impact': impact
    }
    
    # Generate qualitative outputs
    result['brutal_feedback'] = generate_feedback(result)
    result['risks'] = identify_risks(project_idea, time_limit_hours)
    result['mvp_plan'] = generate_mvp_plan(project_idea, time_limit_hours)
    result['what_to_build_first'] = generate_first_steps(project_idea)
    result['judge_questions'] = generate_judge_questions(project_idea, judging_criteria)
    result['limitations'] = [
        "Baseline heuristic scoring, not AI-powered analysis",
        "Scores are estimates, not validated metrics",
        "Does not account for team dynamics or execution ability",
        "May miss domain-specific nuances"
    ]
    
    return result
