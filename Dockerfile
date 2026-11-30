
# syntax=docker/dockerfile:1

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DEFAULT_TIMEOUT=300 \
    PIP_RETRIES=10 \
    AUDITPILOT_DIAGNOSTIC=0

WORKDIR /app

RUN groupadd --gid 10001 auditpilot && \
    useradd --uid 10001 --gid 10001 \
    --create-home auditpilot

COPY requirements.txt .

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --timeout 300 --retries 10 -r requirements.txt

COPY auditpilot/ ./auditpilot/
COPY data/ ./data/

RUN mkdir -p /app/docs /app/logs && \
    chown -R auditpilot:auditpilot /app

USER auditpilot

EXPOSE 8000

CMD ["python", "-m", "auditpilot.cli", "run"]
