from typing import Optional, Literal
from pydantic import BaseModel, Field


ToneType = Literal["formal", "neutral", "casual", "concise", "friendly", "assertive"]


class RewriteRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Original email or message text.")
    tone: ToneType = Field(
        "neutral",
        description="Target tone for the rewritten email.",
    )
    include_explanation: bool = Field(
        True,
        description="Whether to include a brief explanation of the changes.",
    )
    language: Optional[str] = Field(
        None,
        description="Language code (e.g., 'en', 'de', 'hi'). If omitted, keep original language.",
    )


class RewriteResponse(BaseModel):
    rewritten_text: str
    tone: ToneType
    language: Optional[str] = None
    explanation: Optional[str] = None
