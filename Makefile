# Entry points for this repository. Run `make help` for the list.
.DEFAULT_GOAL := help
SHELL := /bin/bash

# Local settings: CRIBL_PASSWORD and friends. `make setup` creates .env from .env.example.
-include .env
export

# PACK=<name> limits pack, pack-samples and mapping-docs to packs/<name>/. Empty: every pack.
PACK ?=

.PHONY: help setup sync-skills fetch-reference pack pack-samples mapping-docs cribl-up cribl-down cribl-reset test-unit test-static test

help: ## Show the targets
	@grep -h -E '^[a-z-]+:.*## ' Makefile | awk -F ':.*## ' '{printf "  %-18s %s\n", $$1, $$2}'

setup: ## Install the Python environment with uv and create .env from .env.example
	uv sync
	@[ -f .env ] || { cp .env.example .env; echo "Created .env from .env.example"; }

sync-skills: ## Refresh .claude/skills from the pinned upstream repositories
	scripts/sync_skills.sh

fetch-reference: ## Refresh reference/ (Jamf samples, OCSF schema, ATT&CK) from the pinned upstream sources
	scripts/fetch_reference.sh

pack: ## Build dist/<pack id>-<version>.crbl for each pack (or PACK=<name>) for manual import into Cribl
	uv run python scripts/build_pack.py $(PACK)

pack-samples: ## Write each pack's Data Preview samples from tests/cases/<pack>/ (or PACK=<name>)
	uv run python scripts/build_pack_samples.py $(PACK)

mapping-docs: ## Write docs/mapping/<pack>/<pipeline>.md mapping tables for review (or PACK=<name>)
	uv run python scripts/render_mapping.py $(PACK)

cribl-up: ## Start the local Cribl container and wait until it is set up (password, licence)
	docker compose up -d
	scripts/wait_for_cribl.sh

cribl-down: ## Stop and remove the local Cribl container
	docker compose down

cribl-reset: ## Recreate the local Cribl container (admin password from .env again)
	docker compose down
	$(MAKE) cribl-up

test-unit: ## Run the unit tests (no Docker)
	uv run pytest tests/unit

test-static: ## Run the unit and static tests (no Docker)
	uv run pytest -m "not integration"

test: cribl-up ## Run every test, including every pack in the local Cribl container
	uv run pytest
