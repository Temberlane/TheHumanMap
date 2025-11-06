.PHONY: help dev format lint test up down migrate seed clean

help:
	@echo "Available targets:"
	@echo "  dev       - Start development environment"
	@echo "  format    - Format code with Black and isort"
	@echo "  lint      - Run Ruff linter"
	@echo "  test      - Run tests with coverage"
	@echo "  up        - Start all services"
	@echo "  down      - Stop all services"
	@echo "  migrate   - Run Alembic migrations"
	@echo "  seed      - Seed database with Ottawa data"
	@echo "  clean     - Clean up generated files"

dev:
	docker compose up --build

format:
	black app tests
	isort app tests

lint:
	ruff check app tests
	mypy app

test:
	pytest

up:
	docker compose up -d

down:
	docker compose down

migrate:
	docker compose run --rm alembic alembic upgrade head

seed:
	docker compose run --rm api python -m app.db.seed.import_seed

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
