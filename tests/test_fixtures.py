import json
from pathlib import Path

from PIL import Image


def test_sample_fixtures_exist():
    root = Path(__file__).parent.parent
    fixtures = [
        root / "fixtures" / "sample-id.jpg",
        root / "fixtures" / "sample-id.pdf",
        root / "fixtures" / "sample-response.json",
    ]

    for fixture in fixtures:
        assert fixture.exists(), f"Fixture {fixture.name} should exist"
        assert fixture.stat().st_size > 0, f"Fixture {fixture.name} should not be empty"


def test_sample_id_image_opens():
    image_path = Path(__file__).parent.parent / "fixtures" / "sample-id.jpg"
    with Image.open(image_path) as img:
        assert img.format == "JPEG"
        assert img.size[0] > 0 and img.size[1] > 0


def test_sample_response_json():
    response_path = Path(__file__).parent.parent / "fixtures" / "sample-response.json"
    with response_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    assert isinstance(data, dict)
    assert data["applicant"]["first_name"] == "Jane"
    assert data["verified"] is True
    assert "confidence" in data
