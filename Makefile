.PHONY: install lint typecheck test migrate seed run dev clean docker-up docker-down

install:
	python -m pip install -U pip uv
	uv pip install -e ".[dev]"

lint:
	ruff check src tests
	ruff format --check src tests

typecheck:
	mypy src

test:
	pytest

migrate:
	alembic upgrade head

seed:
	python -m scripts.seed

run:
	uvicorn desban.main:app --host 0.0.0.0 --port 8000 --reload

dev:
	docker compose up -d postgres redis
	$(MAKE) migrate
	$(MAKE) seed
	$(MAKE) run

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	rm -rf .mypy_cache .coverage htmlcov dist build *.egg-info