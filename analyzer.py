"""
analyzer.py
-----------
Talks to a locally running Ollama instance (Gemma model) to generate
the resume analysis. Falls back gracefully with clear error messages
if Ollama isn't running or the model isn't pulled yet.
"""

import json
import requests
import streamlit as st

from prompts import SYSTEM_PROMPT, build_analysis_prompt, build_score_prompt

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "gemma2:9b"  # change to "gemma2:2b" for a lighter/faster model


def analyze_resume(resume_text: str, target_role: str = "", model: str = DEFAULT_MODEL) -> str:
    """
    Send the resume text to the local Ollama Gemma model and return a
    Markdown-formatted analysis.

    Args:
        resume_text: Extracted resume text.
        target_role: Optional role the candidate is targeting.
        model: Ollama model tag to use.

    Returns:
        Markdown string with the analysis, or an error message formatted
        as Markdown if the call fails.
    """
    prompt = build_analysis_prompt(resume_text, target_role)
    return _chat(model, prompt)


def score_resume(resume_text: str, model: str = DEFAULT_MODEL) -> dict:
    """
    Ask the model for a quick 0-100 quality score as structured JSON.
    Returns a dict with keys: score, ats_friendly, one_line_reason.
    Returns a safe default dict if parsing fails.
    """
    prompt = build_score_prompt(resume_text)
    raw = _chat(model, prompt)

    try:
        # Models sometimes wrap JSON in ```json fences — strip those.
        cleaned = raw.strip().strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
        return json.loads(cleaned)
    except (json.JSONDecodeError, ValueError):
        return {"score": None, "ats_friendly": None, "one_line_reason": "Could not parse score."}


def _chat(model: str, user_prompt: str) -> str:
    """Low-level call to the Ollama /api/chat endpoint (non-streaming)."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.4},
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "").strip()

    except requests.exceptions.ConnectionError:
        st.error(
            "Couldn't reach Ollama. Make sure it's running locally "
            "(`ollama serve`) and that the model is pulled "
            f"(`ollama pull {model}`)."
        )
        return "_Analysis unavailable: Ollama is not reachable._"

    except requests.exceptions.Timeout:
        st.error("The model took too long to respond. Try a smaller model or shorter resume.")
        return "_Analysis unavailable: request timed out._"

    except requests.exceptions.HTTPError as e:
        st.error(f"Ollama returned an error: {e}")
        return "_Analysis unavailable: Ollama returned an error._"

    except Exception as e:
        st.error(f"Unexpected error while analyzing resume: {e}")
        return "_Analysis unavailable due to an unexpected error._"


def list_available_models() -> list:
    """
    Query Ollama for locally installed models, so the UI can offer a
    dropdown instead of hardcoding one model name.
    """
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        response.raise_for_status()
        data = response.json()
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return [DEFAULT_MODEL]