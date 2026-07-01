import json
from fastapi.testclient import TestClient

from kyc_agent.main import app
from kyc_agent.domain import Document


def test_verify_endpoint(monkeypatch):
    client = TestClient(app)

    def fake_parse(file_bytes, filename):
        return Document(filename=filename, text="Jane Doe")

    monkeypatch.setattr("kyc_agent.main.parse_document", fake_parse)

    applicant = {"first_name": "Jane", "last_name": "Doe"}
    files = {
        "applicant_data": (None, json.dumps(applicant)),
        "file": ("id.jpg", b"dummy", "image/jpeg"),
    }
    resp = client.post("/kyc/verify", files=files)
    assert resp.status_code == 200
    data = resp.json()
    assert data["verified"] is True
