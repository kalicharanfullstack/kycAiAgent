param(
    [string]$FilePath = "./sample-id.jpg"
)

$applicantData = '{"first_name":"Jane","last_name":"Doe"}'

Invoke-RestMethod -Uri http://localhost:8000/kyc/verify -Method Post -Form @{
    applicant_data = $applicantData
    file = Get-Item $FilePath
} | ConvertTo-Json -Depth 5
