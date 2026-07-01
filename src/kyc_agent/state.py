# app/state.py

from typing import TypedDict, List, Dict, Any, Optional


class KYCState(TypedDict, total=False):
    request_id: str
    customer_id: str
    document_s3_uris: List[str]

    extracted_documents: Dict[str, Any]
    customer_profile: Dict[str, Any]
    policy_context: str

    validation_result: Dict[str, Any]
    sanctions_result: Dict[str, Any]
    fraud_result: Dict[str, Any]

    final_decision: str
    decision_reasons: List[str]
    confidence_score: float

    requires_human_review: bool
    audit_events: List[Dict[str, Any]]