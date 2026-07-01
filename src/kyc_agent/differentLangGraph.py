from typing import TypedDict, List, Dict, Any, Literal
from pydantic import BaseModel
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document


# -----------------------------
# 1. Agent State
# -----------------------------

class KYCState(TypedDict):
    customer_id: str
    document_paths: List[str]
    extracted_data: Dict[str, Any]
    policy_context: str
    validation_result: Dict[str, Any]
    risk_result: Dict[str, Any]
    final_decision: str
    reasons: List[str]


# -----------------------------
# 2. Mock MCP Tools
# Replace these with real MCP tool calls
# -----------------------------

def mcp_extract_document_data(document_paths: List[str]) -> Dict[str, Any]:
    """
    MCP tool example:
    Could call OCR, AWS Textract, Azure Form Recognizer, or internal document service.
    """
    return {
        "full_name": "John Smith",
        "dob": "1985-04-12",
        "document_type": "passport",
        "document_number": "P1234567",
        "expiry_date": "2030-01-01",
        "address": "100 Main Street, San Francisco, CA",
        "country": "US"
    }


def mcp_sanctions_screening(customer_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    MCP tool example:
    Could call OFAC, PEP, sanctions, fraud, or internal risk APIs.
    """
    return {
        "ofac_match": False,
        "pep_match": False,
        "fraud_score": 12,
        "risk_level": "LOW"
    }


# -----------------------------
# 3. RAG Policy Store
# -----------------------------

kyc_policy_docs = [
    Document(
        page_content="""
        KYC Policy:
        For individual onboarding, acceptable documents include passport,
        driver's license, national ID, and government-issued identity card.
        Required fields: full legal name, date of birth, document number,
        expiry date, address, and country of issuance.
        """
    ),
    Document(
        page_content="""
        Validation Rules:
        The identity document must not be expired.
        Name and date of birth must match customer profile.
        Address must be verified using utility bill, bank statement,
        government record, or trusted third-party data source.
        """
    ),
    Document(
        page_content="""
        Risk Rules:
        If OFAC or sanctions match is found, reject or escalate.
        If fraud score is above 70, escalate to enhanced due diligence.
        If PEP match is found, escalate to compliance review.
        """
    )
]

embeddings = OpenAIEmbeddings()
vectorstore = Chroma.from_documents(
    documents=kyc_policy_docs,
    embedding=embeddings,
    collection_name="kyc_policy"
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})


# -----------------------------
# 4. LLM
# -----------------------------

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


# -----------------------------
# 5. LangGraph Nodes
# -----------------------------

def extract_documents_node(state: KYCState) -> KYCState:
    extracted = mcp_extract_document_data(state["document_paths"])

    return {
        **state,
        "extracted_data": extracted,
        "reasons": state.get("reasons", []) + ["Document data extracted successfully."]
    }


def retrieve_policy_node(state: KYCState) -> KYCState:
    query = f"""
    KYC verification policy for:
    document type: {state['extracted_data'].get('document_type')}
    country: {state['extracted_data'].get('country')}
    """

    docs = retriever.invoke(query)
    policy_context = "\n\n".join(doc.page_content for doc in docs)

    return {
        **state,
        "policy_context": policy_context,
        "reasons": state.get("reasons", []) + ["Relevant KYC policy retrieved using RAG."]
    }


def validate_documents_node(state: KYCState) -> KYCState:
    prompt = f"""
    You are a banking KYC document verification agent.

    Extracted document data:
    {state['extracted_data']}

    KYC policy context:
    {state['policy_context']}

    Validate the document against the KYC policy.

    Return JSON with:
    - passed: true/false
    - missing_fields: list
    - issues: list
    - confidence: HIGH/MEDIUM/LOW
    """

    response = llm.invoke(prompt)

    validation_result = {
        "raw_llm_response": response.content,
        "passed": True,
        "confidence": "HIGH",
        "issues": []
    }

    return {
        **state,
        "validation_result": validation_result,
        "reasons": state.get("reasons", []) + ["Document validation completed."]
    }


def risk_screening_node(state: KYCState) -> KYCState:
    risk_result = mcp_sanctions_screening(state["extracted_data"])

    return {
        **state,
        "risk_result": risk_result,
        "reasons": state.get("reasons", []) + ["Risk and sanctions screening completed."]
    }


def decision_node(state: KYCState) -> KYCState:
    validation = state["validation_result"]
    risk = state["risk_result"]

    reasons = state.get("reasons", [])

    if risk["ofac_match"]:
        decision = "REJECT"
        reasons.append("OFAC match found.")

    elif risk["pep_match"] or risk["fraud_score"] > 70:
        decision = "ESCALATE"
        reasons.append("High-risk customer. Enhanced due diligence required.")

    elif validation["passed"] and risk["risk_level"] == "LOW":
        decision = "APPROVE"
        reasons.append("KYC verification passed.")

    else:
        decision = "MANUAL_REVIEW"
        reasons.append("Insufficient confidence. Manual review required.")

    return {
        **state,
        "final_decision": decision,
        "reasons": reasons
    }


# -----------------------------
# 6. Conditional Routing
# -----------------------------

def route_after_decision(state: KYCState) -> Literal["end"]:
    return "end"


# -----------------------------
# 7. Build LangGraph
# -----------------------------

graph = StateGraph(KYCState)

graph.add_node("extract_documents", extract_documents_node)
graph.add_node("retrieve_policy", retrieve_policy_node)
graph.add_node("validate_documents", validate_documents_node)
graph.add_node("risk_screening", risk_screening_node)
graph.add_node("decision", decision_node)

graph.set_entry_point("extract_documents")

graph.add_edge("extract_documents", "retrieve_policy")
graph.add_edge("retrieve_policy", "validate_documents")
graph.add_edge("validate_documents", "risk_screening")
graph.add_edge("risk_screening", "decision")
graph.add_edge("decision", END)

kyc_agent = graph.compile()


# -----------------------------
# 8. Run Agent
# -----------------------------

if __name__ == "__main__":
    initial_state: KYCState = {
        "customer_id": "CUST-1001",
        "document_paths": ["passport.pdf", "utility_bill.pdf"],
        "extracted_data": {},
        "policy_context": "",
        "validation_result": {},
        "risk_result": {},
        "final_decision": "",
        "reasons": []
    }

    result = kyc_agent.invoke(initial_state)

    print("Final Decision:", result["final_decision"])
    print("Reasons:")
    for reason in result["reasons"]:
        print("-", reason)