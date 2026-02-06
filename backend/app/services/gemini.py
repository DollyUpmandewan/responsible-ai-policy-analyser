import json

from pydantic import ValidationError

from app.core.config import settings
from app.models import AiActObligation, DocumentChunk
from app.schemas import FindingPayload


class LlmConfigurationError(RuntimeError):
    pass


class LlmResponseError(RuntimeError):
    pass


def analyze_obligation_with_gemini(
    obligation: AiActObligation, evidence_chunks: list[DocumentChunk]
) -> FindingPayload:
    if not settings.google_api_key:
        raise LlmConfigurationError("GOOGLE_API_KEY is required to run Gemini analysis.")

    from google import genai

    client = genai.Client(api_key=settings.google_api_key)
    evidence = "\n\n".join(
        f"[Page {chunk.page_number}] {chunk.content}" for chunk in evidence_chunks
    ) or "No relevant policy evidence was retrieved."

    prompt = f"""
Compare the organization policy evidence against this EU AI Act obligation.
Return only JSON matching the provided schema. This is draft compliance analysis, not legal advice.

Obligation:
Reference: {obligation.reference}
Title: {obligation.title}
Risk area: {obligation.risk_area}
Summary: {obligation.summary}

Policy evidence:
{evidence}
"""
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": FindingPayload.model_json_schema(),
            "system_instruction": (
                "You are an evidence-first EU AI Act policy reviewer. "
                "Do not claim legal compliance. Cite the provided policy evidence."
            ),
        },
    )
    try:
        data = json.loads(response.text or "{}")
        return FindingPayload.model_validate(data)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise LlmResponseError("Gemini returned an invalid finding payload.") from exc

