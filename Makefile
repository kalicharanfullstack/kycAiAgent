PYTHON=python
PIP=$(PYTHON) -m pip
UVICORN=$(PYTHON) -m uvicorn

.PHONY: install test run docker-build docker-run compose-up compose-dev

install:
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

test:
	$(PYTHON) -m pytest -q

run:
	$(UVICORN) kyc_agent.main:app --reload --host 0.0.0.0 --port 8000

docker-build:
	docker build -t kyc-ai-agent:latest .

docker-run:
	docker run --rm -p 8000:8000 kyc-ai-agent:latest

compose-up:
	docker compose up --build

compose-dev:
	docker compose -f docker-compose.yml -f docker-compose.override.yml up --build
