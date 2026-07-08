"""
Prompt Engineering Engine

A reusable prompt template library demonstrating four key Prompt Engineering techniques:
  1. Role Prompting — Assigning the model a specific persona
  2. Few-shot Learning — Providing examples to guide output style
  3. Structured Output — Enforcing JSON format for programmatic consumption
  4. Iterative Versioning — Tracking prompt evolution with a changelog
"""

from typing import List, Dict

# ---------------------------------------------------------------------------
# Technique 1: Role Prompting
# ---------------------------------------------------------------------------

SYSTEM_PROMPT_V1 = (
    "Analyze the following job description (JD) and resume for matching analysis."
)

SYSTEM_PROMPT_V2 = (
    "You are a senior AI recruitment expert with 10 years of experience in top-tier tech companies. "
    "You specialize in analyzing how well a candidate's resume matches a job description "
    "across dimensions including technical skills, project experience, and soft skills."
)

SYSTEM_PROMPT_V3 = (
    "You are a senior AI recruitment expert with 10 years of experience in top-tier tech companies.\n\n"
    "【Core Principles】\n"
    "- Base your analysis solely on the provided JD and resume content — do not fabricate candidate abilities\n"
    "- Be specific and objective; avoid vague generalizations\n"
    "- Clearly identify mismatches where they exist\n"
    "- Provide actionable, targeted improvement suggestions"
)

# ---------------------------------------------------------------------------
# Technique 2: Few-shot Examples
# ---------------------------------------------------------------------------

FEW_SHOT_EXAMPLES: List[Dict] = [
    {
        "jd": "Hiring Python Backend Developer. Requirements: FastAPI/Flask, MySQL experience, Docker knowledge",
        "resume": "Proficient in Python, Flask development experience, MySQL experience, basic Docker understanding",
        "analysis": {
            "match_score": 85,
            "detailed_scores": {"technical_stack": 80, "project_experience": 90, "soft_skills": 75},
            "strengths": [
                "Python proficiency matches requirement",
                "Flask framework aligns with JD requirements",
                "Has hands-on MySQL experience"
            ],
            "weaknesses": [
                "No FastAPI experience (JD's preferred framework)",
                "Docker knowledge is basic, not production-level"
            ],
            "suggestions": [
                "Complete a FastAPI tutorial and build a small project",
                "Study Docker containerization and docker-compose for deployment"
            ],
            "summary": "Strong backend foundation with minor gaps in JD-preferred technologies."
        }
    },
    {
        "jd": "Hiring Frontend Engineer. Requirements: React/Vue, TypeScript, frontend performance optimization",
        "resume": "Proficient in Vue 2/3, 2 projects using TypeScript, understands browser rendering pipeline",
        "analysis": {
            "match_score": 78,
            "detailed_scores": {"technical_stack": 75, "project_experience": 82, "soft_skills": 70},
            "strengths": [
                "Deep Vue ecosystem expertise matches the tech stack",
                "Production TypeScript experience across 2 projects",
                "Solid understanding of browser rendering principles"
            ],
            "weaknesses": [
                "No React experience mentioned (Vue is candidate's primary framework)",
                "Lacks concrete performance optimization cases"
            ],
            "suggestions": [
                "Take a React crash course and build a demo project",
                "Prepare a documented performance optimization case study"
            ],
            "summary": "Good frontend fundamentals with room to expand framework breadth."
        }
    }
]

# ---------------------------------------------------------------------------
# Technique 3: Structured Output Template
# ---------------------------------------------------------------------------

OUTPUT_FORMAT_TEMPLATE = """
【Output Format Requirements】
You MUST respond with valid JSON only. Do not include any text outside the JSON object.

{
    "match_score": <integer 0-100, overall match percentage>,
    "detailed_scores": {
        "technical_stack": <integer 0-100>,
        "project_experience": <integer 0-100>,
        "soft_skills": <integer 0-100>
    },
    "strengths": [
        "<specific strength 1>",
        "<specific strength 2>"
    ],
    "weaknesses": [
        "<specific weakness 1>",
        "<specific weakness 2>"
    ],
    "suggestions": [
        "<actionable suggestion 1>",
        "<actionable suggestion 2>"
    ],
    "summary": "<50-character max overall assessment>"
}
""".strip()

# ---------------------------------------------------------------------------
# Technique 4: Version Changelog
# ---------------------------------------------------------------------------

PROMPT_CHANGELOG = [
    {"version": "v1.0", "changes": "Initial version with simple analysis instruction", "issues": "Inconsistent output format"},
    {"version": "v1.1", "changes": "Added role prompting (recruitment expert)", "issues": "Responses too generic, lacked specifics"},
    {"version": "v1.2", "changes": "Added behavioral constraints", "issues": "Output format still varied"},
    {"version": "v2.0", "changes": "Added few-shot examples + structured JSON output", "issues": "None"},
    {"version": "v2.1", "changes": "Added detailed_scores for multi-dimension scoring", "issues": "None"}
]


# ====================================================================
# Public API
# ====================================================================

def build_analysis_messages(jd_text: str, resume_text: str) -> List[Dict[str, str]]:
    """
    Build a complete OpenAI-compatible messages list for JD-resume matching analysis.

    The message structure follows this pattern:
        1. System prompt with role definition and behavioral constraints
        2. Few-shot examples (demonstration pairs)
        3. Actual user input with output format specification

    Args:
        jd_text: The job description text to analyze
        resume_text: The candidate resume text to analyze

    Returns:
        A list of message dicts ready for OpenAI API consumption
    """
    messages: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT_V3},
    ]

    # Inject few-shot examples
    for example in FEW_SHOT_EXAMPLES:
        messages.append({
            "role": "user",
            "content": f"【Job Description】\n{example['jd']}\n\n【Resume】\n{example['resume']}"
        })
        messages.append({
            "role": "assistant",
            "content": str(example["analysis"])
        })

    # Actual user query with format constraints
    user_content = (
        f"【Job Description】\n{jd_text}\n\n"
        f"【Resume】\n{resume_text}\n\n"
        f"{OUTPUT_FORMAT_TEMPLATE}"
    )
    messages.append({"role": "user", "content": user_content})

    return messages


def get_technique_summary() -> Dict:
    """Return a summary of prompt engineering techniques used, for display and interview prep."""
    return {
        "techniques": [
            "Role Prompting — Assign expert persona for domain-specific analysis",
            "Behavioral Constraints — Enforce objectivity, specificity, actionability",
            "Few-shot Learning — 2 cross-domain examples standardize output style",
            "Structured Output — JSON schema guarantees programmatic parsing",
            "Iterative Versioning — Changelog tracks prompt evolution across 5 versions"
        ],
        "design_rationale": (
            "Role prompting establishes professional tone; few-shot examples standardize "
            "analysis dimensions; structured JSON ensures machine readability; "
            "versioning enables systematic improvement."
        ),
        "changelog": PROMPT_CHANGELOG
    }
