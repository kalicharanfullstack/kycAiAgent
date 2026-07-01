param(
    [string]$FilePath = "./fixtures/sample-id.jpg"
)

$env:TESSERACT_PATH = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
$env:POPPLER_PATH = 'C:\Users\kalic\AppData\Local\Microsoft\WinGet\Packages\oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe\poppler-25.07.0\Library\bin'
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')

$applicantData = '{"first_name":"Jane","last_name":"Doe"}'
$uri = 'http://localhost:8000/kyc/verify'

Add-Type -AssemblyName System.Net.Http

$multipartContent = New-Object System.Net.Http.MultipartFormDataContent

$applicantContent = New-Object System.Net.Http.StringContent($applicantData, [System.Text.Encoding]::UTF8, 'application/json')
$multipartContent.Add($applicantContent, 'applicant_data')

$fileStream = [System.IO.File]::OpenRead($FilePath)
$fileContent = New-Object System.Net.Http.StreamContent($fileStream)
$fileContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse('application/octet-stream')
$multipartContent.Add($fileContent, 'file', [System.IO.Path]::GetFileName($FilePath))

$httpClient = New-Object System.Net.Http.HttpClient
$response = $httpClient.PostAsync($uri, $multipartContent).Result

if (-not $response.IsSuccessStatusCode) {
    $body = $response.Content.ReadAsStringAsync().Result
    Write-Error "Request failed with status $($response.StatusCode): $($response.ReasonPhrase)"
    Write-Error $body
    exit 1
}

$response.Content.ReadAsStringAsync().Result | ConvertFrom-Json | ConvertTo-Json -Depth 5
