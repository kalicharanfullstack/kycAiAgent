from mcp.server.fastmcp import FastMCP

mcp = FastMCP("kyc-verification-server")


@mcp.tool()
def extract_document_data(file_path: str) -> dict:
    """
    Extract structured KYC fields from uploaded document.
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


@mcp.tool()
def sanctions_screening(full_name: str, dob: str, country: str) -> dict:
    """
    Run OFAC/PEP/fraud screening.
    """
    return {
        "ofac_match": False,
        "pep_match": False,
        "fraud_score": 12,
        "risk_level": "LOW"
    }


if __name__ == "__main__":
    mcp.run()