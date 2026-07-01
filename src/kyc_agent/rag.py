# app/rag.py

import boto3
import os
from typing import Dict, Any


bedrock_agent_runtime = boto3.client("bedrock-agent-runtime")


def retrieve_kyc_policy_context(
    customer_profile: Dict[str, Any],
    extracted_documents: Dict[str, Any]
) -> str:
    """
    Enterprise RAG using Amazon Bedrock Knowledge Base.
    Stores KYC policy docs, AML rules, country-specific requirements,
    document validation policies, and escalation procedures.
    """

    query = f"""
    Retrieve KYC requirements for:
    Country: {customer_profile.get("country")}
    Customer Type: Individual
    Expected Document: {customer_profile.get("expected_document_type")}
    Include required fields, expiry rules, address verification rules,
    sanctions escalation rules, PEP rules, and manual review triggers.
    """

    response = bedrock_agent_runtime.retrieve(
        knowledgeBaseId=os.environ["KYC_POLICY_KB_ID"],
        retrievalQuery={"text": query},
        retrievalConfiguration={
            "vectorSearchConfiguration": {
                "numberOfResults": 5
            }
        }
    )

    contexts = []

    for result in response.get("retrievalResults", []):
        contexts.append(result["content"]["text"])

    return "\n\n".join(contexts)