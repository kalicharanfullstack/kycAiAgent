import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException

from .domain import Applicant, KYCResult
from .lang_integration import analyze_with_lang

app = FastAPI(title="KYC AI Agent")

# Allow tests to monkeypatch `parse_document` at module level before first request.
parse_document = None


@app.post("/kyc/verify", response_model=KYCResult)
async def verify_kyc(applicant_data: str = Form(...), file: UploadFile = File(...)):
    global parse_document
    try:
        applicant_json = json.loads(applicant_data)
        applicant = Applicant(**applicant_json)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid applicant_data JSON or fields")

    contents = await file.read()
    try:
        if parse_document is None:
            # Import lazily to avoid heavy OCR dependencies during tests
            from .utils.document_parser import parse_document as _pd
            parse_document = _pd

        document = parse_document(contents, file.filename or "upload")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document parsing failed: {e}")

    result = analyze_with_lang(applicant, document)
    return result


@app.get("/health")
def health():
    return {"status": "ok"}
