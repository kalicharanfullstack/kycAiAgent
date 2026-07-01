"""Adapter that attempts to call LangGraph or LangSmith SDKs if available.

This module uses dynamic imports so the SDKs are optional. If no SDK is
available or environment variables are not configured, callers should fall
back to the local rule-based analyzer.
"""

import json
import os
from typing import Any, Optional

from ..domain import Applicant, Document, KYCResult


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return default


def _build_analysis_prompt(applicant: Applicant, document: Document) -> str:
    return (
        "Analyze the following identity document text and applicant data for KYC verification. "
        "Return ONLY valid JSON with the keys: verified (boolean), confidence (0.0-1.0), and issues (list of strings).\n\n"
        f"Applicant:\n{json.dumps(applicant.dict(), indent=2)}\n\n"
        f"Document filename: {document.filename}\n"
        "Document text:\n"
        f"{document.text}\n\n"
        "Answer only with JSON."
    )


def _extract_text_from_response(response: Any) -> str:
    if response is None:
        return ""
    if isinstance(response, str):
        return response.strip()

    for attr in ("output_text", "text", "response", "result", "data"):
        if hasattr(response, attr):
            value = getattr(response, attr)
            if isinstance(value, str):
                return value.strip()
            if isinstance(value, list):
                return " ".join(_extract_text_from_response(item) for item in value if item)
            if isinstance(value, dict):
                return _extract_text_from_response(value)

    if isinstance(response, dict):
        if "text" in response:
            return _extract_text_from_response(response["text"])
        if "output" in response:
            return _extract_text_from_response(response["output"])

    if isinstance(response, list) and response:
        return _extract_text_from_response(response[0])

    return str(response).strip()


def _parse_llm_response(raw_text: str, applicant: Applicant) -> Optional[KYCResult]:
    if not raw_text:
        return None

    try:
        payload = json.loads(raw_text.strip())
    except ValueError:
        return None

    if not isinstance(payload, dict):
        return None

    return KYCResult(
        applicant=applicant,
        verified=bool(payload.get("verified", False)),
        confidence=_safe_float(payload.get("confidence", 0.0)),
        issues=list(payload.get("issues") or []),
    )


def _invoke_client(client: Any, prompt: str) -> Optional[str]:
    if hasattr(client, "analyze"):
        response = client.analyze(text=prompt)
        return _extract_text_from_response(response)

    if hasattr(client, "predict"):
        response = client.predict(prompt=prompt)
        return _extract_text_from_response(response)

    if hasattr(client, "run"):
        response = client.run(prompt)
        return _extract_text_from_response(response)

    if hasattr(client, "complete"):
        response = client.complete(prompt=prompt)
        return _extract_text_from_response(response)

    if hasattr(client, "responses") and hasattr(client.responses, "create"):
        response = client.responses.create(input=prompt)
        return _extract_text_from_response(response)

    return None


def _try_langgraph(applicant: Applicant, document: Document, api_key: str) -> Optional[KYCResult]:
    try:
        import langgraph  # type: ignore

        client_cls = getattr(langgraph, "Client", None)
        if client_cls is None:
            return None

        client = client_cls(api_key=api_key)
        text = _invoke_client(client, _build_analysis_prompt(applicant, document))
        return _parse_llm_response(text, applicant)
    except Exception:
        return None


def _try_langsmith(applicant: Applicant, document: Document, api_key: str) -> Optional[KYCResult]:
    try:
        import langsmith  # type: ignore

        client_cls = getattr(langsmith, "Client", None)
        if client_cls is None:
            return None

        client = client_cls(api_key=api_key)
        text = _invoke_client(client, _build_analysis_prompt(applicant, document))
        return _parse_llm_response(text, applicant)
    except Exception:
        return None


def analyze_document_with_sdk(applicant: Applicant, document: Document) -> Optional[KYCResult]:
    provider = os.environ.get("LLM_PROVIDER", "").strip().lower()
    lg_key = os.environ.get("LANGGRAPH_API_KEY")
    ls_key = os.environ.get("LANGSMITH_API_KEY")

    if provider == "langgraph" and lg_key:
        result = _try_langgraph(applicant, document, lg_key)
        if result is not None:
            return result

    if provider == "langsmith" and ls_key:
        result = _try_langsmith(applicant, document, ls_key)
        if result is not None:
            return result

    if lg_key:
        result = _try_langgraph(applicant, document, lg_key)
        if result is not None:
            return result

    if ls_key:
        result = _try_langsmith(applicant, document, ls_key)
        if result is not None:
            return result

    return None
