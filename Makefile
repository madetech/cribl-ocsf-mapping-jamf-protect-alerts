# Entry points for this repository. Run `make help` for the list.
.DEFAULT_GOAL := help
SHELL := /bin/bash

.PHONY: help setup sync-skills fetch-reference test-static test-unit test

help: ## Show the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-18s %s\n", $$1, $$2}'

setup: ## Install the Python environment with uv
	uv sync

sync-skills: ## Refresh .claude/skills from the pinned upstream repositories
	scripts/sync_skills.sh

fetch-reference: ## Refresh reference/ (Jamf samples, OCSF schema) from the pinned upstream sources
	scripts/fetch_reference.sh

test-unit: ## Run the unit tests (no Docker)
	uv run pytest tests/unit

test-static: ## Run the unit and static tests (no Docker)
	uv run pytest -m "not integration"

test: ## Run every test, including the pack in the local Cribl container
	uv run pytest
