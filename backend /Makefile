.PHONY: dev test lint format check

dev:
	uvicorn main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -v

lint:
	ruff check .

format:
	ruff format .

check:
	ruff check . && ruff format --check . && pytest -v