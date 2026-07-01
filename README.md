# KYC AI Agent

[![PyPI - Python Version](https://img.shields.io/badge/python-3.14-blue)](https://www.python.org/downloads/release/python-3140/)
[![Docker Build](https://img.shields.io/badge/docker-build-blue)](https://docs.docker.com/)
[![MCP](https://img.shields.io/badge/MCP-ready-green)](mcp/manifest.yaml)

Lightweight KYC AI agent scaffold using FastAPI. Accepts PDF/Image proofs, extracts text, and runs basic verification logic. Includes placeholders for LangGraph / LangSmith integration and MCP manifest.

Quick start

1. Create a virtual environment (Python 3.14):

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install -e .
```

2. Run the app:

```bash
# uvicorn kyc_agent.main:app --reload --host 0.0.0.0 --port 8000
uvicorn kyc_agent.main:app --reload --host localhost --port 8000
```

3. Example curl requests:

- Submit an image or PDF with applicant metadata:

```bash
# curl -X POST "http://localhost:8000/kyc/verify" \
#   -F "applicant_data={\"first_name\":\"Jane\",\"last_name\":\"Doe\"}" \
#   -F "file=@/path/to/id.jpg"

curl -X POST "http://localhost:8000/kyc/verify" \
  -F "applicant_data={\"first_name\":\"Jane\",\"last_name\":\"Doe\"}" \
  -F "file=@/C://workspace/id.jpg"

```

- Example response:

```json
{
  "applicant": {
    "first_name": "Jane",
    "last_name": "Doe",
    "dob": null,
    "email": null,
    "id_number": null
  },
  "verified": true,
  "confidence": 0.8,
  "issues": []
}
```

PowerShell example

```powershell
.\test-request.ps1 -FilePath .\fixtures\sample-id.jpg
```

If Poppler was installed via winget or added to your PATH, new PowerShell terminals can resolve the PDF tools automatically for this script.

Sample fixtures
- `fixtures/sample-id.jpg`
- `fixtures/sample-id.pdf`
- `fixtures/sample-response.json`

Notes
- Configure LangGraph / LangSmith API keys via environment variables if you plan to enable real integrations. The code has safe fallbacks for local rule-based verification.
- To choose which SDK to prefer, set `LLM_PROVIDER=langsmith` or `LLM_PROVIDER=langgraph`.
- If you want a concrete SDK package, install one of the official clients:
  - `pip install langsmith-sdk`
  - `pip install langgraph-sdk`
- To expose on MCP, edit `mcp/manifest.yaml` with your MCP tooling details.

Configuration
- `LLM_PROVIDER`: optional provider hint; use `langsmith` or `langgraph` to prefer one SDK.
- `LANGGRAPH_API_KEY`: API key for LangGraph SDK (optional)
- `LANGSMITH_API_KEY`: API key for LangSmith SDK (optional)
- `POPPLER_PATH`: On Windows, set this to the folder containing `pdftoppm`/`pdftocairo` if `pdf2image` cannot find poppler automatically.

Notes on OCR and PDFs
- `pdf2image` requires the Poppler binaries for PDF rendering. On Windows, install Poppler and set `POPPLER_PATH` or add the Poppler `bin` folder to your PATH.
- `pytesseract` requires the Tesseract OCR engine. Install Tesseract and add it to your PATH so the OCR executable can be found. On Windows, use the Tesseract installer and restart your shell; on macOS, install with `brew install tesseract`.

MCP Deployment
- The included `mcp/manifest.yaml` provides a minimal HTTP descriptor. Adapt the `runtime.command` and add environment variables required by your MCP platform.

Docker Compose
- Use Docker Compose for local development and quick service startup.
- Build and start the service with:

```bash
docker compose up --build
```

- For hot reload during development, start with the override file:

```bash
docker compose -f docker-compose.yml -f docker-compose.override.yml up --build
```

- The service is available at `http://localhost:8000`.

Makefile
- Install dependencies:

```bash
make install
```

- Run tests:

```bash
make test
```

- Run locally:

```bash
make run
```

- Build Docker image:

```bash
make docker-build
```

- Run Docker image:

```bash
make docker-run
```

- Start compose development environment:

```bash
make compose-dev
```

Windows PowerShell
- Install dependencies:

```powershell
.\setup.ps1
```

- Run locally:

```powershell
.\run.ps1
```

- Start compose development:

```powershell
.\docker-compose.ps1
```

MCP Packaging
- `mcp/deploy.sh` can build and push the Docker image for your MCP platform.
- Set `REGISTRY`, `IMAGE_NAME`, and `IMAGE_TAG` before running the script.
- Ensure that your MCP tooling uses the `mcp/manifest.yaml` descriptor and environment variables listed in the manifest.

Docker
- Build a container image from the repository root:

```bash
docker build -t kyc-ai-agent:latest .
```

- Run the container locally, passing any required runtime env vars:

```bash
docker run -e LANGGRAPH_API_KEY="$LANGGRAPH_API_KEY" -e LANGSMITH_API_KEY="$LANGSMITH_API_KEY" -e POPPLER_PATH="$POPPLER_PATH" -p 8000:8000 kyc-ai-agent:latest
```

- The image exposes port `8000` and runs `uvicorn kyc_agent.main:app`.

MCP deployment
- Use `mcp/deploy.sh` to build and push a container image. Set `REGISTRY`, `IMAGE_NAME`, and `IMAGE_TAG` before running.

