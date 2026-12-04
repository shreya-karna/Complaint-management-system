import json
import os

from google import genai


def moderate_text(text: str):
    """Return a moderation decision or raise when the provider is unavailable.

    Do not silently allow content when moderation cannot be completed. The API
    translates this exception into HTTP 503 so the client can retry.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    prompt = f"""
You are a content moderation system for a public complaint management
system in Nepal.

Check whether the author is using vulgar or obscene language, abusive
insults, sexually explicit language, or hateful/severely offensive language.

The complaint may be written in English, Nepali, Romanized Nepali, or a
mixture. Do not flag a complaint merely because it reports an incident
involving offensive language. Flag only language used abusively by the
person submitting the complaint.

Return only valid JSON with:
{{"allowed": true, "reason": ""}}
or
{{"allowed": false, "reason": "vulgar_language"}}

Complaint description:
{text}
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=prompt,
        )
        raw = (response.text or "").strip()
        if raw.startswith("```"):
            raw = raw.replace("```json", "").replace("```", "").strip()

        result = json.loads(raw)
        if not isinstance(result, dict) or not isinstance(result.get("allowed"), bool):
            raise ValueError("Moderation response did not match the expected schema")
        if not isinstance(result.get("reason", ""), str):
            raise ValueError("Moderation reason must be a string")
        return {"allowed": result["allowed"], "reason": result.get("reason", "")}
    except Exception as error:
        print("AI moderation error:", error)
        raise RuntimeError("Moderation provider is temporarily unavailable") from error
