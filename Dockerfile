FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1 \
	PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
	build-essential libpq-dev curl && \
	rm -rf /var/lib/apt/lists/*

RUN pip install -U pip uv

WORKDIR /app

COPY pyproject.toml ./
RUN uv pip install --system -e ".[dev]"

COPY . .

EXPOSE 8000

CMD ["uvicorn", "desban.main:app", "--host", "0.0.0.0", "--port", "8000"]