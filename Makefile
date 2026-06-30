# MLOps Serving Platform — make targets are the stable contract for developers.
# Every command a developer runs day-to-day should be here.

.PHONY: help install sync test lint typecheck fmt fmt-check coverage ci \
        warm-up update-openapi-golden clean

SHELL := /usr/bin/env bash

help:  ## Show this help
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install:  ## Install uv deps + pre-commit hooks
	@command -v uv >/dev/null 2>&1 || { echo "uv missing: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
	uv sync --all-packages
	uv run pre-commit install

sync:  ## Sync the workspace lockfile to .venv
	# --all-packages: root has no deps, so plain sync skips member runtime deps.
	uv sync --all-packages

test:  ## Run all unit tests with coverage gate
	# Sprint 0 scope: only mlops_common ships. Extend with --cov=gateway etc.
	# (or switch to --cov=packages --cov=services --cov=jobs) when services land.
	# --cov-report=xml is emitted for the CI artifact upload; .gitignore'd locally.
	uv run pytest \
	    --cov=mlops_common \
	    --cov-report=term-missing \
	    --cov-report=xml \
	    --cov-fail-under=95

lint:  ## Run ruff lint
	uv run ruff check .

typecheck:  ## Run mypy on packages
	uv run mypy packages --config-file pyproject.toml

fmt:  ## Apply ruff formatter
	uv run ruff format .

fmt-check:  ## Check formatting (CI mode — no writes)
	uv run ruff format --check .

coverage:  ## Open coverage HTML report
	uv run pytest --cov=mlops_common --cov-report=html
	@echo "Open htmlcov/index.html"

ci: lint fmt-check typecheck test  ## Run the full CI gate locally (lint + fmt-check + typecheck + test)

warm-up:  ## Pre-demo cold-start tax burn (stub for Sprint 8)
	@echo "warm-up not yet implemented — Sprint 8 will fire 3 throwaway queries through the staging Gateway"
	@exit 0

update-openapi-golden:  ## Regenerate OpenAPI golden specs (stub for Sprint 1 / 2)
	@echo "update-openapi-golden not yet implemented — services land in Sprint 1 / 2"
	@exit 0

clean:  ## Remove caches and build outputs
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage coverage.xml
	find . -type d -name __pycache__ -exec rm -rf {} +
