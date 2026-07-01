from kyc_agent.domain import Applicant, Document
from kyc_agent.lang_integration import analyze_with_lang


def test_analyze_with_name_match():
    applicant = Applicant(first_name="Jane", last_name="Doe")
    doc = Document(filename="id.txt", text="This is Jane Doe's ID. ID: 12345")
    res = analyze_with_lang(applicant, doc)
    assert res.verified is True
    assert res.confidence >= 0.7


def test_analyze_missing_name():
    applicant = Applicant(first_name="Alice", last_name="Smith")
    doc = Document(filename="id.txt", text="Some other person")
    res = analyze_with_lang(applicant, doc)
    assert res.verified is False
    assert "Name not found in document text" in res.issues
