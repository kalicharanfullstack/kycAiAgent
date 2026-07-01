import os
from typing import Tuple

from .domain import Applicant, Document, KYCResult
from .integrations.llm_adapter import analyze_document_with_sdk


def _simple_rule_based_check(applicant: Applicant, document: Document) -> Tuple[bool, float, list]:
    issues = []
    text = document.text.lower() if document.text else ""
    score = 0.5

    # Check name presence
    if applicant.first_name.lower() in text and applicant.last_name.lower() in text:
        score += 0.3
    else:
        issues.append("Name not found in document text")

    # Check id number if provided
    if applicant.id_number:
        if applicant.id_number.lower() in text:
            score += 0.15
        else:
            issues.append("ID number not found in document text")

    verified = score >= 0.7
    return verified, min(score, 1.0), issues


def analyze_with_lang(applicant: Applicant, document: Document) -> KYCResult:
    """Analyze document and applicant using LangGraph/LangSmith if configured,
    otherwise fall back to a local rule-based analyzer.
    """
    # Prefer SDK analysis if adapter returns a result
    try:
        sdk_result = analyze_document_with_sdk(applicant, document)
        if sdk_result is not None:
            return sdk_result
    except Exception:
        # Adapter failure: continue to rule-based fallback
        pass

    verified, confidence, issues = _simple_rule_based_check(applicant, document)
    return KYCResult(applicant=applicant, verified=verified, confidence=confidence, issues=issues)
