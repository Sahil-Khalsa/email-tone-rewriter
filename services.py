import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

from schemas import RewriteRequest, RewriteResponse

load_dotenv()

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        _client = OpenAI(api_key=api_key)
    return _client


SYSTEM_PROMPT = """
You are an assistant that rewrites emails for different tones.

Your job:
- Keep the original meaning intact.
- Adjust tone according to the requested style (formal, neutral, casual, concise, friendly, assertive).
- Preserve any critical details like dates, times, numbers, and names.
- Avoid sounding like a template; keep it natural.

You MUST respond in JSON with the following keys:
- rewritten_text (string)
- explanation (string, can be empty if not needed)
""".strip()


def build_user_prompt(req: RewriteRequest) -> str:
    tone = req.tone
    language = req.language or "same as original"
    explanation_flag = "include" if req.include_explanation else "do not include"

    return f"""
Rewrite the following email.

Tone: {tone}
Target language: {language}
Explanation: {explanation_flag} a short explanation of the main changes (1–3 sentences).

[EMAIL]
{req.text}
""".strip()


def rewrite_email(req: RewriteRequest, model: str = "gpt-4o-mini") -> RewriteResponse:
    client = get_client()
    user_prompt = build_user_prompt(req)

    # We instruct the model to output JSON so it's easy to parse
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )

    content = response.choices[0].message.content

    # Try to parse JSON-ish responses robustly
    import json

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # Fallback: if model didn't strictly obey JSON, wrap it
        data = {
            "rewritten_text": content.strip(),
            "explanation": "",
        }

    rewritten_text = data.get("rewritten_text") or ""
    explanation = data.get("explanation") or ""

    if not rewritten_text:
        raise RuntimeError("Model did not return 'rewritten_text'.")

    return RewriteResponse(
        rewritten_text=rewritten_text.strip(),
        tone=req.tone,
        language=req.language,
        explanation=explanation.strip() if req.include_explanation else None,
    )
