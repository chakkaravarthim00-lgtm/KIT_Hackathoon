"""
LLM Engine - Core interface to Google Gemini API.
Provides reusable methods for all AI agents.
"""

import google.generativeai as genai
import logging
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "gemini-1.5-pro")
AI_MAX_TOKENS = int(os.getenv("AI_MAX_TOKENS", "1000"))

genai.configure(api_key=GEMINI_API_KEY)


def complete(
    prompt: str,
    system: Optional[str] = None,
    history: Optional[list] = None,
    max_tokens: int = AI_MAX_TOKENS,
    model: str = AI_MODEL,
) -> str:
    """
    Single-turn or multi-turn completion using Gemini.
    Returns the text response as a string.
    """
    try:
        model_instance = genai.GenerativeModel(model)

        # Configure generation parameters
        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=0.7,
        )

        # Start chat session if history exists
        if history:
            chat = model_instance.start_chat(history=history)
            response = chat.send_message(prompt, generation_config=generation_config)
        else:
            # Single-turn completion
            full_prompt = f"{system}\n\n{prompt}" if system else prompt
            response = model_instance.generate_content(
                full_prompt,
                generation_config=generation_config
            )

        return response.text

    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        if "API_KEY" in str(e).upper():
            return "Authentication error. Please check GEMINI_API_KEY."
        return f"AI service error: {str(e)}"


def classify_intent(message: str) -> dict:
    """
    Classify the intent of an HR-related message.
    Returns intent label and confidence.
    """
    system = """Classify the following HR employee message into one of these intents:
- leave_request
- leave_balance
- leave_status
- policy_query
- onboarding_help
- document_upload
- general_faq
- escalate_to_human

Respond with ONLY a JSON object: {"intent": "<label>", "confidence": <0.0-1.0>}
Do not include any other text."""

    raw = complete(message, system=system)
    import json
    try:
        clean = raw.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(clean)
    except Exception:
        return {"intent": "general_faq", "confidence": 0.5}


def summarise(text: str, max_sentences: int = 3) -> str:
    """Summarise a block of text using Claude."""
    return complete(
        f"Summarise the following text in {max_sentences} clear sentences:\n\n{text}",
        system="You are a concise summariser. Output only the summary, no preamble.",
    )


def extract_dates(message: str) -> dict:
    """Extract date ranges from a natural language message."""
    import json
    system = """Extract date information from the message.
Return ONLY JSON: {"start_date": "YYYY-MM-DD or null", "end_date": "YYYY-MM-DD or null", "relative": "e.g. next Monday or null"}"""
    raw = complete(message, system=system)
    try:
        clean = raw.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(clean)
    except Exception:
        return {"start_date": None, "end_date": None, "relative": None}
