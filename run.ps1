param()

Write-Host "Starting KYC AI Agent..."
python -m uvicorn kyc_agent.main:app --reload --host 0.0.0.0 --port 8000
