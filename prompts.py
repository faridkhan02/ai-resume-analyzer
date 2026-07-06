"""
prompts.py
----------
Prompt templates used to instruct the local LLM (via Ollama) on how
to analyze a resume. Kept separate from analyzer.py so the prompt
wording can be tuned without touching the API logic.
"""

SYSTEM_PROMPT = """You are an expert technical recruiter and career coach \
with 15 years of experience reviewing resumes across software engineering, \
data, and product roles. You give direct, specific, and actionable feedback. \
You never invent facts that are not in the resume. If information is missing, \
say so explicitly instead of guessing."""


def build_analysis_prompt(resume_text: str, target_role: str = "") -> str:
    """
    Build the user prompt sent to the model for a full resume analysis.

    Args:
        resume_text: Raw text extracted from the resume PDF.
        target_role: Optional job title/role the candidate is targeting,
            used to tailor recommendations.

    Returns:
        A formatted prompt string.
    """
    role_context = (
        f"\nThe candidate is targeting this role: {target_role}\n"
        if target_role
        else "\nNo specific target role was provided; assess generally.\n"
    )

    return f"""Analyze the following resume and return your response in \
clean Markdown with these exact sections, in this order:

## Summary
A 2-3 sentence overview of the candidate's profile.

## Key Skills
A bulleted list of the strongest technical and soft skills evident in the resume.

## Strengths
3-5 bullet points on what makes this resume stand out.

## Areas to Improve
3-5 specific, actionable suggestions (e.g. missing metrics, weak bullet \
phrasing, formatting issues, gaps to address).

## Suggested Rewrites
Pick 2-3 weak bullet points from the resume and rewrite them to be more \
impactful, quantified, and results-oriented. Show the original and the \
rewrite for each.

## Career Recommendations
2-4 suggestions for roles, certifications, or skills to pursue next, \
given the candidate's current trajectory.

{role_context}
Resume text:
\"\"\"
{resume_text}
\"\"\"
"""


def build_score_prompt(resume_text: str) -> str:
    """
    Build a prompt asking the model to return a strict JSON quality score.
    Useful for a quick numeric summary (e.g. progress bar in the UI).
    """
    return f"""Rate the following resume on a scale of 0-100 for overall \
quality and ATS (Applicant Tracking System) friendliness. Respond with \
ONLY valid JSON, no other text, in this exact format:

{{"score": <int 0-100>, "ats_friendly": <true|false>, "one_line_reason": "<string>"}}

Resume text:
\"\"\"
{resume_text}
\"\"\"
"""