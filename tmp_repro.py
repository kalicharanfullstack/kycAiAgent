import os
from fastapi.testclient import TestClient
from kyc_agent.main import app

os.environ['TESSERACT_PATH'] = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['POPPLER_PATH'] = r'C:\Users\kalic\AppData\Local\Microsoft\WinGet\Packages\oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe\poppler-25.07.0\Library\bin'

client = TestClient(app)
with open('fixtures/sample-id.jpg', 'rb') as f:
    response = client.post(
        '/kyc/verify',
        data={'applicant_data': '{"first_name":"Jane","last_name":"Doe"}'},
        files={'file': ('sample-id.jpg', f, 'image/jpeg')},
    )
    print(response.status_code)
    print(response.text)
