# Entry points for this repository. Run `make help` for the list.
.DEFAULT_GOAL := help
SHELL := /bin/bash

.PHONY: help setup sync-skills fetch-reference pack pack-samples mapping-docs cribl-up cribl-down test-unit test-static test

help: ## Show the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-18s %s\n", $$1, $$2}'

setup: ## Install the Python environment with uv
	uv sync

sync-skills: ## Refresh .claude/skills from the pinned upstream repositories
	scripts/sync_skills.sh

fetch-reference: ## Refresh reference/ (Jamf samples, OCSF schema) from the pinned upstream sources
	scripts/fetch_reference.sh

pack: ## Build dist/<pack>-<version>.crbl from pack/ for manual import into Cribl
	uv run python scripts/build_pack.py

pack-samples: ## Write the pack's Data Preview samples from tests/cases/
	uv run python scripts/build_pack_samples.py

mapping-docs: ## Write docs/mapping/<pipeline>.md mapping tables for review
	uv run python scripts/render_mapping.py

cribl-up: ## Start the local Cribl container and wait until it is healthy
	docker compose up -d
	scripts/wait_for_cribl.sh

cribl-down: ## Stop and remove the local Cribl container
	docker compose down

test-unit: ## Run the unit tests (no Docker)
	uv run pytest tests/unit

test-static: ## Run the unit and static tests (no Docker)
	uv run pytest -m "not integration"

test: cribl-up ## Run every test, including the pack in the local Cribl container
	uv run pytest
