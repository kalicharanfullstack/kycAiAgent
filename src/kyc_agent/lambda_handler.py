# app/lambda_handler.py

import json
import uuid
from .graph import build_kyc_graph


kyc_graph = build_kyc_graph()


def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))

    customer_id = body["customer_id"]
    document_s3_uris = body["document_s3_uris"]

    initial_state = {
        "request_id": str(uuid.uuid4()),
        "customer_id": customer_id,
        "document_s3_uris": document_s3_uris,
        "audit_events": []
    }

    result = kyc_graph.invoke(initial_state)

    response_body = {
        "request_id": result["request_id"],
        "customer_id": result["customer_id"],
        "decision": result["final_decision"],
        "confidence_score": result["confidence_score"],
        "requires_human_review": result["requires_human_review"],
        "reasons": result["decision_reasons"]
    }

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(response_body)
    }