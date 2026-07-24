.PHONY: backend-check frontend-check check

backend-check:
	uv sync
	uv run ruff check .
	uv run mypy app
	uv run pytest

frontend-check:
	cd frontend && npm install
	cd frontend && npm run lint
	cd frontend && npm run typecheck
	cd frontend && npm run test
	cd frontend && npm run build

check: backend-check frontend-check
