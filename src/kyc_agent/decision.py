# app/decision.py

from typing import Dict, Any, List


def make_kyc_decision(
    validation_result: Dict[str, Any],
    sanctions_result: Dict[str, Any],
    fraud_result: Dict[str, Any]
) -> Dict[str, Any]:

    reasons: List[str] = []

    if sanctions_result.get("ofac_match") or sanctions_result.get("sanctions_match"):
        return {
            "decision": "REJECT",
            "requires_human_review": True,
            "confidence_score": 0.95,
            "reasons": ["Sanctions or OFAC match found."]
        }

    if sanctions_result.get("pep_match"):
        return {
            "decision": "ESCALATE",
            "requires_human_review": True,
            "confidence_score": 0.90,
            "reasons": ["PEP match requires enhanced due diligence."]
        }

    if fraud_result.get("fraud_score", 0) >= 70:
        return {
            "decision": "ESCALATE",
            "requires_human_review": True,
            "confidence_score": 0.85,
            "reasons": ["Fraud score exceeds threshold."]
        }

    if not validation_result.get("passed"):
        return {
            "decision": "MANUAL_REVIEW",
            "requires_human_review": True,
            "confidence_score": 0.70,
            "reasons": validation_result.get("issues", ["Document validation failed."])
        }

    return {
        "decision": "APPROVE",
        "requires_human_review": False,
        "confidence_score": 0.92,
        "reasons": ["Document validation passed and risk checks are clear."]
    }