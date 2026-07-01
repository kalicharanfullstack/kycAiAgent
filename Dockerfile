FROM python:3.14-slim

WORKDIR /app

COPY pyproject.toml requirements.txt /app/
COPY src /app/src

RUN python -m pip install --upgrade pip && \
    pip install -r requirements.txt

ENV PYTHONPATH=/app/src
EXPOSE 8000

CMD ["uvicorn", "kyc_agent.main:app", "--host", "0.0.0.0", "--port", "8000"]
